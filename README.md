# Zomato Business Intelligence & Customer Churn Analytics

An end-to-end data analytics portfolio project that transforms **50,000 food-delivery orders** into management-ready insights using **Python, SQL, Power BI and DAX**.

The project investigates inconsistent revenue growth, customer retention, restaurant performance, coupon effectiveness, cancellations, refunds and customer churn.



## Dashboard Preview

### Executive Overview
![Executive Overview](images/executive_overview.png)

### Customer Analysis
![Customer Analysis](images/customer_analysis.png)

### Restaurant Performance
![Restaurant Performance](images/restaurant_performance.png)

### Restaurant Quality & Risk
![Restaurant Quality and Risk](images/restaurant_quality_risk.png)

### Operations Analysis
![Operations Analysis](images/operations_analysis.png)

### Coupon Analysis
![Coupon Analysis](images/coupon_analysis.png)

### Customer Churn Analysis
![Customer Churn Analysis](images/customer_churn_analysis.png)

### Power BI Data Model
![Power BI Data Model](images/data_model.png)

## Business Problem

The business is acquiring customers, but performance is not improving at the expected rate. Management needs to understand:

- Why revenue growth is nearly flat
- Which customers, cities and channels create the most value
- Which restaurants and cuisines perform best
- Whether coupons improve spending or retention
- Where cancellations and refunds are concentrated
- Which churned customers should be prioritized for recovery

## Dataset

| Table | Records | Purpose |
|---|---:|---|
| Customers | 4,999 source customers | Customer profile, city, signup and acquisition |
| Restaurants | 200 | Restaurant, cuisine, city and rating |
| Orders | 50,000 | Order value, discount, payment, status and timestamp |
| Date Dimension | 851 dates | Time intelligence and chronological reporting |

The order history covers **1 January 2024 to 30 April 2026**.

## Tools and Technologies

- **Python:** Pandas, NumPy, OpenPyXL
- **SQL:** SQLite, joins, CTEs, window functions and analytical views
- **Power BI:** Power Query, star schema, DAX and interactive dashboards
- **Git/GitHub:** Version control, documentation and portfolio publishing

## Project Workflow

```text
Raw Excel Data
      ↓
Python Audit and Cleaning
      ↓
Feature Engineering
      ↓
Clean CSV Tables
      ↓
SQLite Star Schema and SQL Analysis
      ↓
Power BI Data Model and DAX
      ↓
Interactive Dashboard and Business Recommendations
```

## Data Quality Decisions

- Preserved all **50,000** valid orders.
- Mapped **10 unmatched order records** to `UNKNOWN_CUSTOMER` instead of deleting them.
- Flagged **20,440 orders** that occurred before the recorded signup timestamp.
- Preserved the original signup timestamp but used **First Order Date** for cohort and customer-tenure analysis.
- Confirmed no duplicate order IDs, negative order values, excessive discounts or invalid restaurant ratings.

## Data Model

```text
                 Date
                   |
                   |
Customers 1 ─── * Orders * ─── 1 Restaurants
```

All relationships use single-direction filtering from dimensions to the Orders fact table.

## Dashboard Pages

1. **Executive Overview** — revenue, delivered orders, AOV, cities, payment modes and order status
2. **Customer Analysis** — customer value, repeat behaviour, acquisition channels and top customers
3. **Restaurant Performance** — top/bottom restaurants and cuisine demand
4. **Restaurant Quality & Risk** — ratings, revenue and cancellation risk
5. **Operations Analysis** — cancellations, refunds, revenue loss and payment modes
6. **Coupon Analysis** — coupon adoption, AOV comparison and city usage
7. **Customer Churn Analysis** — churn, revenue at risk and recovery targets

## Headline KPIs

| KPI | Result |
|---|---:|
| Recognized Revenue | ₹2.58 Cr |
| Delivered Orders | 29,837 |
| Average Order Value | ₹863.73 |
| Cancellation Rate | 20.19% |
| Refund Rate | 20.14% |
| Churned Customers | 2,672 |
| Churn Rate | 53.45% |
| Revenue at Risk | ₹1.24 Cr |
| High-Value Churned Customers | 362 |

## Key Insights

### Revenue

- Recognized revenue reached **₹2.58 Cr** from **29,837 delivered orders**.
- Full-year 2025 revenue was **-0.29% lower** than 2024, while delivered orders were **-0.71% lower**.
- AOV increased by **0.43%**, showing that higher order value was not sufficient to create meaningful revenue growth.
- The strongest month was **2025-12** at **₹10.00 L**; the weakest was **2025-02** at **₹8.05 L**.

### Customers and Acquisition

- The top 20 customers contributed only **1.04%** of revenue, indicating low revenue concentration.
- **Whatsapp Campaign** generated the highest average customer value at **₹5,240.87**.
- The difference between the highest and lowest acquisition-channel customer value was only about **4.26%**, so channel decisions should also consider acquisition cost.

### Restaurants and Cuisines

- The highest-revenue restaurant was **KFC (R0159)** at **₹1.59 L**.
- **North Indian** generated the highest total cuisine revenue, while **Pizza** recorded the highest delivered orders per restaurant.
- Restaurant rating had almost no linear relationship with revenue (**correlation = 0.02**), suggesting that order volume, availability and operations matter more than rating alone.

### Coupons

- Coupon orders had an AOV of **₹814.13**, compared with **₹897.24** for non-coupon orders.
- Coupon AOV was **9.26% lower**.
- Coupon-acquired customers had a **48.43%** 90-day retention rate versus **46.31%** without coupons—a modest **2.12-percentage-point** advantage.
- Coupons show a small retention benefit but materially reduce order value; profitability cannot be concluded without margin and acquisition-cost data.

### Operations

- **10,095 orders were cancelled** and **10,068 were refunded**.
- Cancellation and refund rates together account for **40.33%** of all orders.
- Potential revenue lost to cancellations was **₹86.92 L**.
- The highest restaurant cancellation rate was **27.35%** at **Haldiram's (R0194)**.

### Churn

- **2,672 customers** were classified as churned using a 90-day inactivity rule.
- Historical revenue from churned customers equals **₹1.24 Cr**, or **48.12%** of recognized revenue.
- **362 high-value churned customers** form the priority recovery segment.
- Noida had the highest churn rate at **55.11%**, while Pune had the highest revenue at risk at **₹17.33 L**.

## Recommendations

1. **Prioritize churn recovery:** Create a targeted recovery campaign for the 362 high-value churned customers, beginning with customers inactive for 90–120 days.
2. **Reduce operational failures:** Investigate restaurant-level cancellation causes, especially partners above a 24% cancellation rate.
3. **Use coupons selectively:** Target coupons toward customers with high churn risk instead of applying broad discounts.
4. **Protect order value:** Test minimum basket values, capped discounts and personalized offers because coupon AOV is 9.26% lower.
5. **Improve channel measurement:** Add acquisition cost and campaign spend before scaling WhatsApp or Google Ads.
6. **Use ratings with operational metrics:** Evaluate restaurants using revenue, order volume, cancellation rate and refund rate—not rating alone.
7. **Focus city interventions:** Develop city-specific retention plans, beginning with Noida for churn rate and Pune for revenue at risk.

## Repository Structure

```text
zomato-business-intelligence/
├── config/
├── data/
│   ├── raw/
│   └── processed/
├── database/
├── dax/
├── docs/
├── images/
├── notebooks/
├── outputs/
├── powerbi/
├── scripts/
├── sql/
├── README.md
├── requirements.txt
└── .gitignore
```

## How to Run

```bash
# macOS / Linux
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# Windows (PowerShell)
# python -m venv .venv
# .\.venv\Scripts\Activate.ps1
# pip install -r requirements.txt

python scripts/01_data_audit.py
python scripts/03_clean_and_engineer.py
python scripts/03_validate_processed_data.py
python scripts/04_build_sqlite_database.py
python scripts/04_run_sql_analysis.py
```

Open `powerbi/Zomato_Analytics_Dashboard.pbix` after generating the processed CSV files.

## Validation

The project validates key results across **Python, SQL and Power BI**, including:

- Row counts
- Delivered, cancelled and refunded orders
- Recognized revenue and AOV
- Coupon usage
- Repeat customers
- Churned customers
- Revenue at risk

## Limitations

- Churn uses a documented 90-day inactivity rule rather than a confirmed business definition.
- Coupon use is inferred from `discount_amount > 0`; coupon codes are unavailable.
- Revenue at risk is historical customer revenue, not guaranteed future loss.
- Restaurant ratings are static attributes; review volume and rating history are unavailable.
- Profitability analysis is limited because food cost, commission, campaign spend and contribution margin are absent.

## Author

**Niranjan Bhagat**  
GitHub: [@niranjan8294](https://github.com/niranjan8294)  
Email: niranjanbhagat5773@gmail.com
