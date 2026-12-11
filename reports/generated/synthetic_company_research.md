# Synthetic Company — Financial Analysis and DCF

> Research and software demonstration only. This report is not investment advice.

## Research question

How do normalized financial trends and an explicit FCFF DCF model describe the
illustrative company's operating profile and valuation sensitivity?

## Data and scope

The repository's `data/sample` files are synthetic demonstration data. They do not represent any listed company or a tradeable security.

Amounts use one consistent, unspecified currency unit. Capital expenditure is a
positive cash outflow. The input is normalized before ratios are calculated.

## Financial statement indicators

| Period | Metric | Value |
|---|---|---:|
| 2022 | gross_margin | 39.02% |
| 2022 | operating_margin | 13.66% |
| 2022 | net_margin | 8.54% |
| 2022 | return_on_equity | 12.07% |
| 2022 | current_ratio | 1.81 |
| 2022 | debt_to_assets | 44.76% |
| 2022 | interest_coverage | 6.22 |
| 2022 | operating_cash_flow_to_net_income | 1.49 |
| 2022 | free_cash_flow | 56.00 |
| 2023 | gross_margin | 40.11% |
| 2023 | operating_margin | 14.51% |
| 2023 | net_margin | 9.01% |
| 2023 | return_on_equity | 13.33% |
| 2023 | current_ratio | 1.89 |
| 2023 | debt_to_assets | 42.98% |
| 2023 | interest_coverage | 7.76 |
| 2023 | operating_cash_flow_to_net_income | 1.48 |
| 2023 | free_cash_flow | 69.00 |
| 2024 | gross_margin | 41.19% |
| 2024 | operating_margin | 15.64% |
| 2024 | net_margin | 9.80% |
| 2024 | return_on_equity | 14.30% |
| 2024 | current_ratio | 2.04 |
| 2024 | debt_to_assets | 40.73% |
| 2024 | interest_coverage | 9.88 |
| 2024 | operating_cash_flow_to_net_income | 1.46 |
| 2024 | free_cash_flow | 87.00 |
| 2025 | gross_margin | 41.98% |
| 2025 | operating_margin | 16.31% |
| 2025 | net_margin | 10.45% |
| 2025 | return_on_equity | 14.87% |
| 2025 | current_ratio | 2.16 |
| 2025 | debt_to_assets | 38.66% |
| 2025 | interest_coverage | 12.07 |
| 2025 | operating_cash_flow_to_net_income | 1.43 |
| 2025 | free_cash_flow | 102.00 |

The table reports calculations, not claims about accounting quality. Changes can
have multiple explanations and should be checked against primary filings before
any real-company conclusion is drawn.

## DCF assumptions

- Base revenue: 1,110.00
- Forecast years: 5
- Revenue growth: 9.0%, 8.0%, 7.0%, 6.0%, 5.0%
- WACC: 10.0%
- Terminal growth: 2.5%
- Net debt: 180.00
- Shares outstanding: 100.00

## DCF result

| Forecast year | Revenue | EBIT | FCFF | PV of FCFF |
|---:|---:|---:|---:|---:|
| 1 | 1,209.90 | 200.84 | 116.50 | 105.91 |
| 2 | 1,306.69 | 220.83 | 130.54 | 107.88 |
| 3 | 1,398.16 | 240.48 | 144.76 | 108.76 |
| 4 | 1,482.05 | 257.88 | 157.75 | 107.75 |
| 5 | 1,556.15 | 272.33 | 169.05 | 104.96 |

- Enterprise value: **1,969.77**
- Equity value: **1,789.77**
- Implied value per share: **17.90**
- Present value of terminal value: **1,434.51**

## WACC / terminal-growth sensitivity

Cells show implied value per share.

| WACC / terminal growth | 1.0% | 2.0% | 3.0% | 4.0% |
|---|---:|---:|---:|---:|
| 8.0% | 20.46 | 23.42 | 27.56 | 33.77 |
| 9.0% | 17.57 | 19.71 | 22.56 | 26.55 |
| 10.0% | 15.33 | 16.94 | 19.00 | 21.75 |
| 11.0% | 13.54 | 14.78 | 16.33 | 18.31 |
| 12.0% | 12.08 | 13.06 | 14.25 | 15.74 |

## Limitations

- This is a deterministic scenario model, not a market-price forecast.
- The terminal value can represent a large share of enterprise value.
- A constant WACC and terminal growth rate simplify changing business risk.
- The model uses net debt as a single bridge from enterprise to equity value.
- Base-year NWC uses the first forecast-year NWC intensity because no separate
  base-year operating NWC input is supplied.
- Taxes, dilution, leases, pensions, minority interests and non-operating assets
  may require company-specific adjustments.
- Synthetic demonstration inputs cannot support conclusions about a real issuer.

## Reproduction

Run `python examples/run_research_case.py`. The script reads the versioned CSV
and JSON inputs, recalculates every table, and writes this report.
