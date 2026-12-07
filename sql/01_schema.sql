PRAGMA foreign_keys = ON;

DROP VIEW IF EXISTS vw_order_details;
DROP VIEW IF EXISTS vw_customer_metrics;
DROP VIEW IF EXISTS vw_restaurant_metrics;

DROP TABLE IF EXISTS fact_orders;
DROP TABLE IF EXISTS dim_date;
DROP TABLE IF EXISTS dim_restaurants;
DROP TABLE IF EXISTS dim_customers;

CREATE TABLE dim_customers (
    customer_id TEXT PRIMARY KEY,
    customer_name TEXT,
    city TEXT,
    acquisition_channel TEXT,
    signup_time TEXT,
    signup_data_quality_flag TEXT,
    first_order_before_signup_flag INTEGER,
    first_order_timestamp TEXT,
    first_order_date TEXT,
    cohort_month TEXT,
    last_order_timestamp TEXT,
    first_delivered_order_timestamp TEXT,
    second_delivered_order_timestamp TEXT,
    last_delivered_order_timestamp TEXT,
    days_since_last_delivered_order INTEGER,
    total_orders INTEGER,
    delivered_orders INTEGER,
    cancelled_orders INTEGER,
    refunded_orders INTEGER,
    coupon_orders INTEGER,
    gross_order_value REAL,
    total_discount REAL,
    total_delivery_fee REAL,
    customer_recognized_revenue REAL,
    customer_recognized_bill REAL,
    customer_aov REAL,
    customer_type TEXT,
    repeat_customer_flag INTEGER,
    activity_status TEXT,
    churn_flag INTEGER,
    customer_value_segment TEXT,
    high_value_customer_flag INTEGER,
    high_value_churned_flag INTEGER,
    revenue_at_risk REAL,
    first_delivered_order_coupon_flag INTEGER,
    coupon_acquired_customer TEXT,
    second_order_within_90_days_flag INTEGER
);

CREATE TABLE dim_restaurants (
    restaurant_id TEXT PRIMARY KEY,
    restaurant_name TEXT,
    cuisine TEXT,
    city TEXT,
    rating REAL,
    rating_band TEXT
);

CREATE TABLE dim_date (
    date TEXT PRIMARY KEY,
    year INTEGER,
    quarter TEXT,
    month_number INTEGER,
    month_name TEXT,
    year_month TEXT,
    year_month_sort INTEGER,
    week_number INTEGER,
    day_of_month INTEGER,
    day_name TEXT,
    day_number INTEGER,
    weekend_flag INTEGER,
    day_type TEXT
);

CREATE TABLE fact_orders (
    order_id TEXT PRIMARY KEY,
    customer_id TEXT NOT NULL,
    source_customer_id TEXT,
    restaurant_id TEXT NOT NULL,
    order_timestamp TEXT NOT NULL,
    order_date TEXT NOT NULL,
    order_year INTEGER,
    order_quarter TEXT,
    order_month_number INTEGER,
    order_month_name TEXT,
    order_year_month TEXT,
    order_year_month_sort INTEGER,
    order_day_name TEXT,
    order_day_number INTEGER,
    order_hour INTEGER,
    day_type TEXT,
    weekend_flag INTEGER,
    meal_period TEXT,
    order_amount REAL,
    discount_amount REAL,
    delivery_fee REAL,
    gross_order_value REAL,
    net_order_value REAL,
    customer_bill_value REAL,
    recognized_revenue REAL,
    recognized_customer_bill REAL,
    revenue_lost_to_cancellation REAL,
    coupon_used TEXT,
    coupon_used_flag INTEGER,
    payment_mode TEXT,
    order_status TEXT,
    delivered_flag INTEGER,
    cancelled_flag INTEGER,
    refunded_flag INTEGER,
    order_before_signup_flag INTEGER,
    FOREIGN KEY (customer_id) REFERENCES dim_customers(customer_id),
    FOREIGN KEY (restaurant_id) REFERENCES dim_restaurants(restaurant_id),
    FOREIGN KEY (order_date) REFERENCES dim_date(date)
);

CREATE INDEX idx_orders_customer ON fact_orders(customer_id);
CREATE INDEX idx_orders_restaurant ON fact_orders(restaurant_id);
CREATE INDEX idx_orders_date ON fact_orders(order_date);
CREATE INDEX idx_orders_status ON fact_orders(order_status);
CREATE INDEX idx_orders_year_month ON fact_orders(order_year_month_sort);
