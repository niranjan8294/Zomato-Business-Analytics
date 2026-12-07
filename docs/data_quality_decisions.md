# Data Quality Decisions

## Decision 1: Preserve raw data

The original Excel workbook remains unchanged. Cleaned tables will be produced
as new CSV files.

## Decision 2: Missing customer foreign key

Ten orders reference a customer not present in the customer table.

Action:

- Create one surrogate customer record: `UNKNOWN_CUSTOMER`
- Map unmatched customer IDs to this record in the analytical model
- Retain the original customer ID in an audit column
- Do not delete the ten valid order transactions

## Decision 3: Orders before signup

20,440 orders occur before the recorded customer signup time.

Action:

- Preserve `Signup_Time`
- Create `Signup_Date_Quality_Flag`
- Calculate `First_Order_Date`
- Use `First_Order_Date` for customer cohorts, tenure and churn logic
- Do not automatically overwrite the original signup timestamp

## Decision 4: Monetary fields

No negative order amounts, excessive discounts or invalid delivery fees were
identified in the initial audit. Monetary columns will still be validated in
the cleaning script.

## Decision 5: Restaurant ratings

All ratings are inside the valid 0–5 range. Ratings will be retained and grouped
into documented rating bands for analysis.

## Decision 6: Reproducibility

Every cleaning operation must be implemented in code. Manual Excel corrections
are not allowed.
