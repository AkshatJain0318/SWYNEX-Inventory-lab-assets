#!/usr/bin/env python3
"""
Swynex Technologies - Security Analyst Internship (Curriculum V2 / Task 01)
Author: Akshat Jain (GitHub: AkshatJain0318)
Script: run_validation_tests.py
Purpose: Execute automated validation cases (T01-T04), capture real CLI output
         evidence in evidence/validation-test-log.txt, and populate
         output/validation-results.csv following validation-template.csv.
"""

import csv
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD_SCRIPT = ROOT / "scripts" / "build_asset_register.py"
OWNERS_FILE = ROOT / "input" / "synthetic-asset-owners.csv"
LOG_FILE = ROOT / "evidence" / "validation-test-log.txt"
RESULTS_CSV = ROOT / "output" / "validation-results.csv"


def run_case(cmd: list) -> tuple:
    proc = subprocess.run(
        cmd, cwd=str(ROOT), capture_output=True, text=True, check=False
    )
    combined = (proc.stdout or "") + (proc.stderr or "")
    return proc.returncode, combined.strip()


def main() -> int:
    log_lines = [
        "========================================================================",
        "SWYNEX SECURITY ANALYST INTERNSHIP - TASK 01 VALIDATION TEST LOG",
        "Intern / Author : Akshat Jain",
        f"Executed (UTC): {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')}",
        "Data Classification: Synthetic practice inputs only (no real PII/assets)",
        "========================================================================",
        "",
    ]

    test_cases = [
        {
            "test_id": "T01",
            "test_case": "Normal input (practice-data.csv, 24 records)",
            "cmd": [
                sys.executable,
                "scripts/build_asset_register.py",
                "--input",
                "input/practice-data.csv",
                "--owners",
                "input/synthetic-asset-owners.csv",
                "--output",
                "output/asset-register.csv",
            ],
            "expected": (
                "Exit code 0; output/asset-register.csv generated with exactly 3 supplied "
                "fictional assets (LAB-01, LAB-02, LAB-03), 24 total events accounted for, "
                "and synthetic owners mapped."
            ),
            "check": lambda rc, out: rc == 0
            and "LAB-01" in out
            and "LAB-02" in out
            and "LAB-03" in out
            and (ROOT / "output/asset-register.csv").exists(),
        },
        {
            "test_id": "T02",
            "test_case": "Missing or empty input (tests/test-empty-input.csv, 0 data rows)",
            "cmd": [
                sys.executable,
                "scripts/build_asset_register.py",
                "--input",
                "tests/test-empty-input.csv",
                "--owners",
                "input/synthetic-asset-owners.csv",
                "--output",
                "evidence/tmp-t02-output.csv",
            ],
            "expected": (
                "Non-zero exit code (1); pipeline rejects empty input with explicit error "
                "message and does not write an empty or fabricated asset register."
            ),
            "check": lambda rc, out: rc == 1
            and "0 data records" in out
            and not (ROOT / "evidence/tmp-t02-output.csv").exists(),
        },
        {
            "test_id": "T03",
            "test_case": "Constraint violation (tests/test-constraint-violation.csv: unsupplied asset PROD-01 & invalid severity 'critical')",
            "cmd": [
                sys.executable,
                "scripts/build_asset_register.py",
                "--input",
                "tests/test-constraint-violation.csv",
                "--owners",
                "input/synthetic-asset-owners.csv",
                "--output",
                "evidence/tmp-t03-output.csv",
            ],
            "expected": (
                "Non-zero exit code (1); pipeline rejects unsupplied asset 'PROD-01' and "
                "invalid severity 'critical', preventing unauthorized assets from entering register."
            ),
            "check": lambda rc, out: rc == 1
            and "PROD-01" in out
            and "critical" in out
            and not (ROOT / "evidence/tmp-t03-output.csv").exists(),
        },
        {
            "test_id": "T04",
            "test_case": "Missing field without silent replacement (tests/test-missing-field.csv: blank severity)",
            "cmd": [
                sys.executable,
                "scripts/build_asset_register.py",
                "--input",
                "tests/test-missing-field.csv",
                "--owners",
                "input/synthetic-asset-owners.csv",
                "--output",
                "evidence/tmp-t04-output.csv",
            ],
            "expected": (
                "Non-zero exit code (1); pipeline flags missing value in required field 'severity' "
                "and refuses to silently replace or impute the missing value."
            ),
            "check": lambda rc, out: rc == 1
            and "Missing/empty value in required field 'severity'" in out
            and not (ROOT / "evidence/tmp-t04-output.csv").exists(),
        },
    ]

    results = []
    all_passed = True

    for tc in test_cases:
        rc, out = run_case(tc["cmd"])
        passed = tc["check"](rc, out)
        if not passed:
            all_passed = False

        # Extra verification for T01 row count and event sum
        extra_note = ""
        if tc["test_id"] == "T01" and passed:
            with (ROOT / "output/asset-register.csv").open(newline="", encoding="utf-8") as f:
                reg_rows = list(csv.DictReader(f))
            total_events = sum(int(r["total_events"]) for r in reg_rows)
            assets_found = [r["asset"] for r in reg_rows]
            extra_note = (
                f" Verified {len(reg_rows)} rows ({', '.join(assets_found)}) "
                f"accounting for {total_events}/24 events."
            )

        observed = f"Exit code {rc}. Output: {out.replace(chr(10), ' | ')}{extra_note}"
        status = "PASS" if passed else "FAIL"
        evidence_ref = (
            f"evidence/validation-test-log.txt (Section {tc['test_id']}); "
            f"input={tc['cmd'][3]}"
        )

        results.append(
            {
                "test_id": tc["test_id"],
                "test_case": tc["test_case"],
                "expected": tc["expected"],
                "observed": observed,
                "pass_fail": status,
                "evidence": evidence_ref,
            }
        )

        log_lines.extend(
            [
                f"--- [{tc['test_id']}] {tc['test_case']} ---",
                f"Command   : python3 {' '.join(tc['cmd'][1:])}",
                f"Exit Code : {rc}",
                f"Status    : {status}",
                "Output    :",
                out,
                "",
            ]
        )

    LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
    LOG_FILE.write_text("\n".join(log_lines), encoding="utf-8")

    RESULTS_CSV.parent.mkdir(parents=True, exist_ok=True)
    with RESULTS_CSV.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=[
                "test_id",
                "test_case",
                "expected",
                "observed",
                "pass_fail",
                "evidence",
            ],
        )
        writer.writeheader()
        writer.writerows(results)

    print(
        f"Validation complete: {sum(1 for r in results if r['pass_fail'] == 'PASS')}/"
        f"{len(results)} tests passed."
    )
    return 0 if all_passed else 1


if __name__ == "__main__":
    sys.exit(main())
