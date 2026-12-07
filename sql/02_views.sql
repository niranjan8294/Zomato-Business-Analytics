DROP VIEW IF EXISTS vw_order_details;
DROP VIEW IF EXISTS vw_customer_metrics;
DROP VIEW IF EXISTS vw_restaurant_metrics;

CREATE VIEW vw_order_details AS
SELECT
    o.order_id,
    o.order_timestamp,
    o.order_date,
    o.order_year_month,
    o.customer_id,
    c.customer_name,
    c.city AS customer_city,
    c.acquisition_channel,
    c.customer_type,
    c.activity_status,
    c.customer_value_segment,
    o.restaurant_id,
    r.restaurant_name,
    r.city AS restaurant_city,
    r.cuisine,
    r.rating,
    r.rating_band,
    o.order_amount,
    o.discount_amount,
    o.delivery_fee,
    o.net_order_value,
    o.recognized_revenue,
    o.recognized_customer_bill,
    o.revenue_lost_to_cancellation,
    o.coupon_used,
    o.coupon_used_flag,
    o.payment_mode,
    o.order_status,
    o.delivered_flag,
    o.cancelled_flag,
    o.refunded_flag,
    o.meal_period,
    o.day_type
FROM fact_orders o
LEFT JOIN dim_customers c
    ON o.customer_id = c.customer_id
LEFT JOIN dim_restaurants r
    ON o.restaurant_id = r.restaurant_id;

CREATE VIEW vw_customer_metrics AS
SELECT
    customer_id,
    customer_name,
    city,
    acquisition_channel,
    first_order_date,
    last_delivered_order_timestamp,
    total_orders,
    delivered_orders,
    cancelled_orders,
    refunded_orders,
    coupon_orders,
    customer_recognized_revenue,
    customer_aov,
    customer_type,
    repeat_customer_flag,
    activity_status,
    churn_flag,
    customer_value_segment,
    high_value_customer_flag,
    high_value_churned_flag,
    days_since_last_delivered_order
FROM dim_customers;

CREATE VIEW vw_restaurant_metrics AS
SELECT
    r.restaurant_id,
    r.restaurant_name,
    r.city,
    r.cuisine,
    r.rating,
    r.rating_band,
    COUNT(o.order_id) AS total_orders,
    SUM(o.delivered_flag) AS delivered_orders,
    SUM(o.cancelled_flag) AS cancelled_orders,
    SUM(o.refunded_flag) AS refunded_orders,
    ROUND(SUM(o.recognized_revenue), 2) AS recognized_revenue,
    ROUND(
        CASE
            WHEN SUM(o.delivered_flag) = 0 THEN 0
            ELSE SUM(o.recognized_revenue) * 1.0 / SUM(o.delivered_flag)
        END,
        2
    ) AS average_order_value,
    ROUND(
        CASE
            WHEN COUNT(o.order_id) = 0 THEN 0
            ELSE SUM(o.cancelled_flag) * 100.0 / COUNT(o.order_id)
        END,
        2
    ) AS cancellation_rate_pct
FROM dim_restaurants r
LEFT JOIN fact_orders o
    ON r.restaurant_id = o.restaurant_id
GROUP BY
    r.restaurant_id,
    r.restaurant_name,
    r.city,
    r.cuisine,
    r.rating,
    r.rating_band;
