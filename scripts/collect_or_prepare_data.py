"""Prepare public-source input data for the Ballard Power work sample.

The historical financials below are entered from Ballard Power Systems'
audited annual financial statement exhibits filed with the SEC. Amounts are
USD thousands unless noted. Market and peer data are an illustrative public
snapshot and should be refreshed before reuse.
"""

from __future__ import annotations

import csv
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]

SOURCES = {
    "FY2025 40-F": "https://www.sec.gov/Archives/edgar/data/1453015/000162828026017045/bldp-20251231_d2.htm",
    "FY2025 financial statements": "https://www.sec.gov/Archives/edgar/data/1453015/000162828026017045/bldp-20251231.htm",
    "FY2025 MD&A": "https://www.sec.gov/Archives/edgar/data/1453015/000162828026017045/ballard40-f992123125mda.htm",
    "FY2024 40-F": "https://www.sec.gov/Archives/edgar/data/1453015/000145301525000003/bldp-20241231.htm",
    "FY2024 detailed financial statements": "https://www.sec.gov/Archives/edgar/data/1453015/000145301525000003/bldp-20241231_d2.htm",
    "Q1 2026 6-K": "https://www.sec.gov/Archives/edgar/data/1453015/000162828026030150/bldp033126-6k.htm",
    "SEC company submissions": "https://data.sec.gov/submissions/CIK0001453015.json",
    "Yahoo Finance BLDP": "https://finance.yahoo.com/quote/BLDP/",
    "Nasdaq BLDP": "https://www.nasdaq.com/market-activity/stocks/bldp",
}

HISTORICAL = [
    {
        "fiscal_year": 2023,
        "revenue": 102368,
        "gross_profit": -21831,
        "operating_expenses": 141073,
        "operating_income": -162904,
        "adjusted_ebitda": -119477,
        "net_income": -177716,
        "cash_and_equivalents": 751130,
        "short_term_investments": 2113,
        "debt": 0,
        "lease_liabilities": 17898,
        "operating_cash_flow": -104570,
        "capex": -41214,
        "weighted_avg_shares": 298661041,
        "period_end_shares": 299000000,
        "source": "FY2024 detailed financial statements",
    },
    {
        "fiscal_year": 2024,
        "revenue": 69731,
        "gross_profit": -21982,
        "operating_expenses": 161318,
        "operating_income": -183300,
        "adjusted_ebitda": -133461,
        "net_income": -324245,
        "cash_and_equivalents": 603948,
        "short_term_investments": 2104,
        "debt": 0,
        "lease_liabilities": 23894,
        "operating_cash_flow": -108099,
        "capex": -25849,
        "weighted_avg_shares": 299310384,
        "period_end_shares": 299500000,
        "source": "FY2025 financial statements / FY2024 detailed financial statements",
    },
    {
        "fiscal_year": 2025,
        "revenue": 99370,
        "gross_profit": 5462,
        "operating_expenses": 108920,
        "operating_income": -103458,
        "adjusted_ebitda": -79693,
        "net_income": -90914,
        "cash_and_equivalents": 527052,
        "short_term_investments": 4202,
        "debt": 0,
        "lease_liabilities": 22140,
        "operating_cash_flow": -56167,
        "capex": -9844,
        "weighted_avg_shares": 300156023,
        "period_end_shares": 300784816,
        "source": "FY2025 financial statements",
    },
]

MARKET_DATA = [
    {
        "ticker": "BLDP",
        "company": "Ballard Power Systems",
        "share_price": 2.10,
        "shares_outstanding_m": 300.8,
        "cash_and_st_investments_m": 531.3,
        "debt_m": 0.0,
        "market_cap_m": 631.7,
        "enterprise_value_m": 100.4,
        "as_of": "2026-07-06",
        "source": "Yahoo Finance / Nasdaq public quote pages; shares from FY2025 40-F",
    }
]

COMPS = [
    ["PLUG", "Plug Power", "Hydrogen systems / electrolyzers", 1320, 2900, 1300, None, 2.2, None, "Yahoo Finance / filings snapshot"],
    ["BE", "Bloom Energy", "Solid oxide fuel cells", 5050, 4200, 1500, -30, 2.8, None, "Yahoo Finance / filings snapshot"],
    ["FCEL", "FuelCell Energy", "Fuel-cell platforms", 95, 210, 90, None, 2.3, None, "Yahoo Finance / filings snapshot"],
    ["NLLSF", "Nel ASA", "Hydrogen equipment", 560, 440, 160, None, 2.8, None, "Public market snapshot"],
    ["ITMPF", "ITM Power", "Electrolyzer systems", 360, 240, 35, None, 6.9, None, "Public market snapshot"],
    ["CMI", "Cummins / Accelera reference", "Diversified industrial / clean power", 45500, 50500, 34300, 5300, 1.5, 9.5, "Yahoo Finance / filings snapshot"],
]


def write_csv(path: Path, rows: list[dict] | list[list], headers: list[str] | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as f:
        if rows and isinstance(rows[0], dict):
            fieldnames = headers or list(rows[0].keys())
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        else:
            writer = csv.writer(f)
            if headers:
                writer.writerow(headers)
            writer.writerows(rows)


def write_docs() -> None:
    docs = ROOT / "docs"
    memo = ROOT / "memo"
    pres = ROOT / "presentation"
    for p in [docs, memo, pres, ROOT / "model", ROOT / "outputs" / "charts"]:
        p.mkdir(parents=True, exist_ok=True)

    source_lines = ["# Sources", "", "Primary and public sources used in the project:", ""]
    for name, url in SOURCES.items():
        source_lines.append(f"- {name}: {url}")
    source_lines += [
        "",
        "Market data note: market capitalization, enterprise value, and peer multiples are public-market snapshots and should be refreshed before investment use.",
    ]
    (docs / "sources.md").write_text("\n".join(source_lines) + "\n", encoding="utf-8")

    (docs / "methodology.md").write_text(
        """# Methodology

This project converts Ballard Power's public filings into a simplified public-company financial model. Historical actuals use audited annual statement tables for revenue, gross profit, operating expenses, operating income, net income, cash, short-term investments, lease liabilities, operating cash flow, capex, and share count.

Forecasts are scenario-based, not company guidance. Revenue growth, gross margin, opex scaling, capex intensity, working-capital intensity, discount rate, and terminal revenue multiple are explicit assumptions. DCF valuation uses unlevered free cash flow and a terminal revenue multiple because Ballard is currently loss-making and normalized EBITDA is not yet observable.

Comparable-company valuation uses EV/Revenue as the primary metric. EV/EBITDA is included only where meaningful for profitable or near-profitable peers. The model separates audited actuals from analyst assumptions and flags valuation limitations directly in the valuation memo and workbook.
""",
        encoding="utf-8",
    )
    (docs / "assumptions_notes.md").write_text(
        """# Assumptions Notes

- Base case assumes commercialization improves but remains gradual.
- Commercial acceleration assumes faster heavy-duty mobility adoption and stronger manufacturing utilization.
- Downside case assumes slower hydrogen infrastructure rollout and continued gross-margin pressure.
- Strategic partnership case assumes customer validation, manufacturing support, and lower net cash burn.
- No investment recommendation should be made from this educational model without refreshing market data, reading the latest filings, and doing independent due diligence.
""",
        encoding="utf-8",
    )
    (docs / "model_checks.md").write_text(
        """# Model Checks

The workbook includes a Checks tab covering source completeness, historical gross profit tie-out, cash plus short-term investments, debt/lease classification, DCF positivity/limitation flags, and scenario output availability. The Python script also exports scenario, sensitivity, liquidity, and valuation CSVs for auditability.
""",
        encoding="utf-8",
    )

    (memo / "investment_memo.md").write_text(
        """# Investment Memo

## Executive Summary

Ballard Power Systems offers public exposure to hydrogen fuel-cell technology, especially heavy-duty mobility. The investment case depends on whether revenue can scale fast enough to absorb R&D, manufacturing, and commercial infrastructure costs while preserving liquidity.

## Company Overview

Ballard develops proton-exchange membrane fuel-cell products for buses, trucks, rail, marine, stationary power, and related services. The company ended FY2025 with more than $531 million of cash and short-term investments and no conventional financial debt in this model's classification, but it remains loss-making.

## Industry Overview

Hydrogen and fuel-cell adoption is tied to infrastructure buildout, fleet decarbonization policy, customer funding, manufacturing scale, and total cost of ownership versus battery-electric and diesel alternatives.

## Historical Financial Performance

Revenue declined in FY2024, then recovered in FY2025. Gross margin improved from negative levels in FY2023-FY2024 to positive in FY2025, while operating expenses were reduced materially. Cash burn remains the key analytical focus.

## Forecast Summary

The base case assumes revenue growth from $99 million in FY2025 to more than $300 million by FY2030, with gross margin improving toward the mid-20% range. The downside case preserves liquidity longer than many early-stage industrial models because of the large cash balance, but valuation remains highly sensitive to commercialization speed.

## Valuation Summary

The DCF is illustrative because near-term free cash flow is negative. EV/Revenue is the primary valuation lens. Strategic value could exceed standalone DCF value if a partner can accelerate manufacturing scale, customer access, and balance-sheet confidence.

## Key Risks

Commercial adoption timing, negative free cash flow, margin execution, customer concentration, hydrogen infrastructure delays, policy volatility, and dilution risk.

## Key Catalysts

Large repeat orders, credible backlog conversion, gross-margin expansion, opex discipline, strategic partnership announcements, and evidence of lower cash burn.

## Recommendation

Monitor rather than underwrite aggressively until revenue growth, margin improvement, and cash-burn reduction are visible over multiple quarters.
""",
        encoding="utf-8",
    )

    (memo / "strategic_review_memo.md").write_text(
        """# Strategic Review Memo

## Question

What would make Ballard Power more attractive to strategic investors, infrastructure investors, or potential acquirers over the next 12-24 months?

## Current Situation

Ballard has meaningful technology positioning, a public-company balance sheet, and a large cash reserve, but it remains in a commercialization gap: revenue is still small relative to the operating-cost base and cash burn is a central investor concern.

## Key Financial Challenges

The company needs sustained revenue growth, positive gross margin, lower cash burn, and clearer operating leverage. FY2025 showed improvement versus FY2024, but strategic investors will want repeated evidence that this is a durable trend.

## Revenue Growth Requirements

Ballard becomes more attractive if revenue growth is tied to repeatable programs rather than isolated orders. Investors would look for backlog conversion, multi-year fleet commitments, and platform-level adoption in bus, truck, rail, marine, or stationary use cases.

## Margin Improvement Path

Gross margin must move from early positive levels toward a level that can support R&D and commercial spending. Manufacturing utilization, product standardization, supply-chain reliability, and warranty control are the practical levers.

## Liquidity Considerations

The cash balance gives Ballard strategic runway, but investors will discount it if burn reduction is not visible. A credible path to lower annual cash burn is as important as the absolute cash balance.

## Strategic Partnership Opportunities

Partnerships with OEMs, infrastructure developers, industrial gas companies, transit agencies, defense/marine partners, or diversified industrials could improve customer access and manufacturing credibility. A partner that contributes demand, production discipline, or project-finance support would be more valuable than a passive capital provider.

## Manufacturing Scale-Up

Investors will watch whether Ballard can scale output without negative gross margin, warranty surprises, or excess capex. A disciplined build-versus-partner approach would improve strategic attractiveness.

## Path to Stronger Valuation

Valuation should improve if Ballard shows a sequence of revenue growth, margin expansion, lower cash burn, and customer validation. A strategic investor would likely pay for de-risking, not just addressable-market size.

## Milestones To Watch

- Sustained positive gross margin.
- Annual revenue growth above 25% with visible backlog conversion.
- Operating cash burn trending down.
- Strategic customer or manufacturing partnership.
- No near-term need for dilutive equity financing.

## Final Recommendation

Position Ballard around a strategic-partnership case: preserve cash, prioritize repeatable heavy-duty programs, reduce opex intensity, and use partnerships to accelerate commercialization without overbuilding the cost base.
""",
        encoding="utf-8",
    )

    (memo / "valuation_summary.md").write_text(
        """# Valuation Summary

## DCF Valuation Range

The DCF is illustrative and highly sensitive to terminal revenue multiple, discount rate, and the timing of positive free cash flow. A loss-making clean-energy company can screen as undervalued or overvalued depending on terminal assumptions.

## Comparable Company Valuation Range

EV/Revenue is the primary comparable metric because several peers are loss-making. EV/EBITDA is included only where meaningful.

## Scenario Valuation Range

The downside case is driven by slower commercialization and higher burn. The commercial acceleration case assumes stronger revenue growth and margin improvement. The strategic partnership case assumes a better revenue path and lower net burn.

## Main Valuation Drivers

Revenue growth, gross margin, opex scalability, capex needs, working capital, liquidity runway, terminal revenue multiple, discount rate, and strategic optionality.

## Why Valuation Is Difficult

High-growth clean-energy companies often have negative EBITDA, policy-sensitive demand, long customer adoption cycles, and manufacturing scale risk. Traditional earnings multiples may not be meaningful until the business model is more mature.

## Final Implied Valuation Range

Use a triangulated range rather than a point estimate. The model emphasizes enterprise value, equity value bridge, and per-share sensitivity rather than a single target price.
""",
        encoding="utf-8",
    )

    (pres / "management_presentation.md").write_text(
        """# Ballard Power Financial Model & Strategic Review

## 1. Title
Ballard Power Financial Model & Strategic Review

## 2. Project Objective
Turn public filings into a decision-ready financial model, valuation range, strategic review, and investor-style memo.

## 3. Company Overview
Hydrogen fuel-cell technology company focused on heavy-duty mobility and related applications.

## 4. Market Context
Hydrogen adoption depends on infrastructure, policy, fleet economics, and OEM/customer validation.

## 5. Historical Financial Performance
Revenue recovered in FY2025, gross margin turned positive, and operating expenses declined from FY2024.

## 6. Forecast Assumptions
Base case assumes gradual commercialization, improving gross margin, and disciplined opex.

## 7. Cash Burn And Liquidity
Large cash balance provides runway, but burn reduction is essential to strategic attractiveness.

## 8. Valuation Methodology
DCF, EV/Revenue comps, scenario valuation, and sensitivity tables.

## 9. Comparable Company Analysis
Hydrogen and advanced-energy peers show wide valuation dispersion; EV/Revenue is the most useful common metric.

## 10. Scenario And Sensitivity
Revenue growth, margin path, cash burn, discount rate, and terminal multiple drive most of the valuation spread.

## 11. Strategic Options
Partnerships, manufacturing discipline, customer validation, and selective capital allocation.

## 12. Recommendation
Monitor execution; strategic attractiveness improves with repeatable revenue, margin improvement, and lower burn.
""",
        encoding="utf-8",
    )

    readme = """# Ballard Power Financial Model & Strategic Review

## Business Problem

Investors and advisors need to understand Ballard Power's financial trajectory, cash burn, revenue growth potential, margin path, liquidity position, valuation range, strategic options, and milestones that could make the company more attractive for strategic investment, partnership, or acquisition.

## Problem Solved

This project helps assess how a public clean-energy company's valuation and strategic attractiveness change under different revenue growth, margin, cash burn, and commercialization assumptions. It turns public filings into a decision-ready financial model, valuation range, strategic review, and investor-style memo.

## Why Ballard Power Was Selected

Ballard is a public hydrogen fuel-cell company with real public filings, meaningful cash reserves, negative earnings, and strategic relevance to clean transportation and infrastructure investors. That makes it a strong case study for modeling uncertainty, downside protection, and strategic optionality.

## What The Model Analyzes

- 3 years of audited historical financials.
- 5-year forecast by scenario.
- Gross margin and operating leverage path.
- Cash burn and liquidity runway.
- DCF valuation and valuation limitations.
- EV/Revenue comparable-company analysis.
- Sensitivity tables and KPI dashboard.
- Strategic options and value creation milestones.

## Key Outputs

- `model/ballard_power_financial_model.xlsx`
- `memo/investment_memo.md`
- `memo/strategic_review_memo.md`
- `memo/valuation_summary.md`
- `presentation/management_presentation.md`
- `outputs/charts/`
- Scenario, valuation, liquidity, and sensitivity CSVs.

## Skills Demonstrated

- Public-company financial analysis
- Historical financial statement cleanup
- Forecasting
- DCF valuation
- Comparable company analysis
- EV/Revenue valuation
- Scenario analysis
- Sensitivity analysis
- Cash burn and liquidity runway analysis
- Strategic review
- Investment memo writing
- Management presentation
- KPI dashboarding
- Business recommendation writing

## File Structure

```text
ballard-power-financial-model-strategic-review/
  README.md
  model/ballard_power_financial_model.xlsx
  data/raw/
  data/processed/
  outputs/
  memo/
  presentation/
  scripts/
  docs/
```

## How To Run

```bash
python scripts/collect_or_prepare_data.py
python scripts/generate_outputs.py
```

## Source List

See `docs/sources.md`. Historical financials are sourced from Ballard Power's SEC-filed annual financial statement exhibits. Market data and comparable-company inputs are public-market snapshots and should be refreshed before any live investment use.

## Disclaimer

This project is educational analysis and not investment advice, a recommendation, or a solicitation to buy or sell securities. Forecasts and valuation ranges are illustrative and depend on assumptions that may prove incorrect.

## Resume Bullets

Long version: Built a public-company financial model and strategic review for Ballard Power using public filings and market data, including historical financial cleanup, 5-year forecast, DCF valuation, comparable company analysis, EV/Revenue valuation, cash burn and liquidity runway analysis, scenario modeling, sensitivity tables, KPI dashboard, investment memo, and management presentation.

Short version: Created a Ballard Power financial modeling and strategic review project using public data, with DCF, comps, scenario analysis, cash runway, valuation summary, KPI dashboard, and investment memo.
"""
    (ROOT / "README.md").write_text(readme, encoding="utf-8")


def main() -> None:
    for sub in ["data/raw", "data/processed", "outputs/charts", "model", "memo", "presentation", "docs"]:
        (ROOT / sub).mkdir(parents=True, exist_ok=True)

    write_csv(ROOT / "data/raw/annual_report_financials.csv", HISTORICAL)
    write_csv(ROOT / "data/processed/historical_financials_clean.csv", HISTORICAL)
    write_csv(ROOT / "data/raw/market_data.csv", MARKET_DATA)
    write_csv(ROOT / "data/raw/comparable_companies.csv", COMPS, [
        "ticker", "company", "category", "market_cap_m", "enterprise_value_m",
        "revenue_m", "ebitda_m", "ev_revenue", "ev_ebitda", "source"
    ])
    write_docs()
    print(f"Prepared data and documentation in {ROOT}")


if __name__ == "__main__":
    main()
