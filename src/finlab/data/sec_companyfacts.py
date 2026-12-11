"""Import annual US-GAAP financial statements from SEC EDGAR Company Facts."""

from __future__ import annotations

import csv
import hashlib
import json
import os
from dataclasses import asdict, fields
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from finlab.accounting.ratios import FinancialPeriod

SEC_API = "https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"

# Each alternative is a distinct standardized US-GAAP concept. The importer
# records the concept actually used and never substitutes a missing value with 0.
CONCEPTS: dict[str, tuple[str, ...]] = {
    "revenue": (
        "Revenues",
        "RevenueFromContractWithCustomerExcludingAssessedTax",
        "SalesRevenueNet",
    ),
    "cost_of_goods_sold": (
        "CostOfRevenue",
        "CostOfGoodsAndServicesSold",
        "CostOfGoodsSold",
    ),
    "ebit": ("OperatingIncomeLoss",),
    "net_income": ("NetIncomeLoss", "ProfitLoss"),
    "total_assets": ("Assets",),
    "total_liabilities": ("Liabilities",),
    "current_assets": ("AssetsCurrent",),
    "current_liabilities": ("LiabilitiesCurrent",),
    "cash": ("CashAndCashEquivalentsAtCarryingValue",),
    "accounts_receivable": (
        "AccountsReceivableNetCurrent",
        "AccountsNotesAndOtherReceivablesNetCurrent",
        "ReceivablesNetCurrent",
    ),
    "inventory": ("InventoryNet",),
    "interest_expense": ("InterestExpense", "InterestAndDebtExpense", "InterestExpenseDebt"),
    "operating_cash_flow": ("NetCashProvidedByUsedInOperatingActivities",),
    "capital_expenditure": ("PaymentsToAcquirePropertyPlantAndEquipment",),
}

INSTANT_FIELDS = {
    "total_assets",
    "total_liabilities",
    "current_assets",
    "current_liabilities",
    "cash",
    "accounts_receivable",
    "inventory",
}


def normalize_cik(cik: str | int) -> str:
    value = str(cik).strip()
    if not value.isascii() or not value.isdigit() or len(value) > 10:
        raise ValueError("CIK must contain 1 to 10 digits")
    return value.zfill(10)


def fetch_companyfacts(cik: str | int, user_agent: str) -> dict:
    """Fetch one SEC Company Facts document with a declared contact."""
    padded_cik = normalize_cik(cik)
    if not user_agent.strip() or "@" not in user_agent:
        raise ValueError("SEC User-Agent must include a name and contact email")
    url = SEC_API.format(cik=padded_cik)
    request = Request(url, headers={"User-Agent": user_agent, "Accept": "application/json"})
    try:
        with urlopen(request, timeout=30) as response:
            payload = json.load(response)
    except HTTPError as exc:
        raise RuntimeError(f"SEC request failed with HTTP {exc.code}: {url}") from exc
    except (URLError, TimeoutError) as exc:
        raise RuntimeError(f"SEC request failed: {exc}") from exc
    if not isinstance(payload, dict) or not isinstance(payload.get("facts"), dict):
        raise ValueError("SEC response is not a Company Facts document")
    return payload


def _annual_duration(fact: dict) -> bool:
    try:
        days = (date.fromisoformat(fact["end"]) - date.fromisoformat(fact["start"])).days
    except (KeyError, TypeError, ValueError):
        return False
    return 330 <= days <= 400


def _facts_for(payload: dict, tag: str) -> list[dict]:
    concept = payload.get("facts", {}).get("us-gaap", {}).get(tag, {})
    units = concept.get("units", {}) if isinstance(concept, dict) else {}
    facts = units.get("USD", []) if isinstance(units, dict) else []
    return facts if isinstance(facts, list) else []


def _select_tags(
    payload: dict,
    tags: tuple[str, ...],
    instant: bool,
    accession: str,
    start: str,
    end: str,
) -> tuple[float, str] | None:
    for tag in tags:
        matches = [
            fact
            for fact in _facts_for(payload, tag)
            if fact.get("accn") == accession
            and fact.get("end") == end
            and ("start" not in fact if instant else fact.get("start") == start)
            and isinstance(fact.get("val"), (int, float))
        ]
        if matches:
            values = {float(fact["val"]) for fact in matches}
            if len(values) != 1:
                raise ValueError(f"conflicting SEC facts for {tag} in {accession}")
            return values.pop(), tag
    return None


def _select_field(
    payload: dict, field: str, accession: str, start: str, end: str
) -> tuple[float, str] | None:
    selected = _select_tags(
        payload, CONCEPTS[field], field in INSTANT_FIELDS, accession, start, end
    )
    if selected is not None or field != "total_liabilities":
        return selected
    assets = _select_tags(payload, CONCEPTS["total_assets"], True, accession, start, end)
    equity = _select_tags(
        payload,
        ("StockholdersEquityIncludingPortionAttributableToNoncontrollingInterest",),
        True,
        accession,
        start,
        end,
    )
    if assets is None or equity is None:
        return None
    redeemable = _select_tags(
        payload,
        ("RedeemableNoncontrollingInterestEquityCarryingAmount",),
        True,
        accession,
        start,
        end,
    )
    liabilities = assets[0] - equity[0] - (redeemable[0] if redeemable else 0)
    if liabilities < 0:
        raise ValueError(f"derived liabilities are negative in {accession}")
    source = f"{assets[1]} - {equity[1]}"
    if redeemable:
        source += f" - {redeemable[1]}"
    return liabilities, source


def normalize_annual_companyfacts(
    payload: dict, years: int = 4
) -> tuple[list[FinancialPeriod], list[dict]]:
    """Select complete annual 10-K observations without mixing filing accessions.

    The newest complete filing for each fiscal period is used, including later
    comparative restatements. All fields for a period come from that one filing.
    """
    if years < 1:
        raise ValueError("years must be positive")
    facts = [
        fact
        for tag in CONCEPTS["revenue"]
        for fact in _facts_for(payload, tag)
        if fact.get("form") in {"10-K", "10-K/A"}
        and _annual_duration(fact)
        and fact.get("accn")
        and fact.get("filed")
    ]
    ends = sorted({fact["end"] for fact in facts}, reverse=True)[:years]
    if len(ends) < years:
        raise ValueError(f"only {len(ends)} annual SEC periods found; requested {years}")

    periods: list[FinancialPeriod] = []
    provenance: list[dict] = []
    for end in ends:
        candidates = sorted(
            (fact for fact in facts if fact["end"] == end),
            key=lambda fact: (fact["filed"], fact["accn"]),
            reverse=True,
        )
        best_missing: list[str] = []
        for candidate in candidates:
            start, accession = candidate["start"], candidate["accn"]
            values: dict[str, float] = {}
            tags: dict[str, str] = {}
            missing: list[str] = []
            for field in CONCEPTS:
                selected = _select_field(payload, field, accession, start, end)
                if selected is None:
                    missing.append(field)
                else:
                    values[field], tags[field] = selected
            if not missing:
                if values["capital_expenditure"] < 0:
                    raise ValueError(f"negative capital expenditure in {accession}")
                period = FinancialPeriod(
                    period=end,
                    **{field: value / 1_000_000 for field, value in values.items()},
                )
                periods.append(period)
                provenance.append(
                    {
                        "period": end,
                        "start": start,
                        "end": end,
                        "accession": accession,
                        "form": candidate["form"],
                        "filed": candidate["filed"],
                        "us_gaap_tags": tags,
                    }
                )
                break
            if not best_missing or len(missing) < len(best_missing):
                best_missing = missing
        else:
            raise ValueError(
                f"no complete 10-K facts for {end}; missing: {', '.join(best_missing)}"
            )
    periods.reverse()
    provenance.reverse()
    return periods, provenance


def import_companyfacts(
    payload: dict, output_dir: str | Path, years: int = 4
) -> tuple[Path, Path, Path]:
    """Save the source snapshot, normalized CSV and field-level provenance."""
    cik = normalize_cik(payload.get("cik", ""))
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    prefix = f"CIK{cik}"
    raw_path = directory / f"{prefix}_companyfacts.json"
    csv_path = directory / f"{prefix}_annual.csv"
    manifest_path = directory / f"{prefix}_provenance.json"
    raw_text = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    raw_path.write_text(raw_text, encoding="utf-8")
    try:
        periods, sources = normalize_annual_companyfacts(payload, years=years)
    except ValueError as exc:
        raise ValueError(f"{exc}; SEC snapshot saved at {raw_path}") from exc
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        fieldnames = [field.name for field in fields(FinancialPeriod)]
        writer = csv.DictWriter(handle, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(asdict(period) for period in periods)
    manifest = {
        "provider": "U.S. Securities and Exchange Commission, EDGAR Company Facts",
        "api_url": SEC_API.format(cik=cik),
        "imported_at_utc": datetime.now(timezone.utc).isoformat(),
        "snapshot_sha256": hashlib.sha256(raw_text.encode("utf-8")).hexdigest(),
        "cik": cik,
        "entity_name": payload.get("entityName"),
        "currency": "USD",
        "amount_scale": "millions",
        "selection": "one complete 10-K or 10-K/A accession per annual period",
        "periods": sources,
    }
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return raw_path, csv_path, manifest_path


def main() -> None:
    """Entry point for the SEC import command."""
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument("--cik", help="SEC Central Index Key, with or without leading zeros")
    source.add_argument("--input-json", type=Path, help="Previously saved Company Facts JSON")
    parser.add_argument("--years", type=int, default=4)
    parser.add_argument("--output-dir", type=Path, default=Path("data/derived/sec"))
    parser.add_argument(
        "--user-agent",
        default=os.environ.get("FINLAB_SEC_USER_AGENT", ""),
        help="Name and contact email required by SEC; or set FINLAB_SEC_USER_AGENT",
    )
    args = parser.parse_args()
    if args.input_json:
        payload = json.loads(args.input_json.read_text(encoding="utf-8"))
    else:
        payload = fetch_companyfacts(args.cik, args.user_agent)
    raw_path, csv_path, manifest_path = import_companyfacts(payload, args.output_dir, args.years)
    print(f"SEC snapshot: {raw_path}")
    print(f"Normalized annual CSV: {csv_path}")
    print(f"Provenance: {manifest_path}")


if __name__ == "__main__":
    main()
