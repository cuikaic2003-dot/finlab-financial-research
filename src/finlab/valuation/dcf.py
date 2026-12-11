"""A transparent unlevered free-cash-flow DCF model."""

from __future__ import annotations

from dataclasses import dataclass
from math import isfinite
from typing import Sequence


Rate = float | Sequence[float]


@dataclass(frozen=True)
class DCFInputs:
    """Inputs for an FCFF discounted cash-flow valuation.

    Each operating assumption accepts either one rate for every forecast year
    or a sequence matching ``revenue_growth``.
    """

    base_revenue: float
    revenue_growth: Sequence[float]
    ebit_margin: Rate
    tax_rate: Rate
    depreciation_pct_revenue: Rate
    capex_pct_revenue: Rate
    nwc_pct_revenue: Rate
    wacc: float
    terminal_growth: float
    net_debt: float
    shares_outstanding: float


@dataclass(frozen=True)
class ForecastYear:
    year: int
    revenue: float
    ebit: float
    nopat: float
    depreciation: float
    capital_expenditure: float
    net_working_capital: float
    change_in_net_working_capital: float
    fcff: float
    discount_factor: float
    present_value_fcff: float


@dataclass(frozen=True)
class DCFResult:
    forecast: tuple[ForecastYear, ...]
    terminal_value: float
    present_value_terminal: float
    enterprise_value: float
    equity_value: float
    value_per_share: float


def _expand(value: Rate, years: int, name: str) -> list[float]:
    if isinstance(value, (int, float)):
        values = [float(value)] * years
    else:
        values = [float(item) for item in value]
        if len(values) != years:
            raise ValueError(f"{name} must contain {years} values")
    if any(not isfinite(item) for item in values):
        raise ValueError(f"{name} must contain only finite values")
    return values


def _validate(inputs: DCFInputs) -> None:
    if not isfinite(inputs.base_revenue) or inputs.base_revenue <= 0:
        raise ValueError("base_revenue must be a positive finite number")
    if not inputs.revenue_growth:
        raise ValueError("revenue_growth must include at least one forecast year")
    if any(not isfinite(float(rate)) or rate <= -1 for rate in inputs.revenue_growth):
        raise ValueError("revenue growth rates must be finite and greater than -100%")
    if not isfinite(inputs.wacc) or inputs.wacc <= -1:
        raise ValueError("wacc must be finite and greater than -100%")
    if not isfinite(inputs.terminal_growth) or inputs.terminal_growth <= -1:
        raise ValueError("terminal_growth must be finite and greater than -100%")
    if inputs.wacc <= inputs.terminal_growth:
        raise ValueError("wacc must be greater than terminal_growth")
    if not isfinite(inputs.net_debt):
        raise ValueError("net_debt must be finite")
    if not isfinite(inputs.shares_outstanding) or inputs.shares_outstanding <= 0:
        raise ValueError("shares_outstanding must be a positive finite number")


def value_dcf(inputs: DCFInputs) -> DCFResult:
    """Forecast FCFF and derive enterprise, equity and per-share value.

    FCFF = EBIT * (1 - tax rate) + D&A - CapEx - change in NWC.
    Net working capital in the base year uses the first forecast year's NWC
    intensity, a simplifying assumption that is disclosed in project docs.
    """

    _validate(inputs)
    years = len(inputs.revenue_growth)
    margins = _expand(inputs.ebit_margin, years, "ebit_margin")
    tax_rates = _expand(inputs.tax_rate, years, "tax_rate")
    depreciation_rates = _expand(
        inputs.depreciation_pct_revenue, years, "depreciation_pct_revenue"
    )
    capex_rates = _expand(inputs.capex_pct_revenue, years, "capex_pct_revenue")
    nwc_rates = _expand(inputs.nwc_pct_revenue, years, "nwc_pct_revenue")

    if any(rate < 0 or rate > 1 for rate in tax_rates):
        raise ValueError("tax_rate must be between 0 and 1")

    forecast: list[ForecastYear] = []
    previous_revenue = float(inputs.base_revenue)
    previous_nwc = previous_revenue * nwc_rates[0]

    for index in range(years):
        year = index + 1
        revenue = previous_revenue * (1 + float(inputs.revenue_growth[index]))
        ebit = revenue * margins[index]
        nopat = ebit * (1 - tax_rates[index])
        depreciation = revenue * depreciation_rates[index]
        capital_expenditure = revenue * capex_rates[index]
        net_working_capital = revenue * nwc_rates[index]
        change_in_nwc = net_working_capital - previous_nwc
        fcff = nopat + depreciation - capital_expenditure - change_in_nwc
        discount_factor = 1 / ((1 + inputs.wacc) ** year)
        forecast.append(
            ForecastYear(
                year=year,
                revenue=revenue,
                ebit=ebit,
                nopat=nopat,
                depreciation=depreciation,
                capital_expenditure=capital_expenditure,
                net_working_capital=net_working_capital,
                change_in_net_working_capital=change_in_nwc,
                fcff=fcff,
                discount_factor=discount_factor,
                present_value_fcff=fcff * discount_factor,
            )
        )
        previous_revenue = revenue
        previous_nwc = net_working_capital

    terminal_fcff = forecast[-1].fcff * (1 + inputs.terminal_growth)
    terminal_value = terminal_fcff / (inputs.wacc - inputs.terminal_growth)
    present_value_terminal = terminal_value / ((1 + inputs.wacc) ** years)
    enterprise_value = sum(item.present_value_fcff for item in forecast) + present_value_terminal
    equity_value = enterprise_value - inputs.net_debt

    return DCFResult(
        forecast=tuple(forecast),
        terminal_value=terminal_value,
        present_value_terminal=present_value_terminal,
        enterprise_value=enterprise_value,
        equity_value=equity_value,
        value_per_share=equity_value / inputs.shares_outstanding,
    )

