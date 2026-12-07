from __future__ import annotations

import re
import sqlite3
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATABASE_PATH = PROJECT_ROOT / "database" / "zomato_analytics.db"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "sql" / "analysis_results"

QUERIES = {
    "01_total_revenue": """
        SELECT ROUND(SUM(recognized_revenue), 2) AS total_recognized_revenue
        FROM fact_orders;
    """,
    "02_monthly_revenue_trend": """
        SELECT
            order_year_month,
            ROUND(SUM(recognized_revenue), 2) AS recognized_revenue,
            SUM(delivered_flag) AS delivered_orders,
            ROUND(
                SUM(recognized_revenue) * 1.0
                / NULLIF(SUM(delivered_flag), 0),
                2
            ) AS average_order_value
        FROM fact_orders
        GROUP BY order_year_month, order_year_month_sort
        ORDER BY order_year_month_sort;
    """,
    "03_revenue_by_customer_city": """
        SELECT
            c.city,
            ROUND(SUM(o.recognized_revenue), 2) AS recognized_revenue,
            SUM(o.delivered_flag) AS delivered_orders
        FROM fact_orders o
        JOIN dim_customers c ON o.customer_id = c.customer_id
        GROUP BY c.city
        ORDER BY recognized_revenue DESC;
    """,
    "04_revenue_by_payment_mode": """
        SELECT
            payment_mode,
            ROUND(SUM(recognized_revenue), 2) AS recognized_revenue,
            SUM(delivered_flag) AS delivered_orders
        FROM fact_orders
        GROUP BY payment_mode
        ORDER BY recognized_revenue DESC;
    """,
    "05_top_20_customers": """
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
    """,
    "06_acquisition_channel_value": """
        SELECT
            acquisition_channel,
            COUNT(*) AS acquired_customers,
            SUM(repeat_customer_flag) AS repeat_customers,
            ROUND(
                SUM(repeat_customer_flag) * 100.0
                / NULLIF(COUNT(*), 0),
                2
            ) AS repeat_customer_rate_pct,
            ROUND(SUM(customer_recognized_revenue), 2) AS total_revenue,
            ROUND(AVG(customer_recognized_revenue), 2)
                AS avg_revenue_per_customer
        FROM dim_customers
        WHERE customer_id <> 'UNKNOWN_CUSTOMER'
        GROUP BY acquisition_channel
        ORDER BY avg_revenue_per_customer DESC;
    """,
    "07_top_restaurants": """
        SELECT *
        FROM vw_restaurant_metrics
        ORDER BY recognized_revenue DESC
        LIMIT 20;
    """,
    "08_bottom_5_restaurants": """
        SELECT *
        FROM vw_restaurant_metrics
        ORDER BY recognized_revenue ASC, total_orders ASC
        LIMIT 5;
    """,
    "09_cuisine_performance": """
        SELECT
            r.cuisine,
            SUM(o.delivered_flag) AS delivered_orders,
            ROUND(SUM(o.recognized_revenue), 2) AS recognized_revenue,
            COUNT(DISTINCT r.restaurant_id) AS restaurant_count
        FROM fact_orders o
        JOIN dim_restaurants r ON o.restaurant_id = r.restaurant_id
        GROUP BY r.cuisine
        ORDER BY delivered_orders DESC;
    """,
    "10_restaurant_rating_scatter": """
        SELECT
            restaurant_id,
            restaurant_name,
            city,
            cuisine,
            rating,
            total_orders,
            delivered_orders,
            recognized_revenue,
            average_order_value,
            cancellation_rate_pct
        FROM vw_restaurant_metrics
        ORDER BY rating, recognized_revenue DESC;
    """,
    "11_coupon_vs_non_coupon": """
        SELECT
            coupon_used,
            COUNT(*) AS total_orders,
            SUM(delivered_flag) AS delivered_orders,
            ROUND(SUM(recognized_revenue), 2) AS recognized_revenue,
            ROUND(
                SUM(recognized_revenue) * 1.0
                / NULLIF(SUM(delivered_flag), 0),
                2
            ) AS average_order_value
        FROM fact_orders
        GROUP BY coupon_used;
    """,
    "12_coupon_retention": """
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
    """,
    "13_operational_summary": """
        SELECT
            COUNT(*) AS total_orders,
            SUM(delivered_flag) AS delivered_orders,
            SUM(cancelled_flag) AS cancelled_orders,
            SUM(refunded_flag) AS refunded_orders,
            ROUND(SUM(cancelled_flag) * 100.0 / COUNT(*), 2)
                AS cancellation_rate_pct,
            ROUND(SUM(refunded_flag) * 100.0 / COUNT(*), 2)
                AS refund_rate_pct,
            ROUND(SUM(revenue_lost_to_cancellation), 2)
                AS revenue_lost_to_cancellation
        FROM fact_orders;
    """,
    "14_high_cancellation_restaurants": """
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
    """,
    "15_churn_summary": """
        SELECT
            COUNT(*) AS ordering_customers,
            SUM(churn_flag) AS churned_customers,
            ROUND(
                SUM(churn_flag) * 100.0 / COUNT(*),
                2
            ) AS churn_rate_pct,
            ROUND(
                SUM(
                    CASE WHEN churn_flag = 1
                         THEN customer_recognized_revenue
                         ELSE 0 END
                ),
                2
            ) AS revenue_at_risk,
            SUM(high_value_churned_flag) AS high_value_churned_customers
        FROM dim_customers
        WHERE total_orders > 0
          AND customer_id <> 'UNKNOWN_CUSTOMER';
    """,
    "16_churn_by_city": """
        SELECT
            city,
            COUNT(*) AS ordering_customers,
            SUM(churn_flag) AS churned_customers,
            ROUND(
                SUM(churn_flag) * 100.0 / COUNT(*),
                2
            ) AS churn_rate_pct,
            ROUND(
                SUM(
                    CASE WHEN churn_flag = 1
                         THEN customer_recognized_revenue
                         ELSE 0 END
                ),
                2
            ) AS revenue_at_risk
        FROM dim_customers
        WHERE total_orders > 0
          AND customer_id <> 'UNKNOWN_CUSTOMER'
        GROUP BY city
        ORDER BY churn_rate_pct DESC, churned_customers DESC;
    """,
    "17_high_value_churned_customers": """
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
    """,
    "18_monthly_operations": """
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
    """,
}


def main() -> None:
    if not DATABASE_PATH.exists():
        raise FileNotFoundError(
            f"Database not found: {DATABASE_PATH}. "
            "Run scripts/04_build_sqlite_database.py first."
        )

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    print("=" * 72)
    print("ZOMATO PHASE 4: RUN SQL BUSINESS ANALYSIS")
    print("=" * 72)

    with sqlite3.connect(DATABASE_PATH) as connection:
        for name, query in QUERIES.items():
            frame = pd.read_sql_query(query, connection)
            output_path = OUTPUT_DIR / f"{name}.csv"
            frame.to_csv(output_path, index=False, encoding="utf-8-sig")
            print(f"[CREATED] {output_path.name}: {len(frame):,} rows")

    print("\nPHASE 4 ANALYSIS STATUS: COMPLETE")
    print(f"Results folder: {OUTPUT_DIR}")
    print("Next phase: connect the cleaned model to Power BI.")


if __name__ == "__main__":
    main()
