# Business Insights and Recommendations

## Executive Summary

The analysis covers **50,000 orders**, **4,999 source customers** and **200 restaurants** from January 2024 through April 2026.

The business generated **₹2.58 Cr** in recognized revenue from **29,837 delivered orders**, but the results reveal three major concerns:

1. Full-year revenue growth is effectively flat.
2. More than 40% of orders are cancelled or refunded.
3. The 90-day churn rate is above 53%, placing nearly half of historical revenue at risk.

## 1. Revenue Performance

| Metric | Result |
|---|---:|
| Recognized revenue | ₹2.58 Cr |
| Delivered orders | 29,837 |
| Average order value | ₹863.73 |
| 2025 vs 2024 revenue change | -0.29% |
| 2025 vs 2024 delivered-order change | -0.71% |
| 2025 vs 2024 AOV change | +0.43% |

Revenue remained stable rather than growing. A small increase in AOV was offset by lower delivered-order volume.

**Action:** Focus on successful order volume and repeat frequency instead of relying on basket-size growth alone.

## 2. City Performance

Noida generated the highest revenue at **₹34.59 L**, representing **13.42%** of known-city revenue. Chennai was the lowest known city at **₹30.84 L**.

The strongest and weakest cities differ by only about **12.16%**, indicating a geographically balanced business rather than dependence on one city.

**Action:** Use city-specific retention and operations strategies rather than shifting investment entirely toward one market.

## 3. Payment Behaviour

UPI generated **₹1.29 Cr**, or **50.01%** of recognized revenue. Wallet, Card and Cash each contributed approximately 16–17%.

**Action:** Keep UPI flows highly reliable, monitor UPI failure rates and test UPI-specific loyalty incentives without reducing other payment options.

## 4. Customer Value and Acquisition

The top 20 customers contributed only **1.04%** of total revenue, so the business is not overly dependent on a small group.

| Acquisition Channel | Customers | Repeat Rate | Avg. Revenue per Customer |
|---|---:|---:|---:|
| Whatsapp Campaign | 991 | 99.09% | ₹5,240.87 |
| Google Ads | 991 | 98.49% | ₹5,213.73 |
| Organic | 988 | 98.18% | ₹5,174.37 |
| Referral | 1,001 | 98.40% | ₹5,120.88 |
| Instagram Ads | 1,028 | 97.37% | ₹5,026.77 |

WhatsApp Campaign produced the highest average customer value, but the difference between the best and lowest channel was only **4.26%**.

**Action:** Add customer acquisition cost, campaign spend and payback period before reallocating budget.

## 5. Restaurant Performance

The leading restaurant was **KFC (R0159)**, generating **₹1.59 L** with a **16.54%** cancellation rate.

The lowest-revenue restaurant generated **₹96,453.89** and had a **22.73%** cancellation rate.

Restaurant rating and revenue had a correlation of only **0.02**, which is effectively no linear association.

**Action:** Build a restaurant scorecard combining revenue, delivered orders, cancellation rate, refund rate and AOV.

## 6. Cuisine Demand

| Cuisine | Delivered Orders | Revenue | Restaurants |
|---|---:|---:|---:|
| North Indian | 5,869 | ₹50.19 L | 40 |
| Pizza | 5,706 | ₹49.32 L | 37 |
| Fast Food | 5,378 | ₹46.58 L | 37 |
| Cafe | 4,536 | ₹39.36 L | 30 |
| Healthy | 4,489 | ₹38.95 L | 30 |
| Biryani | 3,859 | ₹33.31 L | 26 |

North Indian leads total revenue and orders, while Pizza has the highest delivered orders per restaurant.

**Action:** Preserve adequate North Indian and Pizza supply during peak periods and investigate whether Biryani demand is constrained by restaurant availability or customer preference.

## 7. Coupon Effectiveness

| Segment | Delivered Orders | Revenue | AOV |
|---|---:|---:|---:|
| Coupon | 12,030 | ₹97.94 L | ₹814.13 |
| Non-Coupon | 17,807 | ₹1.60 Cr | ₹897.24 |

Coupon AOV was **9.26% lower**, while 90-day retention was only **2.12 percentage points higher**.

**Action:** Replace broad coupons with targeted reactivation, minimum-basket and capped-discount offers. Run controlled experiments before claiming causal retention improvement.

## 8. Cancellations and Refunds

| Metric | Result |
|---|---:|
| Cancelled orders | 10,095 |
| Refunded orders | 10,068 |
| Cancellation rate | 20.19% |
| Refund rate | 20.14% |
| Potential revenue lost to cancellation | ₹86.92 L |

The combined cancelled/refunded share is **40.33%**, which is the most urgent operational issue.

The highest restaurant cancellation rate was **27.35%**. The highest monthly cancellation rate was **21.72%** in **2024-04**, and the highest refund rate was **22.31%** in **2026-04**.

**Action:** Introduce restaurant operational SLAs, cancellation reason codes and root-cause monitoring by restaurant, cuisine, hour and payment mode.

## 9. Customer Churn

| Metric | Result |
|---|---:|
| Ordering customers | 4,999 |
| Churned customers | 2,672 |
| Churn rate | 53.45% |
| Revenue at risk | ₹1.24 Cr |
| Revenue-at-risk share | 48.12% |
| High-value churned customers | 362 |

Noida has the highest churn rate at **55.11%**. Pune has the highest revenue at risk.

**Action:** Prioritize the 362 high-value churned customers, segmenting them by inactivity duration, city, acquisition channel and past order value.

## Recommended 30-Day Action Plan

### Week 1
- Validate churn and revenue definitions with business stakeholders.
- Add cancellation and refund reason codes.
- Produce restaurant risk lists for operations teams.

### Week 2
- Launch a pilot recovery campaign for high-value customers inactive for 90–120 days.
- Test capped discounts and minimum-order-value coupons.

### Week 3
- Review the top 20 cancellation-risk restaurants.
- Create restaurant-specific improvement targets.

### Week 4
- Compare reactivation, order success and contribution margin against a control group.
- Update the dashboard with campaign cost and profitability metrics.
