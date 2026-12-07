# Phase 4 — SQL Database and Business Analysis

## What this phase creates

- A SQLite analytical database
- Four relational tables
- Three analytical views
- Indexes for faster filtering and joins
- A complete SQL analysis file
- CSV exports of the main business results

## Files included

```text
scripts/
├── 04_build_sqlite_database.py
└── 04_run_sql_analysis.py

sql/
├── 01_schema.sql
├── 02_views.sql
└── 03_business_analysis.sql
```

## Run commands

From the project root:

```powershell
python scripts/04_build_sqlite_database.py
```

Then:

```powershell
python scripts/04_run_sql_analysis.py
```

## Generated outputs

```text
database/
└── zomato_analytics.db

outputs/sql/
├── database_validation.csv
└── analysis_results/
    ├── 01_total_revenue.csv
    ├── 02_monthly_revenue_trend.csv
    ├── ...
    └── 18_monthly_operations.csv
```

## Optional database viewer

Install the VS Code extension:

`SQLite Viewer`

Then open:

```text
database/zomato_analytics.db
```

## Important

Do not manually edit the database. Re-run the build script whenever the
processed CSV files change.
