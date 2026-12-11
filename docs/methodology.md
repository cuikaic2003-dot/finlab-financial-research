# Methodology

## Financial statement analysis

Input records combine normalized income-statement, balance-sheet and cash-flow
observations for one reporting period. All amounts must share the same currency
and scale. The implementation calculates four groups of indicators:

- Profitability: gross margin, operating margin, net margin, ROA and ROE.
- Solvency: current ratio, quick ratio, debt-to-assets and interest coverage.
- Efficiency: receivables, inventory and total-asset turnover.
- Cash conversion: operating cash flow to net income, free cash flow and NWC.

When a prior observation exists, ROA, ROE and turnover ratios use average opening
and closing balances. The first observation uses closing balances and carries a
machine-readable `uses_average_balance = 0` marker. A zero denominator returns
`None`; it is not silently converted to zero or infinity.

## DCF valuation

The model forecasts unlevered free cash flow to the firm (FCFF):

```text
FCFF = EBIT × (1 - tax rate) + depreciation - capital expenditure - change in NWC
```

The forecast uses revenue growth and revenue-based operating assumptions. FCFF
is discounted at WACC. Terminal value uses the perpetual-growth method:

```text
Terminal value = FCFF(n+1) / (WACC - terminal growth)
```

The code requires WACC to be greater than terminal growth. Enterprise value is
the sum of present forecast FCFF and present terminal value. Equity value equals
enterprise value less net debt; per-share value divides equity value by diluted
shares supplied by the researcher.

## Verification

Tests include a one-year DCF that reconciles by hand, invalid terminal-value
constraints, zero ratio denominators, average-balance treatment, sensitivity
grid behavior and an end-to-end report build. These tests verify implementation,
not the economic appropriateness of assumptions for a specific issuer.

