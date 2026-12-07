-- ============================================================
-- ZOMATO BUSINESS ANALYSIS
-- SQLite-compatible queries
-- ============================================================

-- 1. Total recognized revenue
SELECT ROUND(SUM(recognized_revenue), 2) AS total_recognized_revenue
FROM fact_orders;

-- 2. Monthly revenue trend
SELECT
    order_year_month,
    ROUND(SUM(recognized_revenue), 2) AS recognized_revenue,
    SUM(delivered_flag) AS delivered_orders,
    ROUND(
        CASE WHEN SUM(delivered_flag) = 0 THEN 0
             ELSE SUM(recognized_revenue) * 1.0 / SUM(delivered_flag)
        END,
        2
    ) AS average_order_value
FROM fact_orders
GROUP BY order_year_month, order_year_month_sort
ORDER BY order_year_month_sort;

-- 3. Customer city contributing the highest revenue
SELECT
    c.city,
    ROUND(SUM(o.recognized_revenue), 2) AS recognized_revenue
FROM fact_orders o
JOIN dim_customers c ON o.customer_id = c.customer_id
GROUP BY c.city
ORDER BY recognized_revenue DESC;

-- 4. Payment mode generating the most revenue
SELECT
    payment_mode,
    ROUND(SUM(recognized_revenue), 2) AS recognized_revenue,
    SUM(delivered_flag) AS delivered_orders
FROM fact_orders
GROUP BY payment_mode
ORDER BY recognized_revenue DESC;

-- 5. Average Order Value
SELECT
    ROUND(
        SUM(recognized_revenue) * 1.0 / NULLIF(SUM(delivered_flag), 0),
        2
    ) AS average_order_value
FROM fact_orders;

-- 6. Top 20 customers by revenue
SELECT
    customer_id,
    customer_name,
    city,
    acquisition_channel,
    delivered_orders,
    ROUND(customer_recognized_revenue, 2) AS customer_revenue
FROM dim_customers
ORDER BY customer_recognized_revenue DESC
LIMIT 20;

-- 7. Percentage of revenue from top 20 customers
WITH ranked AS (
    SELECT
        customer_id,
        customer_recognized_revenue,
        ROW_NUMBER() OVER (
            ORDER BY customer_recognized_revenue DESC
        ) AS revenue_rank
    FROM dim_customers
),
totals AS (
    SELECT SUM(customer_recognized_revenue) AS total_revenue
    FROM dim_customers
)
SELECT
    ROUND(SUM(r.customer_recognized_revenue), 2) AS top_20_revenue,
    ROUND(t.total_revenue, 2) AS total_revenue,
    ROUND(
        SUM(r.customer_recognized_revenue) * 100.0
        / NULLIF(t.total_revenue, 0),
        2
    ) AS top_20_revenue_contribution_pct
FROM ranked r
CROSS JOIN totals t
WHERE r.revenue_rank <= 20;

-- 8. Highest-value acquisition channel
SELECT
    acquisition_channel,
    COUNT(*) AS acquired_customers,
    SUM(repeat_customer_flag) AS repeat_customers,
    ROUND(
        SUM(repeat_customer_flag) * 100.0 / NULLIF(COUNT(*), 0),
        2
    ) AS repeat_customer_rate_pct,
    ROUND(SUM(customer_recognized_revenue), 2) AS total_revenue,
    ROUND(AVG(customer_recognized_revenue), 2) AS avg_revenue_per_customer,
    ROUND(AVG(delivered_orders), 2) AS avg_delivered_orders_per_customer
FROM dim_customers
WHERE customer_id <> 'UNKNOWN_CUSTOMER'
GROUP BY acquisition_channel
ORDER BY avg_revenue_per_customer DESC;

-- 9. Number of repeat customers
SELECT
    SUM(repeat_customer_flag) AS repeat_customers,
    ROUND(
        SUM(repeat_customer_flag) * 100.0
        / NULLIF(SUM(CASE WHEN delivered_orders > 0 THEN 1 ELSE 0 END), 0),
        2
    ) AS repeat_customer_rate_pct
FROM dim_customers
WHERE customer_id <> 'UNKNOWN_CUSTOMER';

-- 10. Highest-revenue restaurants
SELECT *
FROM vw_restaurant_metrics
ORDER BY recognized_revenue DESC
LIMIT 20;

-- 11. Restaurants receiving the most delivered orders
SELECT *
FROM vw_restaurant_metrics
ORDER BY delivered_orders DESC, recognized_revenue DESC
LIMIT 20;

-- 12. Most popular cuisines
SELECT
    r.cuisine,
    SUM(o.delivered_flag) AS delivered_orders,
    ROUND(SUM(o.recognized_revenue), 2) AS recognized_revenue,
    COUNT(DISTINCT r.restaurant_id) AS restaurant_count
FROM fact_orders o
JOIN dim_restaurants r ON o.restaurant_id = r.restaurant_id
GROUP BY r.cuisine
ORDER BY delivered_orders DESC;

-- 13. Rating band versus revenue
SELECT
    r.rating_band,
    COUNT(DISTINCT r.restaurant_id) AS restaurants,
    SUM(o.delivered_flag) AS delivered_orders,
    ROUND(SUM(o.recognized_revenue), 2) AS recognized_revenue,
    ROUND(
        SUM(o.recognized_revenue) * 1.0
        / NULLIF(SUM(o.delivered_flag), 0),
        2
    ) AS average_order_value
FROM fact_orders o
JOIN dim_restaurants r ON o.restaurant_id = r.restaurant_id
GROUP BY r.rating_band
ORDER BY MIN(r.rating);

-- 14. Restaurant rating and revenue dataset for scatter analysis
SELECT
    restaurant_id,
    restaurant_name,
    rating,
    total_orders,
    delivered_orders,
    recognized_revenue,
    average_order_value
FROM vw_restaurant_metrics
ORDER BY rating, recognized_revenue DESC;

-- 15. Bottom five restaurants by revenue
SELECT *
FROM vw_restaurant_metrics
ORDER BY recognized_revenue ASC, total_orders ASC
LIMIT 5;

-- 16. Percentage of orders using coupons
SELECT
    SUM(coupon_used_flag) AS coupon_orders,
    COUNT(*) AS total_orders,
    ROUND(
        SUM(coupon_used_flag) * 100.0 / COUNT(*),
        2
    ) AS coupon_usage_rate_pct
FROM fact_orders;

-- 17. Coupon versus non-coupon AOV
SELECT
    coupon_used,
    SUM(delivered_flag) AS delivered_orders,
    ROUND(SUM(recognized_revenue), 2) AS recognized_revenue,
    ROUND(
        SUM(recognized_revenue) * 1.0
        / NULLIF(SUM(delivered_flag), 0),
        2
    ) AS average_order_value
FROM fact_orders
GROUP BY coupon_used;

-- 18. City using the most coupons
SELECT
    c.city,
    SUM(o.coupon_used_flag) AS coupon_orders,
    COUNT(*) AS total_orders,
    ROUND(
        SUM(o.coupon_used_flag) * 100.0 / COUNT(*),
        2
    ) AS coupon_usage_rate_pct
FROM fact_orders o
JOIN dim_customers c ON o.customer_id = c.customer_id
GROUP BY c.city
ORDER BY coupon_orders DESC;

-- 19. Coupon and 90-day retention
SELECT
    coupon_acquired_customer,
    COUNT(*) AS customers,
    SUM(second_order_within_90_days_flag) AS retained_customers,
    ROUND(
        SUM(second_order_within_90_days_flag) * 100.0
        / NULLIF(COUNT(*), 0),
        2
    ) AS retention_rate_pct
FROM dim_customers
WHERE delivered_orders > 0
  AND customer_id <> 'UNKNOWN_CUSTOMER'
GROUP BY coupon_acquired_customer;

-- 20. Cancellation rate
SELECT
    SUM(cancelled_flag) AS cancelled_orders,
    COUNT(*) AS total_orders,
    ROUND(SUM(cancelled_flag) * 100.0 / COUNT(*), 2)
        AS cancellation_rate_pct
FROM fact_orders;

-- 21. Refund rate
SELECT
    SUM(refunded_flag) AS refunded_orders,
    COUNT(*) AS total_orders,
    ROUND(SUM(refunded_flag) * 100.0 / COUNT(*), 2)
        AS refund_rate_pct
FROM fact_orders;

-- 22. Revenue lost due to cancellations
SELECT
    ROUND(SUM(revenue_lost_to_cancellation), 2)
        AS revenue_lost_to_cancellation
FROM fact_orders;

-- 23. Restaurants with highest cancellation rate
SELECT
    restaurant_id,
    restaurant_name,
    city,
    cuisine,
    total_orders,
    cancelled_orders,
    cancellation_rate_pct
FROM vw_restaurant_metrics
WHERE total_orders >= 20
ORDER BY cancellation_rate_pct DESC, cancelled_orders DESC
LIMIT 20;

-- 24. Number of churned customers
SELECT
    SUM(churn_flag) AS churned_customers
FROM dim_customers
WHERE total_orders > 0
  AND customer_id <> 'UNKNOWN_CUSTOMER';

-- 25. Churn rate
SELECT
    SUM(churn_flag) AS churned_customers,
    COUNT(*) AS ordering_customers,
    ROUND(SUM(churn_flag) * 100.0 / COUNT(*), 2)
        AS churn_rate_pct
FROM dim_customers
WHERE total_orders > 0
  AND customer_id <> 'UNKNOWN_CUSTOMER';

-- 26. City with the highest churn rate
SELECT
    city,
    COUNT(*) AS ordering_customers,
    SUM(churn_flag) AS churned_customers,
    ROUND(
        SUM(churn_flag) * 100.0 / COUNT(*),
        2
    ) AS churn_rate_pct
FROM dim_customers
WHERE total_orders > 0
  AND customer_id <> 'UNKNOWN_CUSTOMER'
GROUP BY city
ORDER BY churn_rate_pct DESC, churned_customers DESC;

-- 27. Revenue at risk due to churn
SELECT
    ROUND(SUM(customer_recognized_revenue), 2) AS revenue_at_risk
FROM dim_customers
WHERE churn_flag = 1
  AND customer_id <> 'UNKNOWN_CUSTOMER';

-- 28. High-value churned customers
SELECT
    customer_id,
    customer_name,
    city,
    acquisition_channel,
    delivered_orders,
    days_since_last_delivered_order,
    ROUND(customer_recognized_revenue, 2) AS customer_revenue
FROM dim_customers
WHERE high_value_churned_flag = 1
  AND customer_id <> 'UNKNOWN_CUSTOMER'
ORDER BY customer_recognized_revenue DESC;

-- 29. Operational status by month
SELECT
    order_year_month,
    COUNT(*) AS total_orders,
    SUM(delivered_flag) AS delivered_orders,
    SUM(cancelled_flag) AS cancelled_orders,
    SUM(refunded_flag) AS refunded_orders,
    ROUND(SUM(cancelled_flag) * 100.0 / COUNT(*), 2)
        AS cancellation_rate_pct,
    ROUND(SUM(refunded_flag) * 100.0 / COUNT(*), 2)
        AS refund_rate_pct
FROM fact_orders
GROUP BY order_year_month, order_year_month_sort
ORDER BY order_year_month_sort;

-- 30. Revenue by meal period
SELECT
    meal_period,
    SUM(delivered_flag) AS delivered_orders,
    ROUND(SUM(recognized_revenue), 2) AS recognized_revenue,
    ROUND(
        SUM(recognized_revenue) * 1.0
        / NULLIF(SUM(delivered_flag), 0),
        2
    ) AS average_order_value
FROM fact_orders
GROUP BY meal_period
ORDER BY recognized_revenue DESC;
