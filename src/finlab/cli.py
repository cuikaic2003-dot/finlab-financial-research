"""Command-line interface for a reproducible FinLab research case."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from finlab.accounting.ratios import calculate_financial_ratios
from finlab.data.csv_loader import load_financial_periods
from finlab.reporting.markdown import build_research_report
from finlab.valuation.dcf import DCFInputs, value_dcf
from finlab.valuation.sensitivity import dcf_sensitivity

SAMPLE_FINANCIALS = Path("data/sample/synthetic_financials.csv")
SAMPLE_ASSUMPTIONS = Path("data/sample/synthetic_dcf_assumptions.json")


def _load_dcf_inputs(path: Path) -> DCFInputs:
    with path.open("r", encoding="utf-8") as handle:
        payload = json.load(handle)
    try:
        return DCFInputs(**payload)
    except TypeError as exc:
        raise ValueError(f"invalid DCF input schema: {exc}") from exc


def run_case(
    financial_data: Path,
    dcf_assumptions: Path,
    output: Path,
    title: str,
    data_note: str | None = None,
) -> Path:
    """Run the complete sample research pipeline and return the output path."""

    if (
        financial_data.resolve() != SAMPLE_FINANCIALS.resolve()
        and dcf_assumptions.resolve() == SAMPLE_ASSUMPTIONS.resolve()
    ):
        raise ValueError("custom financial data requires custom DCF assumptions")

    periods = load_financial_periods(financial_data)
    ratios = calculate_financial_ratios(periods)
    inputs = _load_dcf_inputs(dcf_assumptions)
    result = value_dcf(inputs)
    sensitivity = dcf_sensitivity(
        inputs,
        wacc_values=(0.08, 0.09, 0.10, 0.11, 0.12),
        terminal_growth_values=(0.01, 0.02, 0.03, 0.04),
    )
    if data_note is None:
        if financial_data.resolve() == SAMPLE_FINANCIALS.resolve():
            data_note = (
                "The repository's `data/sample` files are synthetic demonstration data. "
                "They do not represent any listed company or a tradeable security."
            )
        else:
            data_note = (
                f"Financial inputs were loaded from `{financial_data}`. "
                "Check the accompanying source and normalization record before using these figures."
            )
    report = build_research_report(
        title=title,
        ratios=ratios,
        inputs=inputs,
        result=result,
        sensitivity=sensitivity,
        data_note=data_note,
    )
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(report, encoding="utf-8")
    return output


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--financial-data",
        type=Path,
        default=SAMPLE_FINANCIALS,
    )
    parser.add_argument(
        "--dcf-assumptions",
        type=Path,
        default=SAMPLE_ASSUMPTIONS,
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("reports/generated/synthetic_company_research.md"),
    )
    parser.add_argument("--title", default="Synthetic Company — Financial Analysis and DCF")
    parser.add_argument("--data-note", help="Source and limitation note included in the report")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()
    if (
        args.financial_data.resolve() != SAMPLE_FINANCIALS.resolve()
        and args.dcf_assumptions.resolve() == SAMPLE_ASSUMPTIONS.resolve()
    ):
        parser.error("custom financial data requires custom --dcf-assumptions")
    output = run_case(
        financial_data=args.financial_data,
        dcf_assumptions=args.dcf_assumptions,
        output=args.output,
        title=args.title,
        data_note=args.data_note,
    )
    print(f"Report written to {output}")


if __name__ == "__main__":
    main()

