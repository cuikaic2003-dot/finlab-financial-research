"""Generate the repository's complete synthetic research case."""

from pathlib import Path

from finlab.cli import run_case


if __name__ == "__main__":
    repository_root = Path(__file__).resolve().parents[1]
    destination = run_case(
        financial_data=repository_root / "data/sample/synthetic_financials.csv",
        dcf_assumptions=repository_root / "data/sample/synthetic_dcf_assumptions.json",
        output=repository_root / "reports/generated/synthetic_company_research.md",
        title="Synthetic Company — Financial Analysis and DCF",
    )
    print(f"Report written to {destination}")

