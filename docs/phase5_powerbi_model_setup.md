# Phase 5 — Power BI Data Model and Core Measures

## 1. Open Power BI Desktop

Create a new blank report.

Save it immediately as:

```text
powerbi/Zomato_Analytics.pbix
```

inside your project folder.

## 2. Load the four processed CSV files

Select:

```text
Home → Get data → Text/CSV
```

Load these files one by one:

```text
data/processed/orders_clean.csv
data/processed/customers_clean.csv
data/processed/restaurants_clean.csv
data/processed/date_dimension.csv
```

Rename the tables in Power BI:

```text
orders_clean       → Orders
customers_clean    → Customers
restaurants_clean  → Restaurants
date_dimension     → Date
```

Select `Transform Data` before loading.

## 3. Correct data types in Power Query

### Orders

Set these fields as Date/Time:

```text
order_timestamp
```

Set this field as Date:

```text
order_date
```

Set these fields as Decimal Number:

```text
order_amount
discount_amount
delivery_fee
gross_order_value
net_order_value
customer_bill_value
recognized_revenue
recognized_customer_bill
revenue_lost_to_cancellation
```

Set ID, category and status fields as Text.

Set all flags and date-part numbers as Whole Number.

### Customers

Set these fields as Date/Time:

```text
signup_time
first_order_timestamp
last_order_timestamp
first_delivered_order_timestamp
last_delivered_order_timestamp
second_delivered_order_timestamp
```

Set this field as Date:

```text
first_order_date
```

Set customer revenue, discount, fee and AOV fields as Decimal Number.

Set counts, days and flags as Whole Number.

### Restaurants

Set `rating` as Decimal Number.

Set IDs and descriptive fields as Text.

### Date

Set `date` as Date.

Set year, month number, sort fields and day numbers as Whole Number.

Select:

```text
Home → Close & Apply
```

## 4. Build the star schema

Open Model view.

Create these relationships:

```text
Customers[customer_id]  1 ─── *  Orders[customer_id]

Restaurants[restaurant_id]  1 ─── *  Orders[restaurant_id]

Date[date]  1 ─── *  Orders[order_date]
```

For every relationship:

```text
Cardinality: One to many
Cross-filter direction: Single
Relationship: Active
```

The dimension tables should filter the Orders table.

Do not create relationships directly between Customers and Restaurants.

## 5. Mark the Date table

Select the `Date` table.

Then:

```text
Table tools → Mark as date table → date
```

## 6. Set sorting columns

Select `Date[month_name]`:

```text
Column tools → Sort by column → month_number
```

Select `Date[year_month]`:

```text
Column tools → Sort by column → year_month_sort
```

Select `Orders[order_month_name]`:

```text
Column tools → Sort by column → order_month_number
```

Select `Orders[order_year_month]`:

```text
Column tools → Sort by column → order_year_month_sort
```

## 7. Hide technical columns

In Model view, hide these from report view when they are not needed directly:

```text
Orders[source_customer_id]
Orders[delivered_flag]
Orders[cancelled_flag]
Orders[refunded_flag]
Orders[coupon_used_flag]
Orders[weekend_flag]
Orders[order_before_signup_flag]

Customers[repeat_customer_flag]
Customers[churn_flag]
Customers[high_value_customer_flag]
Customers[high_value_churned_flag]
Customers[first_delivered_order_coupon_flag]
Customers[second_order_within_90_days_flag]
Customers[order_before_signup_flag]

Date[year_month_sort]
Date[day_of_week_number]
Date[weekend_flag]
```

Keep the fields available in the model; only hide them from report view.

## 8. Create a measure table

Select:

```text
Home → Enter data
```

Create one column named:

```text
Measure
```

Enter one row:

```text
Zomato KPIs
```

Name the table:

```text
Measure Table
```

Hide the `Measure` column.

All project measures should be stored in this table.

## 9. Add the DAX measures

Open:

```text
dax/01_core_measures.dax
```

Create each measure in Power BI using:

```text
Modeling → New measure
```

Select `Measure Table` before creating each measure.

## 10. Format measures

Format currency measures as:

```text
Currency
English (India)
₹
2 decimal places for validation
```

Later, cards may use display units such as Millions.

Format rates and growth measures as:

```text
Percentage
1 or 2 decimal places
```

Format counts as:

```text
Whole number
Thousands separator: On
```

## 11. Apply the Zomato theme

In Power BI select:

```text
View → Themes → Browse for themes
```

Choose:

```text
powerbi/zomato_theme.json
```

## 12. Validate core results

Create a temporary validation page containing cards for:

```text
Total Orders
Delivered Orders
Cancelled Orders
Refunded Orders
Recognized Revenue
Average Order Value
Coupon Orders
Cancellation Rate
Refund Rate
Repeat Customers
Churned Customers
Revenue at Risk
```

Compare them with:

```text
outputs/cleaning/baseline_kpis.csv
outputs/sql/analysis_results/
```

Do not continue to dashboard design until the totals match.

## 13. Save the report

Save as:

```text
powerbi/Zomato_Analytics.pbix
```

At the end of Phase 5, the report must contain:

- Four loaded tables
- Three active one-to-many relationships
- A marked Date table
- Correct month sorting
- A separate measure table
- All core DAX measures
- The Zomato custom theme
- A temporary KPI validation page
