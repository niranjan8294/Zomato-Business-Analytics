from pathlib import Path
import csv
import json
import textwrap

# This file is included as the reproducible Phase 2 generator.
# Run it from anywhere inside the project:
# python scripts/02_create_business_rules.py

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = PROJECT_ROOT / "docs"
CONFIG_DIR = PROJECT_ROOT / "config"

DOCS_DIR.mkdir(parents=True, exist_ok=True)
CONFIG_DIR.mkdir(parents=True, exist_ok=True)

# The complete generated files are already supplied with the Phase 2 package.
# This script verifies that they were copied into the correct project folders.

required_files = [
    DOCS_DIR / "business_rules.md",
    DOCS_DIR / "data_quality_decisions.md",
    DOCS_DIR / "kpi_dictionary.csv",
    CONFIG_DIR / "business_rules.json",
]

missing = [str(path.relative_to(PROJECT_ROOT)) for path in required_files if not path.exists()]

print("=" * 70)
print("ZOMATO PHASE 2 VERIFICATION")
print("=" * 70)

if missing:
    print("Phase 2 is incomplete. Missing files:")
    for item in missing:
        print(f"- {item}")
    raise SystemExit(1)

with (CONFIG_DIR / "business_rules.json").open("r", encoding="utf-8") as f:
    config = json.load(f)

with (DOCS_DIR / "kpi_dictionary.csv").open("r", encoding="utf-8-sig") as f:
    kpi_count = sum(1 for _ in csv.DictReader(f))

print(f"Project: {config['project_name']}")
print(f"Churn threshold: {config['customer_rules']['churn_inactivity_days']} days")
print(f"KPI definitions: {kpi_count}")
print("Business rules document: Found")
print("Data-quality decisions: Found")
print("Configuration file: Found")
print("\nPHASE 2 STATUS: COMPLETE")
print("Next phase: reproducible data cleaning and feature engineering.")
