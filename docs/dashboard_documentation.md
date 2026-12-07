# Dashboard Documentation

## Report Pages

### 1. Executive Overview

**Purpose:** Give management a quick view of overall health.

**KPIs**
- Recognized Revenue
- Delivered Orders
- Average Order Value
- Ordering Customers
- Cancellation Rate
- Refund Rate

**Visuals**
- Monthly Revenue Trend
- Revenue by Customer City
- Revenue by Payment Mode
- Order Status Distribution
- Date and City slicers

### 2. Customer Analysis

**Purpose:** Understand customer value, repeat behaviour and acquisition quality.

**KPIs**
- Ordering Customers
- Repeat Customers
- Repeat Rate
- Average Customer Value
- Top 20 Revenue Share

**Visuals**
- Top 20 Customers by Revenue
- Customer Value by Acquisition Channel
- Customer Type Distribution
- Revenue by Customer City

### 3. Restaurant Performance

**Purpose:** Identify leading and underperforming restaurant partners.

**KPIs**
- Recognized Revenue
- Delivered Orders
- AOV
- Cancellation Rate
- Total Restaurants

**Visuals**
- Top 20 Restaurants by Revenue
- Delivered Orders by Cuisine
- Bottom 5 Restaurants by Revenue

### 4. Restaurant Quality & Risk

**Purpose:** Evaluate restaurant quality and operational risk.

**Visuals**
- Restaurant Rating vs Revenue
- Restaurants with Highest Cancellation Rate

### 5. Operations Analysis

**Purpose:** Monitor fulfilment failures and payment-mode performance.

**KPIs**
- Revenue Lost to Cancellation
- Cancellation Rate
- Refund Rate

**Visuals**
- Monthly Cancellation and Refund Trend
- Order Status by Payment Mode

### 6. Coupon Analysis

**Purpose:** Evaluate coupon adoption and customer spending behaviour.

**KPIs**
- Coupon Orders
- Coupon Usage Rate
- Coupon AOV
- Non-Coupon AOV

**Visuals**
- Coupon vs Non-Coupon AOV
- Coupon Usage Rate by Customer City

### 7. Customer Churn Analysis

**Purpose:** Quantify inactivity risk and prioritize customer recovery.

**KPIs**
- Active Customers
- Churned Customers
- Churn Rate
- Revenue at Risk
- High-Value Churn
- Average Days Since Last Order

**Visuals**
- Churn Rate by Customer City
- Churn Rate by Acquisition Channel
- High-Value Churned Customer Table

## Global Interactions

- Date slicer synchronized across visible report pages
- Date range reset to 1 January 2024 through 30 April 2026
- Validation page hidden from report users
- Standard Power BI page tabs retained instead of custom navigation

## Design System

| Use | Value |
|---|---|
| Primary red | `#E23744` |
| Dark text | `#1C1C1C` |
| Secondary text | `#6B7280` |
| Background | `#F7F7F8` |
| Card background | `#FFFFFF` |
| Positive | `#16A34A` |
| Warning | `#F59E0B` |
| Negative | `#DC2626` |
| Font | Segoe UI / Segoe UI Semibold |

## Validation Values

| KPI | Expected |
|---|---:|
| Total Orders | 50,000 |
| Delivered Orders | 29,837 |
| Cancelled Orders | 10,095 |
| Refunded Orders | 10,068 |
| Recognized Revenue | ₹25,771,171.16 |
| Average Order Value | ₹863.73–₹863.74 |
| Coupon Orders | 20,128 |
| Cancellation Rate | 20.19% |
| Refund Rate | 20.14% |
| Repeat Customers | 4,914 |
| Churned Customers | 2,672 |
| Churn Rate | 53.45% |
| Revenue at Risk | ₹12,400,662.62 |
| High-Value Churned Customers | 362 |
