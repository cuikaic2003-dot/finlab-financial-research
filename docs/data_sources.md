# Data sources and governance

## Versioned demonstration data

| Dataset | Provider | Method | Frequency | Sample | Accessed | License / restriction |
|---|---|---|---|---|---|---|
| `synthetic_financials.csv` | FinLab | Hand-authored synthetic example | Annual | 2022–2025 | 2026-10-17 | MIT repository license; not real issuer data |
| `synthetic_dcf_assumptions.json` | FinLab | Hand-authored scenario | Annual forecast | Five years | 2026-10-17 | MIT repository license; not an investment forecast |

The sample values are fictional and exist only to verify the research workflow.
They must not be presented as facts about a listed company.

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

