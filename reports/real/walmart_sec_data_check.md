# Walmart SEC financial-data check

This is a reproducibility check of the SEC importer, not a valuation or an
investment conclusion. Source: Walmart Inc. (CIK `0000104169`),
[SEC Company Facts](https://data.sec.gov/api/xbrl/companyfacts/CIK0000104169.json),
accessed 2026-12-11. The latest period is backed by Walmart's
[FY2026 Form 10-K](https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/wmt-20260131.htm).
All amounts below are **USD millions**. Fiscal years end January 31.

| Fiscal year end | Total revenue | Total assets | Total liabilities | Operating cash flow | Capital expenditure | Free cash flow |
|---|---:|---:|---:|---:|---:|---:|
| 2023-01-31 | 611,289 | 243,197 | 159,206 | 28,841 | 16,857 | 11,984 |
| 2024-01-31 | 648,125 | 252,399 | 161,828 | 35,726 | 20,606 | 15,120 |
| 2025-01-31 | 680,985 | 260,823 | 163,131 | 36,443 | 23,783 | 12,660 |
| 2026-01-31 | 713,163 | 284,668 | 178,488 | 41,565 | 26,642 | 14,923 |

The FY2026 10-K reports total revenue of 713,163 and total assets of 284,668.
Walmart reports redeemable noncontrolling interest separately from liabilities
and shareholders' equity. The importer therefore derives FY2026 total
liabilities as `284,668 - 105,887 - 293 = 178,488`, using facts from the same
10-K accession (`0000104169-26-000055`). The five reported liability groups
also sum to 178,488. This catches an overstatement that would occur if the
redeemable interest were counted as a liability.

The importer uses `Revenues` rather than the smaller net-sales tag and records
every selected tag or derivation in its local provenance manifest. Its
`ReceivablesNetCurrent` and `InterestExpenseDebt` mappings should be treated as
proxies when interpreting ratios. No WACC, growth forecast, net-debt bridge or
per-share valuation was inferred from the SEC data.

The compact [FY2026 regression fixture](../../tests/fixtures/walmart_fy2026_companyfacts_subset.json)
contains the actual SEC facts used for the latest year. Run the offline check:

```powershell
python -m pip install -e .
python -m unittest discover -s tests -p test_sec_companyfacts.py -v
```

For a fresh online import, set an SEC-compliant `FINLAB_SEC_USER_AGENT` and run
`finlab-sec-import --cik 104169 --years 4`. Generated raw and normalized files
are kept under the Git-ignored `data/derived/sec/` directory.
