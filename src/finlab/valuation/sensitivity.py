"""DCF sensitivity analysis."""

from __future__ import annotations

from dataclasses import replace
from typing import Iterable

from finlab.valuation.dcf import DCFInputs, value_dcf


def dcf_sensitivity(
    inputs: DCFInputs,
    wacc_values: Iterable[float],
    terminal_growth_values: Iterable[float],
) -> dict[float, dict[float, float | None]]:
    """Return per-share values indexed by WACC and terminal growth.

    Invalid cells where WACC is not greater than terminal growth are represented
    by ``None`` instead of stopping the whole grid.
    """

    waccs = [float(item) for item in wacc_values]
    growth_rates = [float(item) for item in terminal_growth_values]
    if not waccs or not growth_rates:
        raise ValueError("sensitivity axes must not be empty")
    if len(set(waccs)) != len(waccs) or len(set(growth_rates)) != len(growth_rates):
        raise ValueError("sensitivity axis values must be unique")

    matrix: dict[float, dict[float, float | None]] = {}
    for wacc in waccs:
        matrix[wacc] = {}
        for growth in growth_rates:
            if wacc <= growth:
                matrix[wacc][growth] = None
                continue
            scenario = replace(inputs, wacc=wacc, terminal_growth=growth)
            matrix[wacc][growth] = value_dcf(scenario).value_per_share
    return matrix

