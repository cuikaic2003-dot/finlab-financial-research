"""Small, auditable Markdown report renderer."""

from __future__ import annotations

from finlab.valuation.dcf import DCFInputs, DCFResult


PERCENT_METRICS = {
    "gross_margin",
    "operating_margin",
    "net_margin",
    "return_on_assets",
    "return_on_equity",
    "debt_to_assets",
}


def _format_number(value: object, percent: bool = False) -> str:
    if value is None:
        return "N/A"
    if not isinstance(value, (int, float)):
        return str(value)
    return f"{value:.2%}" if percent else f"{value:,.2f}"


def _ratio_table(ratios: list[dict[str, str | float | None]]) -> str:
    selected = [
        "gross_margin",
        "operating_margin",
        "net_margin",
        "return_on_equity",
        "current_ratio",
        "debt_to_assets",
        "interest_coverage",
        "operating_cash_flow_to_net_income",
        "free_cash_flow",
    ]
    lines = [
        "| Period | Metric | Value |",
        "|---|---|---:|",
    ]
    for observation in ratios:
        for metric in selected:
            lines.append(
                f"| {observation['period']} | {metric} | "
                f"{_format_number(observation[metric], metric in PERCENT_METRICS)} |"
            )
    return "\n".join(lines)


def _forecast_table(result: DCFResult) -> str:
    lines = [
        "| Forecast year | Revenue | EBIT | FCFF | PV of FCFF |",
        "|---:|---:|---:|---:|---:|",
    ]
    for item in result.forecast:
        lines.append(
            f"| {item.year} | {item.revenue:,.2f} | {item.ebit:,.2f} | "
            f"{item.fcff:,.2f} | {item.present_value_fcff:,.2f} |"
        )
    return "\n".join(lines)


def _sensitivity_table(matrix: dict[float, dict[float, float | None]]) -> str:
    growth_rates = list(next(iter(matrix.values())).keys())
    lines = [
        "| WACC / terminal growth | "
        + " | ".join(f"{rate:.1%}" for rate in growth_rates)
        + " |",
        "|---|" + "---:|" * len(growth_rates),
    ]
    for wacc, row in matrix.items():
        values = " | ".join(_format_number(row[growth]) for growth in growth_rates)
        lines.append(f"| {wacc:.1%} | {values} |")
    return "\n".join(lines)


def build_research_report(
    *,
    title: str,
    ratios: list[dict[str, str | float | None]],
    inputs: DCFInputs,
    result: DCFResult,
    sensitivity: dict[float, dict[float, float | None]],
    data_note: str,
) -> str:
    """Render a self-contained report that separates data, model and caveats."""

    return f"""# {title}

> Research and software demonstration only. This report is not investment advice.

## Research question

How do normalized financial trends and an explicit FCFF DCF model describe the
illustrative company's operating profile and valuation sensitivity?

## Data and scope

{data_note}

Amounts use one consistent, unspecified currency unit. Capital expenditure is a
positive cash outflow. The input is normalized before ratios are calculated.

## Financial statement indicators

{_ratio_table(ratios)}

The table reports calculations, not claims about accounting quality. Changes can
have multiple explanations and should be checked against primary filings before
any real-company conclusion is drawn.

## DCF assumptions

- Base revenue: {inputs.base_revenue:,.2f}
- Forecast years: {len(inputs.revenue_growth)}
- Revenue growth: {', '.join(f'{rate:.1%}' for rate in inputs.revenue_growth)}
- WACC: {inputs.wacc:.1%}
- Terminal growth: {inputs.terminal_growth:.1%}
- Net debt: {inputs.net_debt:,.2f}
- Shares outstanding: {inputs.shares_outstanding:,.2f}

## DCF result

{_forecast_table(result)}

- Enterprise value: **{result.enterprise_value:,.2f}**
- Equity value: **{result.equity_value:,.2f}**
- Implied value per share: **{result.value_per_share:,.2f}**
- Present value of terminal value: **{result.present_value_terminal:,.2f}**

## WACC / terminal-growth sensitivity

Cells show implied value per share.

{_sensitivity_table(sensitivity)}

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
"""

