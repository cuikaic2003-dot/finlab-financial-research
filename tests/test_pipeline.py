import tempfile
import unittest
from pathlib import Path

from finlab.cli import run_case
from finlab.data.csv_loader import load_financial_periods


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]


class PipelineTests(unittest.TestCase):
    def test_loads_versioned_sample_data(self) -> None:
        observations = load_financial_periods(
            REPOSITORY_ROOT / "data/sample/synthetic_financials.csv"
        )

        self.assertEqual(len(observations), 4)
        self.assertEqual(observations[-1].period, "2025")

    def test_end_to_end_case_writes_traceable_report(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            output = Path(temporary_directory) / "report.md"
            result_path = run_case(
                financial_data=REPOSITORY_ROOT
                / "data/sample/synthetic_financials.csv",
                dcf_assumptions=REPOSITORY_ROOT
                / "data/sample/synthetic_dcf_assumptions.json",
                output=output,
                title="Test Research Case",
            )
            report = result_path.read_text(encoding="utf-8")

        self.assertIn("# Test Research Case", report)
        self.assertIn("synthetic demonstration data", report)
        self.assertIn("WACC / terminal-growth sensitivity", report)
        self.assertIn("not investment advice", report)


if __name__ == "__main__":
    unittest.main()

