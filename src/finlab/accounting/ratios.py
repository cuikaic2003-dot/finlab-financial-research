"""Deterministic financial-ratio calculations.

Amounts must use a consistent currency and scale. Capital expenditure is
represented as a positive cash outflow. A ratio is returned as ``None`` when
the necessary observation is missing or its denominator is zero.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from math import isfinite
from typing import Iterable


Number = int | float


@dataclass(frozen=True)
class FinancialPeriod:
    """Normalized income-statement, balance-sheet and cash-flow observations."""

    period: str
    revenue: float
    cost_of_goods_sold: float
    ebit: float
    net_income: float
    total_assets: float
    total_liabilities: float
    current_assets: float
    current_liabilities: float
    cash: float
    accounts_receivable: float
    inventory: float
    interest_expense: float
    operating_cash_flow: float
    capital_expenditure: float

    def __post_init__(self) -> None:
        if not self.period.strip():
            raise ValueError("period must not be empty")
        for field, value in asdict(self).items():
            if field == "period":
                continue
            if not isinstance(value, (int, float)) or not isfinite(float(value)):
                raise ValueError(f"{field} must be a finite number")


def _safe_divide(numerator: Number, denominator: Number) -> float | None:
    if denominator == 0:
        return None
    return float(numerator / denominator)


def _average(current: Number, previous: Number | None) -> float:
    return float(current if previous is None else (current + previous) / 2)


def calculate_financial_ratios(
    periods: Iterable[FinancialPeriod],
) -> list[dict[str, str | float | None]]:
    """Calculate profitability, solvency, efficiency and cash-flow metrics.

    Input order is retained and is assumed to be chronological. Average balance
    sheet values use the preceding observation when available; the first period
    uses its closing balance and is explicitly marked by ``uses_average_balance``.
    """

    observations = list(periods)
    if not observations:
        raise ValueError("at least one financial period is required")
    if len({item.period for item in observations}) != len(observations):
        raise ValueError("period labels must be unique")

    results: list[dict[str, str | float | None]] = []
    previous: FinancialPeriod | None = None

    for current in observations:
        average_assets = _average(
            current.total_assets, previous.total_assets if previous else None
        )
        average_equity = _average(
            current.total_assets - current.total_liabilities,
            previous.total_assets - previous.total_liabilities if previous else None,
        )
        average_receivables = _average(
            current.accounts_receivable,
            previous.accounts_receivable if previous else None,
        )
        average_inventory = _average(
            current.inventory, previous.inventory if previous else None
        )
        net_working_capital = current.current_assets - current.current_liabilities
        previous_nwc = (
            previous.current_assets - previous.current_liabilities if previous else None
        )

        results.append(
            {
                "period": current.period,
                "gross_margin": _safe_divide(
                    current.revenue - current.cost_of_goods_sold, current.revenue
                ),
                "operating_margin": _safe_divide(current.ebit, current.revenue),
                "net_margin": _safe_divide(current.net_income, current.revenue),
                "return_on_assets": _safe_divide(current.net_income, average_assets),
                "return_on_equity": _safe_divide(current.net_income, average_equity),
                "current_ratio": _safe_divide(
                    current.current_assets, current.current_liabilities
                ),
                "quick_ratio": _safe_divide(
                    current.cash + current.accounts_receivable,
                    current.current_liabilities,
                ),
                "debt_to_assets": _safe_divide(
                    current.total_liabilities, current.total_assets
                ),
                "interest_coverage": _safe_divide(
                    current.ebit, current.interest_expense
                ),
                "receivables_turnover": _safe_divide(
                    current.revenue, average_receivables
                ),
                "inventory_turnover": _safe_divide(
                    current.cost_of_goods_sold, average_inventory
                ),
                "asset_turnover": _safe_divide(current.revenue, average_assets),
                "operating_cash_flow_to_net_income": _safe_divide(
                    current.operating_cash_flow, current.net_income
                ),
                "free_cash_flow": current.operating_cash_flow
                - current.capital_expenditure,
                "net_working_capital": net_working_capital,
                "change_in_net_working_capital": (
                    None if previous_nwc is None else net_working_capital - previous_nwc
                ),
                "uses_average_balance": 0.0 if previous is None else 1.0,
            }
        )
        previous = current

    return results

