import tempfile
import unittest
from pathlib import Path
from shutil import copyfile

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

    def test_custom_financial_input_is_not_labeled_synthetic(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            financial_data = Path(temporary_directory) / "custom.csv"
            copyfile(REPOSITORY_ROOT / "data/sample/synthetic_financials.csv", financial_data)
            assumptions = Path(temporary_directory) / "assumptions.json"
            copyfile(REPOSITORY_ROOT / "data/sample/synthetic_dcf_assumptions.json", assumptions)
            output = Path(temporary_directory) / "report.md"
            run_case(
                financial_data=financial_data,
                dcf_assumptions=assumptions,
                output=output,
                title="Custom Input",
            )
            report = output.read_text(encoding="utf-8")

        self.assertIn("Financial inputs were loaded from", report)
        self.assertNotIn("synthetic demonstration data", report)

    def test_custom_financial_input_requires_custom_dcf_assumptions(self) -> None:
        with self.assertRaisesRegex(ValueError, "custom DCF assumptions"):
            run_case(
                financial_data=Path("data/derived/sec/example.csv"),
                dcf_assumptions=REPOSITORY_ROOT
                / "data/sample/synthetic_dcf_assumptions.json",
                output=Path("reports/generated/example.md"),
                title="Example",
            )


if __name__ == "__main__":
    unittest.main()

