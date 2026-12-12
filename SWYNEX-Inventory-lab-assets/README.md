# SWYNEX-Inventory-lab-assets

**Task 01: Inventory Lab Assets — Security Analyst Internship (Curriculum V2)**  
**Intern / Author:** Akshat Jain (`AkshatJain0318`)  
**Project:** Authorized Practice Lab Audit (Simulated)  
**Organization:** Swynex Technologies  

> **Notice:** This project is a simulated authorized practice lab audit using **synthetic data only**. It does not represent a real client engagement and contains no passwords, API keys, personal identifiable information (PII), or production system data.

## 1. Objective & Scope

Inventory lab assets for the simulated authorized practice lab audit by compiling a reproducible **Lab Asset Register** from the supplied dataset (`input/practice-data.csv`). The workflow records **only the supplied fictional assets and their owners**, documents all assumptions, decisions, and limitations, and validates the output with automated test evidence.

## 2. Project Structure (Original-to-Output Workflow)

```text
SWYNEX-Inventory-lab-assets/
├── README.md                              # Documentation: author, tools, steps, decisions, assumptions & limitations
├── input/
│   ├── practice-data.csv                  # Original unmodified supplied input (24 synthetic records, 6 fields)
│   ├── data-dictionary.csv                # Original unmodified dataset guide (field definitions & units)
│   ├── validation-template.csv            # Original unmodified validation template
│   └── synthetic-asset-owners.csv         # Clearly labeled synthetic owner mapping for LAB-01, LAB-02, LAB-03
├── scripts/
│   ├── build_asset_register.py            # Validation + Asset Register generator (Python 3 stdlib only)
│   └── run_validation_tests.py            # Automated validation runner (T01-T04)
├── tests/
│   ├── test-empty-input.csv               # Synthetic test input: empty dataset (0 rows)
│   ├── test-missing-field.csv             # Synthetic test input: blank required field (no silent fill)
│   └── test-constraint-violation.csv      # Synthetic test input: unsupplied asset (PROD-01) & invalid severity
├── output/
│   ├── asset-register.csv                 # Final deliverable: Lab Asset Register (3 supplied fictional assets)
│   └── validation-results.csv             # Completed validation cases (T01-T04) with expected, observed & evidence
└── evidence/
    └── validation-test-log.txt            # Raw captured CLI execution log proving all validation runs
```

## 3. Tools & Environment Setup

* **Runtime:** Python 3.8+ (standard library only: `csv`, `argparse`, `collections`, `pathlib`, `subprocess`). Zero external dependencies or network access required.
* **Environment:** Local sandbox environment; no real accounts or production systems accessed.

### Reproduce From Scratch

Run these two commands from the `SWYNEX-Inventory-lab-assets` root folder:

```bash
# Step 1: Build the Asset Register from original input + synthetic owner mapping
python3 scripts/build_asset_register.py

# Step 2: Run all automated validation cases (T01-T04) and regenerate evidence logs
python3 scripts/run_validation_tests.py
```

## 4. Input Schema & Dataset Guide

All six supplied fields from `input/practice-data.csv` are preserved verbatim without renaming or silently altering values:

| Field | Example | Type / Unit | Documented Constraint |
| :--- | :--- | :--- | :--- |
| `event_id` | `EVENT-0001` | Text (preserved as string) | Required, non-empty, unique |
| `asset` | `LAB-02` | Text (fictional asset ID) | Required; strictly limited to supplied assets: `LAB-01`, `LAB-02`, `LAB-03` |
| `service` | `Installation` | Text (fictional service) | Required, non-empty (`Consultation`, `Installation`, `Repair`) |
| `severity` | `low` | Text (fictional severity) | Required; allowed values: `low`, `medium`, `high` |
| `event_type` | `access_denied` | Text (fictional event type) | Required, non-empty (`access_denied`, `configuration_change`, `login`) |
| `decision` | `allow` | Text (fictional decision) | Required; allowed values: `allow`, `deny`, `review` |

## 5. Key Decisions, Assumptions & Change Log

1. **Supplied Fictional Assets Only:** Only the 3 fictional assets present in `input/practice-data.csv` (`LAB-01`, `LAB-02`, `LAB-03`) are permitted in `output/asset-register.csv`. Any unsupplied asset (e.g., `PROD-01`) fails validation and halts output generation.
2. **Clearly Labeled Synthetic Owners:** `practice-data.csv` provides event logs for `LAB-01`, `LAB-02`, and `LAB-03` without an `owner` column. Following the Task Brief (*"If additional inputs are required, create clearly labeled synthetic examples and document them"*), a separate synthetic mapping (`input/synthetic-asset-owners.csv`) assigns fictional role-based IDs (`SYNTH-OWN-01`, `SYNTH-OWN-02`, `SYNTH-OWN-03`) with zero real PII and explicitly tags them as `synthetic`.
3. **Fail-Closed Validation (No Silent Imputation):** Original files in `input/` remain untouched. Missing or blank fields raise an explicit error rather than being silently filled with defaults.
4. **String Preservation for Identifiers:** `event_id` values (`EVENT-0001` to `EVENT-0024`) are preserved strictly as text.

## 6. Asset Register Result (`output/asset-register.csv`)

| Asset | Owner ID (Synthetic) | Owner Role (Synthetic) | Total Events | Services Observed | High / Med / Low Severity | Allow / Deny / Review |
| :--- | :--- | :--- | :---: | :--- | :---: | :---: |
| `LAB-01` | `SYNTH-OWN-01` | Synthetic Lab Consultation Lead | 8 | Consultation; Installation | 3 / 3 / 2 | 1 / 2 / 5 |
| `LAB-02` | `SYNTH-OWN-02` | Synthetic Lab Operations Lead | 10 | Consultation; Installation; Repair | 4 / 0 / 6 | 5 / 1 / 4 |
| `LAB-03` | `SYNTH-OWN-03` | Synthetic Lab Maintenance Lead | 6 | Installation; Repair | 3 / 1 / 2 | 1 / 2 / 3 |

*Total events verified: **24 / 24** (`EVENT-0001` through `EVENT-0024`).*

## 7. Validation Evidence (`output/validation-results.csv`)

All four validation cases were executed live via `scripts/run_validation_tests.py`, with full CLI output saved in `evidence/validation-test-log.txt`:

| Test ID | Test Case | Result | Observed Evidence |
| :--- | :--- | :---: | :--- |
| `T01` | Normal input (`input/practice-data.csv`, 24 records) | **PASS** | Exit code `0`; 3 supplied assets (`LAB-01`, `LAB-02`, `LAB-03`), 24/24 events verified (`evidence/validation-test-log.txt`, Section T01) |
| `T02` | Missing or empty input (`tests/test-empty-input.csv`, 0 rows) | **PASS** | Exit code `1`; rejected with `"Input CSV contains 0 data records"`, no output file written (`evidence/validation-test-log.txt`, Section T02) |
| `T03` | Constraint violation (`tests/test-constraint-violation.csv`: `PROD-01`, `critical`) | **PASS** | Exit code `1`; rejected unsupplied asset `PROD-01` and invalid severity `critical` (`evidence/validation-test-log.txt`, Section T03) |
| `T04` | Missing field without silent fill (`tests/test-missing-field.csv`: blank `severity`) | **PASS** | Exit code `1`; flagged missing required field `'severity'` without replacing it (`evidence/validation-test-log.txt`, Section T04) |

## 8. Limitations

* **Synthetic Practice Scope:** All inputs and owner records are fictional and cannot be used for real-world security decisions.
* **Static Asset Allowlist:** `SUPPLIED_FICTIONAL_ASSETS` is intentionally locked to `LAB-01`, `LAB-02`, and `LAB-03` to enforce Task 01 scope. Adding new assets in future audits requires formal change control.
* **No Temporal or Network Metadata:** `practice-data.csv` omits timestamps, IP addresses, and host specs, placing time-series correlation out of scope.

## 9. Submission Hygiene Confirmation

* Zero passwords, API keys, tokens, real student/customer records, or confidential files.
* All sample and supplementary inputs are explicitly labeled `synthetic`.
* Original inputs (`input/`), working scripts (`scripts/`), final outputs (`output/`), and validation logs (`evidence/`) are cleanly separated.
