#!/usr/bin/env python3
"""
Swynex Technologies - Security Analyst Internship (Curriculum V2 / Task 01)
Author: Akshat Jain (GitHub: AkshatJain0318)
Script: build_asset_register.py
Purpose: Validate synthetic practice-data.csv and build the Lab Asset Register
         recording ONLY supplied fictional assets (LAB-01, LAB-02, LAB-03) and
         their clearly labeled synthetic owners.
Constraints:
  - Preserve input field names: event_id, asset, service, severity, event_type, decision
  - Preserve event_id strictly as text
  - Never silently replace missing values (fail loudly on empty/missing fields)
  - Reject any asset outside the supplied fictional asset allowlist
  - Zero external dependencies (Python 3 standard library only)
"""

import argparse
import csv
import sys
from collections import Counter, defaultdict
from pathlib import Path

REQUIRED_FIELDS = ["event_id", "asset", "service", "severity", "event_type", "decision"]
SUPPLIED_FICTIONAL_ASSETS = {"LAB-01", "LAB-02", "LAB-03"}
ALLOWED_SEVERITIES = {"low", "medium", "high"}
ALLOWED_DECISIONS = {"allow", "deny", "review"}


def load_synthetic_owners(owners_path: Path) -> dict:
    if not owners_path.exists():
        raise FileNotFoundError(f"Synthetic owners file not found: {owners_path}")
    owners = {}
    with owners_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            asset = (row.get("asset") or "").strip()
            if asset:
                owners[asset] = {
                    "owner_id": (row.get("owner_id") or "").strip(),
                    "owner_role": (row.get("owner_role") or "").strip(),
                    "owner_team": (row.get("owner_team") or "").strip(),
                    "data_label": (row.get("data_label") or "synthetic").strip(),
                }
    return owners


def validate_and_load_events(input_path: Path) -> list:
    if not input_path.exists():
        raise FileNotFoundError(f"Input file not found: {input_path}")

    with input_path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        if not reader.fieldnames:
            raise ValueError("Input CSV is empty or missing header row.")

        missing_cols = [c for c in REQUIRED_FIELDS if c not in reader.fieldnames]
        if missing_cols:
            raise ValueError(f"Missing required columns: {missing_cols}")

        rows = list(reader)
        if len(rows) == 0:
            raise ValueError("Input CSV contains 0 data records (empty input).")

        errors = []
        seen_event_ids = set()

        for idx, row in enumerate(rows, start=2):
            # Check missing/blank values without silently replacing them
            for field in REQUIRED_FIELDS:
                val = row.get(field)
                if val is None or val.strip() == "":
                    errors.append(
                        f"Row {idx}: Missing/empty value in required field '{field}' "
                        f"(missing values are never silently replaced)."
                    )

            event_id = (row.get("event_id") or "").strip()
            asset = (row.get("asset") or "").strip()
            severity = (row.get("severity") or "").strip()
            decision = (row.get("decision") or "").strip()

            if event_id:
                if event_id in seen_event_ids:
                    errors.append(f"Row {idx}: Duplicate event_id '{event_id}'.")
                seen_event_ids.add(event_id)

            if asset and asset not in SUPPLIED_FICTIONAL_ASSETS:
                errors.append(
                    f"Row {idx}: Constraint violation — asset '{asset}' is not in "
                    f"supplied fictional assets {sorted(SUPPLIED_FICTIONAL_ASSETS)}."
                )

            if severity and severity not in ALLOWED_SEVERITIES:
                errors.append(
                    f"Row {idx}: Constraint violation — severity '{severity}' not in "
                    f"{sorted(ALLOWED_SEVERITIES)}."
                )

            if decision and decision not in ALLOWED_DECISIONS:
                errors.append(
                    f"Row {idx}: Constraint violation — decision '{decision}' not in "
                    f"{sorted(ALLOWED_DECISIONS)}."
                )

        if errors:
            raise ValueError("Validation failed:\n  - " + "\n  - ".join(errors))

        return rows


def build_register(input_path: Path, owners_path: Path, output_path: Path) -> list:
    events = validate_and_load_events(input_path)
    owners = load_synthetic_owners(owners_path)

    grouped = defaultdict(list)
    for row in events:
        grouped[row["asset"].strip()].append(row)

    register_rows = []
    for asset in sorted(grouped.keys()):
        if asset not in owners:
            raise ValueError(f"No synthetic owner mapped for supplied asset '{asset}'.")

        asset_events = grouped[asset]
        sev_counts = Counter(r["severity"].strip() for r in asset_events)
        dec_counts = Counter(r["decision"].strip() for r in asset_events)
        services = sorted({r["service"].strip() for r in asset_events})
        event_types = sorted({r["event_type"].strip() for r in asset_events})
        event_ids = [r["event_id"].strip() for r in asset_events]

        owner = owners[asset]
        register_rows.append(
            {
                "asset": asset,
                "owner_id": owner["owner_id"],
                "owner_role": owner["owner_role"],
                "owner_team": owner["owner_team"],
                "owner_source": "synthetic-asset-owners.csv (synthetic)",
                "asset_source": input_path.name,
                "data_classification": "synthetic_practice_data",
                "total_events": str(len(asset_events)),
                "services_observed": "; ".join(services),
                "event_types_observed": "; ".join(event_types),
                "severity_high_count": str(sev_counts.get("high", 0)),
                "severity_medium_count": str(sev_counts.get("medium", 0)),
                "severity_low_count": str(sev_counts.get("low", 0)),
                "decision_allow_count": str(dec_counts.get("allow", 0)),
                "decision_deny_count": str(dec_counts.get("deny", 0)),
                "decision_review_count": str(dec_counts.get("review", 0)),
                "event_ids_text": "; ".join(event_ids),
            }
        )

    output_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = list(register_rows[0].keys())
    with output_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(register_rows)

    return register_rows


def main() -> int:
    parser = argparse.ArgumentParser(description="Build synthetic lab asset register.")
    parser.add_argument(
        "--input",
        type=Path,
        default=Path("input/practice-data.csv"),
        help="Path to input event CSV (default: input/practice-data.csv)",
    )
    parser.add_argument(
        "--owners",
        type=Path,
        default=Path("input/synthetic-asset-owners.csv"),
        help="Path to synthetic owner mapping CSV",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("output/asset-register.csv"),
        help="Path to output asset register CSV",
    )
    args = parser.parse_args()

    try:
        rows = build_register(args.input, args.owners, args.output)
        print(
            f"SUCCESS: Generated asset register at {args.output} "
            f"with {len(rows)} supplied fictional assets: {[r['asset'] for r in rows]}"
        )
        return 0
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
