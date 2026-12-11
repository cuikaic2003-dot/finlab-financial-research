import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from finlab.data.csv_loader import load_financial_periods
from finlab.data.sec_companyfacts import (
    CONCEPTS,
    INSTANT_FIELDS,
    fetch_companyfacts,
    import_companyfacts,
    normalize_annual_companyfacts,
    normalize_cik,
)

REAL_SEC_FIXTURE = Path(__file__).parent / "fixtures/walmart_fy2026_companyfacts_subset.json"


def companyfacts_fixture() -> dict:
    facts: dict[str, dict] = {}
    filings = [
        ("2023-01-01", "2023-12-31", "0000000001-24-001", "2024-02-01", 100),
        ("2023-01-01", "2023-12-31", "0000000001-25-001", "2025-02-01", 110),
        ("2024-01-01", "2024-12-31", "0000000001-25-001", "2025-02-01", 120),
    ]
    for field, tags in CONCEPTS.items():
        tag = tags[0]
        observations = []
        for start, end, accession, filed, revenue in filings:
            fact = {
                "end": end,
                "val": revenue * 1_000_000 if field == "revenue" else 5_000_000,
                "accn": accession,
                "form": "10-K",
                "filed": filed,
            }
            if field not in INSTANT_FIELDS:
                fact["start"] = start
            observations.append(fact)
        facts[tag] = {"units": {"USD": observations}}
    return {"cik": 1, "entityName": "Fixture Inc.", "facts": {"us-gaap": facts}}


class SECCompanyFactsTests(unittest.TestCase):
    def test_real_walmart_fy2026_subset_matches_filing(self) -> None:
        payload = json.loads(REAL_SEC_FIXTURE.read_text(encoding="utf-8"))
        periods, sources = normalize_annual_companyfacts(payload, years=1)

        self.assertEqual(periods[0].period, "2026-01-31")
        self.assertEqual(periods[0].revenue, 713_163.0)
        self.assertEqual(periods[0].total_assets, 284_668.0)
        self.assertEqual(periods[0].total_liabilities, 178_488.0)
        self.assertEqual(sources[0]["accession"], "0000104169-26-000055")

    def test_fetch_uses_padded_cik_and_declared_contact(self) -> None:
        response = io.BytesIO(json.dumps(companyfacts_fixture()).encode("utf-8"))
        with patch("finlab.data.sec_companyfacts.urlopen", return_value=response) as opener:
            payload = fetch_companyfacts("1", "FinLab Research contact@example.com")

        self.assertEqual(payload["entityName"], "Fixture Inc.")
        request = opener.call_args.args[0]
        self.assertEqual(
            request.full_url,
            "https://data.sec.gov/api/xbrl/companyfacts/CIK0000000001.json",
        )
        self.assertEqual(request.get_header("User-agent"), "FinLab Research contact@example.com")

    def test_selects_latest_complete_filing_without_mixing_accessions(self) -> None:
        periods, provenance = normalize_annual_companyfacts(companyfacts_fixture(), years=2)

        self.assertEqual([period.period for period in periods], ["2023-12-31", "2024-12-31"])
        self.assertEqual([period.revenue for period in periods], [110.0, 120.0])
        self.assertEqual(provenance[0]["accession"], "0000000001-25-001")
        self.assertEqual(provenance[0]["us_gaap_tags"]["revenue"], CONCEPTS["revenue"][0])

    def test_refuses_incomplete_filing_instead_of_filling_zero(self) -> None:
        payload = companyfacts_fixture()
        del payload["facts"]["us-gaap"][CONCEPTS["interest_expense"][0]]

        with self.assertRaisesRegex(ValueError, "missing: interest_expense"):
            normalize_annual_companyfacts(payload, years=2)

        with tempfile.TemporaryDirectory() as temporary_directory:
            with self.assertRaisesRegex(ValueError, "SEC snapshot saved at"):
                import_companyfacts(payload, temporary_directory, years=2)
            snapshot = Path(temporary_directory) / "CIK0000000001_companyfacts.json"
            self.assertTrue(snapshot.exists())

    def test_derived_liabilities_exclude_redeemable_noncontrolling_interest(self) -> None:
        payload = companyfacts_fixture()
        facts = payload["facts"]["us-gaap"]
        del facts["Liabilities"]
        for tag, value in (
            ("StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest", 2_000_000),
            ("RedeemableNoncontrollingInterestEquityCarryingAmount", 250_000),
        ):
            facts[tag] = {
                "units": {
                    "USD": [
                        {
                            "end": "2024-12-31",
                            "val": value,
                            "accn": "0000000001-25-001",
                            "form": "10-K",
                            "filed": "2025-02-01",
                        }
                    ]
                }
            }

        periods, sources = normalize_annual_companyfacts(payload, years=1)

        self.assertEqual(periods[0].total_liabilities, 2.75)
        source = sources[0]["us_gaap_tags"]["total_liabilities"]
        self.assertIn("RedeemableNoncontrollingInterestEquityCarryingAmount", source)

    def test_exports_reproducible_snapshot_csv_and_provenance(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            raw_path, csv_path, manifest_path = import_companyfacts(
                companyfacts_fixture(), Path(temporary_directory), years=2
            )
            observations = load_financial_periods(csv_path)
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

            self.assertTrue(raw_path.exists())
            self.assertEqual(len(observations), 2)
            self.assertEqual(observations[-1].revenue, 120.0)
            self.assertEqual(manifest["cik"], "0000000001")
            self.assertEqual(manifest["amount_scale"], "millions")
            self.assertEqual(len(manifest["snapshot_sha256"]), 64)

    def test_rejects_invalid_cik(self) -> None:
        self.assertEqual(normalize_cik("320193"), "0000320193")
        with self.assertRaisesRegex(ValueError, "CIK"):
            normalize_cik("AAPL")


if __name__ == "__main__":
    unittest.main()
