# Data sources and governance

## Versioned demonstration data

| Dataset | Provider | Method | Frequency | Sample | Accessed | License / restriction |
|---|---|---|---|---|---|---|
| `synthetic_financials.csv` | FinLab | Hand-authored synthetic example | Annual | 2022–2025 | 2026-10-17 | MIT repository license; not real issuer data |
| `synthetic_dcf_assumptions.json` | FinLab | Hand-authored scenario | Annual forecast | Five years | 2026-10-17 | MIT repository license; not an investment forecast |

The sample values are fictional and exist only to verify the research workflow.
They must not be presented as facts about a listed company.

## U.S. SEC EDGAR Company Facts importer

`finlab-sec-import` downloads one issuer's [Company Facts API](https://www.sec.gov/search-filings/edgar-application-programming-interfaces)
document using its CIK, or reads a previously saved document with `--input-json`.
The SEC API requires no API key, but automated requests must declare a descriptive
User-Agent with contact information and respect the SEC's
[access rules](https://www.sec.gov/search-filings/edgar-search-assistance/accessing-edgar-data).
This command makes one request per import. Do not run it in a tight polling loop.

```powershell
$env:FINLAB_SEC_USER_AGENT="FinLab Your Name contact@example.com"
finlab-sec-import --cik YOUR_CIK --years 4
```

The command writes a raw JSON snapshot, a normalized annual CSV and a field-level
provenance JSON under `data/derived/sec/`. This directory is ignored by Git. The
manifest records the SEC URL, import time, snapshot hash, CIK, entity name, source filing
accession and date, plus the US-GAAP tag selected for every field. The CSV uses
USD **millions**, a positive capital expenditure outflow, and fiscal-period end
dates as labels. If normalization fails, the raw snapshot is still saved for
inspecting the issuer's disclosed concepts. A saved snapshot can be reprocessed
without network access:

```powershell
finlab-sec-import --input-json data/derived/sec/CIK0000000000_companyfacts.json --years 4
```

The importer accepts annual 10-K or 10-K/A facts only. Each period's values must
come from one complete filing accession; it prefers the most recently filed
complete accession, which may include a restatement. It does not combine fields
from different filings, treat missing facts as zero, infer company-specific XBRL
tags, or map IFRS filings. If a required field is absent, the import stops and
lists the missing normalized fields. Review the source filing and field mapping
before using an output CSV. A fiscal-year end date is not necessarily the
calendar year-end. `OperatingIncomeLoss` is mapped to the existing `ebit`
column as an operating-income proxy; it is not necessarily identical to EBIT.
The `NetIncomeLoss` and `ProfitLoss` tags may also differ in treatment of
noncontrolling interests. When `Liabilities` is absent, total liabilities are
derived from `Assets - StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest`
within the same filing, less `RedeemableNoncontrollingInterestEquityCarryingAmount`
when disclosed separately. `ReceivablesNetCurrent` may include items beyond trade
accounts receivable, and `InterestExpenseDebt` may not include every financing
cost. The chosen tag or derivation is recorded for each field. Reconcile these
definitions before valuation.

The CSV can be passed to `finlab-research` with `--financial-data`. Supply a
separate DCF assumptions file with consistent USD-million amounts and shares in
millions; the command rejects the bundled synthetic assumptions for custom
financial data. Valuation assumptions are researcher inputs, not SEC facts.

## Real-data regression fixture

`tests/fixtures/walmart_fy2026_companyfacts_subset.json` contains only the
FY2026 US-GAAP facts used by this importer from Walmart Inc. (CIK 0000104169).
It was retrieved on 2026-12-11 from the SEC Company Facts API and reconciled
to Walmart's [FY2026 Form 10-K](https://www.sec.gov/Archives/edgar/data/104169/000010416926000055/wmt-20260131.htm).
It is a small regression fixture, not a full filing or a current-data feed.
The [SEC reuse policy](https://www.sec.gov/about/webmaster-frequently-asked-questions)
allows reuse of public EDGAR filing content. See the
[data check](../reports/real/walmart_sec_data_check.md) for the four-year import
and accounting reconciliation.

## Adding a real-company case

Create a separate case only after recording:

1. Company, security identifier and reporting currency.
2. Primary provider and original filing or API URL.
3. Retrieval method and access date.
4. Fiscal period, frequency, unit and every field definition.
5. Restatements, missing observations and normalization decisions.
6. Provider terms, redistribution permission and API-key requirements.

Do not commit paid datasets, confidential material, personal information or
credentials. Keep restricted raw files under `data/raw/`, which Git ignores.
Derived data should be published only when the source terms permit it.

## Required normalized CSV schema

`period`, `revenue`, `cost_of_goods_sold`, `ebit`, `net_income`, `total_assets`,
`total_liabilities`, `current_assets`, `current_liabilities`, `cash`,
`accounts_receivable`, `inventory`, `interest_expense`, `operating_cash_flow`,
and `capital_expenditure`.

Amounts must be numeric and consistently scaled. Capital expenditure is entered
as a positive cash outflow.

