# Ballard Power Financial Model & Strategic Review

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
