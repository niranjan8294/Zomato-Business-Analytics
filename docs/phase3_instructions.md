# Phase 3 — Data Cleaning and Feature Engineering

## Files included

- `scripts/03_clean_and_engineer.py`
- `scripts/03_validate_processed_data.py`

## Existing files required

```text
data/raw/Zomato_Order_Data.xlsx
config/business_rules.json
```

## Commands

Activate the virtual environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Run the cleaning and feature-engineering script:

```powershell
python scripts/03_clean_and_engineer.py
```

Then run validation:

```powershell
python scripts/03_validate_processed_data.py
```

## Files created

```text
data/processed/customers_clean.csv
data/processed/restaurants_clean.csv
data/processed/orders_clean.csv
data/processed/date_dimension.csv
outputs/cleaning/baseline_kpis.csv
outputs/cleaning/cleaning_summary.csv
outputs/cleaning/cleaning_metadata.json
outputs/cleaning/cleaning_report.txt
outputs/cleaning/processed_data_validation.csv
outputs/cleaning/processed_data_validation.txt
```

## Main engineered fields

### Orders

- Net order value
- Customer bill value
- Recognized revenue
- Revenue lost to cancellation
- Coupon-used flag
- Delivered, cancelled and refunded flags
- Year, quarter, month and day fields
- Meal period
- Weekend flag
- Order-before-signup flag

### Customers

- First and last order timestamps
- First, second and last delivered-order timestamps
- Repeat-customer flag
- 90-day churn status
- Customer value segment
- Revenue at risk
- High-value churned-customer flag
- Coupon-acquired customer flag
- Second delivered order within 90 days

### Restaurants

- Standardized fields
- Validated rating
- Rating band

### Date dimension

- Continuous daily calendar
- Year, quarter and month hierarchy
- Sort columns
- Week and day attributes
