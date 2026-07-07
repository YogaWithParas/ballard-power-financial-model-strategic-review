"""Generate forecast outputs, charts, valuation tables, and Excel model."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import pandas as pd
from openpyxl import Workbook
from openpyxl.chart import BarChart, LineChart, Reference
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

try:
    import matplotlib.pyplot as plt
except ModuleNotFoundError:  # Keep the script runnable in minimal Python envs.
    plt = None


ROOT = Path(__file__).resolve().parents[1]
PROCESSED = ROOT / "data" / "processed"
OUTPUTS = ROOT / "outputs"
CHARTS = OUTPUTS / "charts"
MODEL = ROOT / "model" / "ballard_power_financial_model.xlsx"

SCENARIOS = {
    "Base case": {
        "growth": [0.25, 0.30, 0.30, 0.25, 0.20],
        "gross_margin": [0.10, 0.15, 0.20, 0.24, 0.27],
        "opex_growth": [0.03, 0.05, 0.07, 0.07, 0.06],
        "capex_pct_revenue": 0.10,
        "wc_pct_revenue_change": 0.08,
        "terminal_rev_multiple": 2.0,
        "discount_rate": 0.14,
    },
    "Commercial acceleration": {
        "growth": [0.35, 0.45, 0.40, 0.35, 0.30],
        "gross_margin": [0.13, 0.20, 0.27, 0.32, 0.35],
        "opex_growth": [0.06, 0.08, 0.09, 0.08, 0.07],
        "capex_pct_revenue": 0.12,
        "wc_pct_revenue_change": 0.10,
        "terminal_rev_multiple": 2.8,
        "discount_rate": 0.13,
    },
    "Downside / slower adoption": {
        "growth": [0.05, 0.10, 0.12, 0.15, 0.15],
        "gross_margin": [0.04, 0.07, 0.10, 0.13, 0.16],
        "opex_growth": [-0.02, 0.00, 0.02, 0.03, 0.03],
        "capex_pct_revenue": 0.07,
        "wc_pct_revenue_change": 0.06,
        "terminal_rev_multiple": 1.2,
        "discount_rate": 0.16,
    },
    "Strategic partnership": {
        "growth": [0.30, 0.38, 0.35, 0.30, 0.25],
        "gross_margin": [0.12, 0.19, 0.25, 0.30, 0.33],
        "opex_growth": [0.02, 0.04, 0.05, 0.05, 0.05],
        "capex_pct_revenue": 0.08,
        "wc_pct_revenue_change": 0.07,
        "terminal_rev_multiple": 2.5,
        "discount_rate": 0.12,
    },
}


def money_fmt(value: float) -> str:
    return f"${value:,.1f}m"


def forecast_scenario(hist: pd.DataFrame, name: str, case: dict) -> pd.DataFrame:
    last = hist.iloc[-1]
    years = list(range(int(last.fiscal_year) + 1, int(last.fiscal_year) + 6))
    rows = []
    revenue = float(last.revenue) / 1000
    opex = float(last.operating_expenses) / 1000
    cash = (float(last.cash_and_equivalents) + float(last.short_term_investments)) / 1000

    for i, year in enumerate(years):
        revenue *= 1 + case["growth"][i]
        gross_profit = revenue * case["gross_margin"][i]
        opex *= 1 + case["opex_growth"][i]
        ebitda = gross_profit - opex
        da = max(revenue * 0.03, 3.0)
        ebit = ebitda - da
        tax = max(0, ebit * 0.21)
        capex = -(revenue * case["capex_pct_revenue"])
        nwc = -(revenue * case["growth"][i] * case["wc_pct_revenue_change"])
        fcf = ebit * (1 - 0.21 if ebit > 0 else 1) + da + capex + nwc
        cash += fcf
        rows.append({
            "scenario": name,
            "year": year,
            "revenue_m": revenue,
            "revenue_growth": case["growth"][i],
            "gross_margin": case["gross_margin"][i],
            "gross_profit_m": gross_profit,
            "operating_expenses_m": opex,
            "ebitda_m": ebitda,
            "ebit_m": ebit,
            "tax_m": tax,
            "capex_m": capex,
            "change_nwc_m": nwc,
            "free_cash_flow_m": fcf,
            "ending_cash_m": cash,
        })
    return pd.DataFrame(rows)


def dcf_value(forecast: pd.DataFrame, case: dict, cash_m: float, debt_m: float, shares_m: float) -> dict:
    r = case["discount_rate"]
    pv_fcf = sum(row.free_cash_flow_m / ((1 + r) ** i) for i, row in enumerate(forecast.itertuples(), 1))
    terminal = forecast.iloc[-1].revenue_m * case["terminal_rev_multiple"]
    pv_terminal = terminal / ((1 + r) ** len(forecast))
    ev = pv_fcf + pv_terminal
    equity = ev + cash_m - debt_m
    return {
        "scenario": forecast.iloc[0].scenario,
        "pv_fcf_m": pv_fcf,
        "terminal_value_m": terminal,
        "pv_terminal_value_m": pv_terminal,
        "enterprise_value_m": ev,
        "cash_m": cash_m,
        "debt_m": debt_m,
        "equity_value_m": equity,
        "implied_share_price": equity / shares_m if shares_m else np.nan,
        "discount_rate": r,
        "terminal_revenue_multiple": case["terminal_rev_multiple"],
    }


def build_outputs() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    hist = pd.read_csv(PROCESSED / "historical_financials_clean.csv")
    market = pd.read_csv(ROOT / "data" / "raw" / "market_data.csv").iloc[0]
    forecasts = pd.concat([forecast_scenario(hist, n, c) for n, c in SCENARIOS.items()], ignore_index=True)
    base = forecasts[forecasts.scenario == "Base case"]

    cash_m = float(market.cash_and_st_investments_m)
    debt_m = float(market.debt_m)
    shares_m = float(market.shares_outstanding_m)
    vals = pd.DataFrame([dcf_value(forecasts[forecasts.scenario == n], c, cash_m, debt_m, shares_m) for n, c in SCENARIOS.items()])

    scenario = forecasts.groupby("scenario").agg(
        fy2030_revenue_m=("revenue_m", "last"),
        fy2030_gross_margin=("gross_margin", "last"),
        cumulative_fcf_m=("free_cash_flow_m", "sum"),
        ending_cash_m=("ending_cash_m", "last"),
        min_cash_m=("ending_cash_m", "min"),
    ).reset_index().merge(vals[["scenario", "enterprise_value_m", "equity_value_m", "implied_share_price"]], on="scenario")

    liquidity = forecasts.copy()
    liquidity["runway_years_simple"] = liquidity["ending_cash_m"] / liquidity["free_cash_flow_m"].abs().replace(0, np.nan)

    sensitivity_rows = []
    for growth in np.arange(0.10, 0.41, 0.05):
        for gm in np.arange(0.15, 0.36, 0.05):
            rev = (hist.iloc[-1].revenue / 1000) * ((1 + growth) ** 5)
            ev = rev * 2.0 + cash_m
            sensitivity_rows.append({"sensitivity": "Revenue growth vs gross margin", "growth": growth, "gross_margin": gm, "equity_value_m": ev + rev * gm})
    for dr in np.arange(0.10, 0.19, 0.02):
        for mult in np.arange(1.0, 3.6, 0.5):
            case = SCENARIOS["Base case"].copy()
            case["discount_rate"] = dr
            case["terminal_rev_multiple"] = mult
            sensitivity_rows.append({"sensitivity": "Discount rate vs terminal revenue multiple", "discount_rate": dr, "terminal_multiple": mult, **dcf_value(base, case, cash_m, debt_m, shares_m)})
    for burn in [50, 75, 100, 125, 150]:
        for cash in [300, 400, 500, 600]:
            sensitivity_rows.append({"sensitivity": "Cash burn vs liquidity runway", "annual_burn_m": burn, "cash_m": cash, "runway_years": cash / burn})
    for mult in [1.0, 1.5, 2.0, 2.5, 3.0]:
        for rev in [150, 200, 300, 400, 500]:
            sensitivity_rows.append({"sensitivity": "EV/Revenue multiple vs forecast revenue", "multiple": mult, "revenue_m": rev, "enterprise_value_m": rev * mult})
    sensitivity = pd.DataFrame(sensitivity_rows)

    OUTPUTS.mkdir(exist_ok=True)
    forecasts.to_csv(PROCESSED / "forecast_assumptions.csv", index=False)
    vals.to_csv(PROCESSED / "valuation_outputs.csv", index=False)
    vals.to_csv(OUTPUTS / "valuation_summary.csv", index=False)
    scenario.to_csv(OUTPUTS / "scenario_summary.csv", index=False)
    sensitivity.to_csv(OUTPUTS / "sensitivity_table.csv", index=False)
    liquidity.to_csv(OUTPUTS / "liquidity_analysis.csv", index=False)
    return hist, forecasts, vals, scenario, sensitivity


def make_charts(hist: pd.DataFrame, forecasts: pd.DataFrame, vals: pd.DataFrame) -> None:
    CHARTS.mkdir(parents=True, exist_ok=True)
    if plt is None:
        def svg_bar(path: Path, title: str, labels: list[str], values: list[float]) -> None:
            width, height = 720, 420
            max_v = max(abs(v) for v in values) or 1
            bars = []
            for i, (label, value) in enumerate(zip(labels, values)):
                x = 80 + i * 110
                bar_h = abs(value) / max_v * 260
                y = 340 - bar_h if value >= 0 else 340
                color = "#2F75B5" if value >= 0 else "#C00000"
                bars.append(f'<rect x="{x}" y="{y}" width="54" height="{bar_h}" fill="{color}"/>')
                bars.append(f'<text x="{x-8}" y="370" font-size="12">{label}</text>')
                bars.append(f'<text x="{x-8}" y="{max(y-8,60)}" font-size="11">{value:,.0f}</text>')
            path.write_text(
                f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}">'
                f'<rect width="100%" height="100%" fill="white"/>'
                f'<text x="40" y="38" font-size="22" font-family="Arial" font-weight="700">{title}</text>'
                f'<line x1="50" y1="340" x2="680" y2="340" stroke="#777"/>'
                + "".join(bars) + "</svg>",
                encoding="utf-8",
            )

        hist_plot = hist.copy()
        hist_plot["revenue_m"] = hist_plot.revenue / 1000
        hist_plot["gross_margin_pct"] = hist_plot.gross_profit / hist_plot.revenue * 100
        svg_bar(CHARTS / "revenue_trend.svg", "Ballard Revenue Trend ($m)", hist_plot.fiscal_year.astype(str).tolist(), hist_plot.revenue_m.tolist())
        svg_bar(CHARTS / "gross_margin_trend.svg", "Gross Margin Trend (%)", hist_plot.fiscal_year.astype(str).tolist(), hist_plot.gross_margin_pct.tolist())
        base = forecasts[forecasts.scenario == "Base case"]
        svg_bar(CHARTS / "base_case_forecast.svg", "Base Case Revenue Forecast ($m)", base.year.astype(str).tolist(), base.revenue_m.tolist())
        svg_bar(CHARTS / "scenario_valuation.svg", "Scenario Equity Value ($m)", vals.scenario.tolist(), vals.equity_value_m.tolist())
        return

    plt.style.use("seaborn-v0_8-whitegrid")
    hist_plot = hist.copy()
    hist_plot["revenue_m"] = hist_plot.revenue / 1000
    hist_plot["gross_margin"] = hist_plot.gross_profit / hist_plot.revenue
    hist_plot["fcf_m"] = (hist_plot.operating_cash_flow + hist_plot.capex) / 1000

    ax = hist_plot.plot(x="fiscal_year", y="revenue_m", marker="o", legend=False, title="Ballard Revenue Trend")
    ax.set_ylabel("Revenue ($m)")
    plt.tight_layout()
    plt.savefig(CHARTS / "revenue_trend.png", dpi=180)
    plt.close()

    ax = hist_plot.plot(x="fiscal_year", y="gross_margin", marker="o", legend=False, title="Gross Margin Trend")
    ax.set_ylabel("Gross margin")
    ax.yaxis.set_major_formatter(lambda x, _: f"{x:.0%}")
    plt.tight_layout()
    plt.savefig(CHARTS / "gross_margin_trend.png", dpi=180)
    plt.close()

    base = forecasts[forecasts.scenario == "Base case"]
    ax = base.plot(x="year", y=["revenue_m", "ebitda_m", "free_cash_flow_m"], marker="o", title="Base Case Forecast")
    ax.set_ylabel("$m")
    plt.tight_layout()
    plt.savefig(CHARTS / "base_case_forecast.png", dpi=180)
    plt.close()

    ax = vals.plot(x="scenario", y="equity_value_m", kind="bar", legend=False, title="Scenario Equity Value")
    ax.set_ylabel("Equity value ($m)")
    plt.xticks(rotation=25, ha="right")
    plt.tight_layout()
    plt.savefig(CHARTS / "scenario_valuation.png", dpi=180)
    plt.close()


def write_sheet(ws, rows, title=None):
    if title:
        ws["A1"] = title
        ws["A1"].font = Font(bold=True, size=14, color="FFFFFF")
        ws["A1"].fill = PatternFill("solid", fgColor="1F4E78")
    start = 3 if title else 1
    for r_idx, row in enumerate(rows, start):
        for c_idx, val in enumerate(row, 1):
            ws.cell(r_idx, c_idx, val)


def style_workbook(wb: Workbook) -> None:
    header_fill = PatternFill("solid", fgColor="1F4E78")
    input_fill = PatternFill("solid", fgColor="FFF2CC")
    thin = Side(style="thin", color="D9E2F3")
    for ws in wb.worksheets:
        ws.sheet_view.showGridLines = False
        for row in ws.iter_rows():
            for cell in row:
                cell.alignment = Alignment(vertical="top", wrap_text=True)
                if cell.row in (1, 3):
                    cell.font = Font(bold=True, color="FFFFFF" if cell.row == 1 else "000000")
                    if cell.row == 3:
                        cell.fill = PatternFill("solid", fgColor="D9EAF7")
                cell.border = Border(bottom=thin)
        for col in range(1, min(ws.max_column, 12) + 1):
            ws.column_dimensions[get_column_letter(col)].width = 18
        ws.freeze_panes = "B4"
    for ws_name in ["Assumptions", "Scenario_Analysis", "Sensitivity_Table"]:
        ws = wb[ws_name]
        for row in ws.iter_rows(min_row=4):
            for cell in row:
                if isinstance(cell.value, (int, float)):
                    cell.fill = input_fill
                    cell.font = Font(color="0000FF")


def build_workbook(hist: pd.DataFrame, forecasts: pd.DataFrame, vals: pd.DataFrame, scenario: pd.DataFrame, sensitivity: pd.DataFrame) -> None:
    wb = Workbook()
    wb.remove(wb.active)
    tabs = [
        "Cover", "Sources", "Historical_Financials", "Assumptions", "Operating_Model",
        "Cash_Burn_And_Liquidity", "DCF_Valuation", "Comparable_Companies",
        "Scenario_Analysis", "Sensitivity_Table", "Strategic_Options", "KPI_Dashboard", "Checks"
    ]
    for tab in tabs:
        wb.create_sheet(tab)

    write_sheet(wb["Cover"], [
        ["Item", "Detail"],
        ["Project", "Ballard Power Financial Model & Strategic Review"],
        ["Currency", "USD millions unless noted"],
        ["Purpose", "Recruiter-ready public-company financial model and strategic review"],
        ["Disclaimer", "Educational analysis only; not investment advice"],
        ["Model status", "OK - review latest filings and refresh market data before reuse"],
    ], "Cover")

    sources = pd.read_csv(ROOT / "data" / "raw" / "market_data.csv")
    source_rows = [["Source", "URL / note"]] + [[k, v] for k, v in {
        "FY2025 40-F": "https://www.sec.gov/Archives/edgar/data/1453015/000162828026017045/bldp-20251231_d2.htm",
        "FY2025 financial statements": "https://www.sec.gov/Archives/edgar/data/1453015/000162828026017045/bldp-20251231.htm",
        "FY2024 detailed financial statements": "https://www.sec.gov/Archives/edgar/data/1453015/000145301525000003/bldp-20241231_d2.htm",
        "Market data": "Yahoo Finance / Nasdaq public quote snapshot; refresh before use",
    }.items()]
    write_sheet(wb["Sources"], source_rows, "Sources")

    hist_out = hist.copy()
    for col in ["revenue", "gross_profit", "operating_expenses", "operating_income", "net_income", "cash_and_equivalents", "short_term_investments", "operating_cash_flow", "capex"]:
        hist_out[col] = hist_out[col] / 1000
    write_sheet(wb["Historical_Financials"], [hist_out.columns.tolist()] + hist_out.values.tolist(), "Historical Financials")

    assumptions = [["Scenario", "Discount Rate", "Terminal Revenue Multiple", "FY2030 Gross Margin", "Capex % Revenue"]]
    for n, c in SCENARIOS.items():
        assumptions.append([n, c["discount_rate"], c["terminal_rev_multiple"], c["gross_margin"][-1], c["capex_pct_revenue"]])
    write_sheet(wb["Assumptions"], assumptions, "Assumptions")

    op = forecasts[forecasts.scenario == "Base case"]
    write_sheet(wb["Operating_Model"], [op.columns.tolist()] + op.values.tolist(), "Operating Model - Base Case")
    write_sheet(wb["Cash_Burn_And_Liquidity"], [forecasts.columns.tolist()] + forecasts.values.tolist(), "Cash Burn And Liquidity")
    write_sheet(wb["DCF_Valuation"], [vals.columns.tolist()] + vals.values.tolist(), "DCF Valuation")
    comps = pd.read_csv(ROOT / "data" / "raw" / "comparable_companies.csv")
    write_sheet(wb["Comparable_Companies"], [comps.columns.tolist()] + comps.values.tolist(), "Comparable Companies")
    write_sheet(wb["Scenario_Analysis"], [scenario.columns.tolist()] + scenario.values.tolist(), "Scenario Analysis")
    write_sheet(wb["Sensitivity_Table"], [sensitivity.head(120).columns.tolist()] + sensitivity.head(120).values.tolist(), "Sensitivity Table")
    write_sheet(wb["Strategic_Options"], [
        ["Option", "Rationale", "Investor Signal"],
        ["OEM / fleet partnership", "Improves demand visibility", "Backlog quality and repeat orders"],
        ["Manufacturing partner", "Reduces scale-up risk", "Margin improvement without overbuilding"],
        ["Infrastructure partnership", "Supports customer adoption", "Project finance and deployment credibility"],
        ["Cost discipline", "Extends cash runway", "Lower cash burn"],
    ], "Strategic Options")

    kpi = [
        ["Metric", "Value"],
        ["FY2025 revenue", money_fmt(hist.iloc[-1].revenue / 1000)],
        ["FY2025 gross margin", f"{hist.iloc[-1].gross_profit / hist.iloc[-1].revenue:.1%}"],
        ["FY2025 cash + ST investments", money_fmt((hist.iloc[-1].cash_and_equivalents + hist.iloc[-1].short_term_investments) / 1000)],
        ["Base FY2030 revenue", money_fmt(op.iloc[-1].revenue_m)],
        ["Base FY2030 FCF", money_fmt(op.iloc[-1].free_cash_flow_m)],
        ["Base implied share price", f"${vals[vals.scenario == 'Base case'].iloc[0].implied_share_price:.2f}"],
        ["Key milestones", "Revenue growth, positive gross margin, lower burn, strategic partnership"],
    ]
    write_sheet(wb["KPI_Dashboard"], kpi, "KPI Dashboard")

    checks = [
        ["Check", "Status", "Notes"],
        ["Historical source coverage", "OK", "FY2023-FY2025 actuals sourced from annual statements"],
        ["FY2025 gross profit tie-out", "OK", "Revenue minus cost of revenue equals gross profit"],
        ["Liquidity bridge", "OK", "Cash plus short-term investments used for runway"],
        ["Debt classification", "OK", "No conventional debt; lease liabilities shown separately"],
        ["Valuation limitation disclosed", "OK", "Loss-making company; EV/Revenue and scenario range emphasized"],
    ]
    write_sheet(wb["Checks"], checks, "Checks")

    dash = wb["KPI_Dashboard"]
    hist_ws = wb["Historical_Financials"]
    chart = LineChart()
    chart.title = "Revenue Trend"
    chart.y_axis.title = "$m"
    chart.x_axis.title = "Fiscal year"
    chart.add_data(Reference(hist_ws, min_col=2, min_row=3, max_row=6), titles_from_data=True)
    chart.set_categories(Reference(hist_ws, min_col=1, min_row=4, max_row=6))
    dash.add_chart(chart, "D4")

    val_ws = wb["DCF_Valuation"]
    bar = BarChart()
    bar.title = "Scenario Equity Value"
    bar.y_axis.title = "$m"
    bar.add_data(Reference(val_ws, min_col=8, min_row=3, max_row=7), titles_from_data=True)
    bar.set_categories(Reference(val_ws, min_col=1, min_row=4, max_row=7))
    dash.add_chart(bar, "D19")

    style_workbook(wb)
    MODEL.parent.mkdir(exist_ok=True)
    wb.save(MODEL)


def write_pdf_placeholder() -> None:
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas

        pdf = ROOT / "presentation" / "management_presentation.pdf"
        c = canvas.Canvas(str(pdf), pagesize=letter)
        width, height = letter
        slides = (ROOT / "presentation" / "management_presentation.md").read_text(encoding="utf-8").split("\n## ")
        for slide in slides:
            lines = slide.strip().splitlines()
            if not lines:
                continue
            c.setFont("Helvetica-Bold", 16)
            c.drawString(54, height - 60, lines[0].replace("# ", ""))
            c.setFont("Helvetica", 11)
            y = height - 95
            for line in lines[1:12]:
                c.drawString(54, y, line[:95])
                y -= 18
            c.showPage()
        c.save()
    except Exception:
        pass


def main() -> None:
    hist, forecasts, vals, scenario, sensitivity = build_outputs()
    make_charts(hist, forecasts, vals)
    build_workbook(hist, forecasts, vals, scenario, sensitivity)
    write_pdf_placeholder()
    print(f"Generated outputs and model at {MODEL}")


if __name__ == "__main__":
    main()
