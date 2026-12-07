# GitHub Publishing Checklist

## Files to Include

- `README.md`
- `requirements.txt`
- `.gitignore`
- Python audit, cleaning and validation scripts
- SQL schema, views and analysis queries
- DAX measures file
- Power BI theme
- Dashboard PDF
- Dashboard screenshots
- Business rules and documentation
- Processed data only when redistribution is permitted

## Files to Exclude

- `.venv/`
- `__pycache__/`
- `.ipynb_checkpoints/`
- Temporary Excel lock files
- SQLite WAL, SHM and journal files
- Personal file paths
- Secrets, API keys and credentials
- Unnecessary backup ZIPs
- Private or restricted datasets
- Raw database files when not needed for demonstration

## Suggested `.gitignore` Additions

```gitignore
.venv/
__pycache__/
*.py[cod]
.ipynb_checkpoints/
*.db-wal
*.db-shm
*.db-journal
~$*.xlsx
.DS_Store
Thumbs.db
```

## Before Publishing

Run:

```powershell
python -m compileall scripts
python scripts/03_validate_processed_data.py
python scripts/04_build_sqlite_database.py
python scripts/04_run_sql_analysis.py
git status
git diff --cached
```

Open every screenshot and PDF, confirm no personal paths or private information are visible, and verify that the README instructions work from a clean clone.

## Recommended Screenshot Names

```text
images/executive_overview.png
images/customer_analysis.png
images/restaurant_performance.png
images/restaurant_quality_risk.png
images/operations_analysis.png
images/coupon_analysis.png
images/customer_churn_analysis.png
images/data_model.png
```
