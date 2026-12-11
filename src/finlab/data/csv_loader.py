"""Load normalized financial observations from CSV."""

from __future__ import annotations

import csv
from dataclasses import fields
from pathlib import Path

from finlab.accounting.ratios import FinancialPeriod


def load_financial_periods(path: str | Path) -> list[FinancialPeriod]:
    """Read a UTF-8 CSV file into validated ``FinancialPeriod`` instances."""

    source = Path(path)
    required = {field.name for field in fields(FinancialPeriod)}
    with source.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        actual = set(reader.fieldnames or [])
        missing = required - actual
        if missing:
            raise ValueError(f"missing CSV columns: {', '.join(sorted(missing))}")

        observations: list[FinancialPeriod] = []
        for line_number, row in enumerate(reader, start=2):
            try:
                values = {
                    name: row[name] if name == "period" else float(row[name])
                    for name in required
                }
                observations.append(FinancialPeriod(**values))
            except (TypeError, ValueError) as exc:
                raise ValueError(f"invalid value on CSV line {line_number}: {exc}") from exc

    if not observations:
        raise ValueError("financial CSV contains no observations")
    return observations

