# Phase 3 Fix Notes

The cleaning script failed while creating `activity_status` because the nullable
`days_since_last_delivered_order` column produced `pd.NA` values. NumPy
`select()` accepts only plain Boolean arrays.

The updated script converts the churn conditions to Boolean NumPy arrays and
maps missing inactivity checks to `False`. Customers without delivered orders
are still classified by the separate `No Delivered Order` condition.

The updated package was tested against the supplied workbook. Cleaning and all
22 validation checks completed successfully.
