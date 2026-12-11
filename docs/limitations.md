# Assumptions and limitations

FinLab is a learning and research codebase. It does not provide investment
advice, solicit transactions or guarantee an investment outcome.

## Accounting analysis

- Cross-company ratios can be distorted by business models, accounting policy,
  acquisitions, leases, seasonality and fiscal-calendar differences.
- The normalized schema cannot capture every filing detail or restatement.
- First-period return and turnover metrics use closing rather than average
  balances because no opening period is available.
- A ratio change is a screening signal, not evidence of fraud or causality.

## DCF model

- Scenario inputs are assumptions rather than facts or price targets.
- Terminal value is highly sensitive to WACC and perpetual growth.
- Constant WACC simplifies changes in leverage, interest rates and business risk.
- The model does not automatically adjust leases, pensions, minority interests,
  non-operating assets, options, convertibles or tax-loss carryforwards.
- Net debt and diluted shares must be defined consistently by the researcher.
- The base-year NWC balance is estimated from base revenue and the first forecast
  NWC intensity; real cases may require a separately normalized base-year NWC.

## Software and data

- Passing tests shows that code follows documented formulas, not that inputs are
  complete or that the model is suitable for a specific decision.
- Source data can be missing, revised, inconsistent or subject to usage limits.
- Historical observations and backtests cannot guarantee future performance.

