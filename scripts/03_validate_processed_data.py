"""Validate the cleaned Zomato tables created in Phase 3.

Run from the project root:
    python scripts/03_validate_processed_data.py
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "cleaning"

CUSTOMERS_PATH = PROCESSED_DIR / "customers_clean.csv"
RESTAURANTS_PATH = PROCESSED_DIR / "restaurants_clean.csv"
ORDERS_PATH = PROCESSED_DIR / "orders_clean.csv"
DATES_PATH = PROCESSED_DIR / "date_dimension.csv"
METADATA_PATH = OUTPUT_DIR / "cleaning_metadata.json"


def require_file(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(
            f"Required file not found: {path}\n"
            "Run python scripts/03_clean_and_engineer.py first."
        )


def check_result(name: str, passed: bool, details: str) -> dict[str, object]:
    return {"check": name, "passed": bool(passed), "details": details}


def main() -> None:
    required_files = [
        CUSTOMERS_PATH,
        RESTAURANTS_PATH,
        ORDERS_PATH,
        DATES_PATH,
        METADATA_PATH,
    ]
    for path in required_files:
        require_file(path)

    customers = pd.read_csv(CUSTOMERS_PATH, low_memory=False)
    restaurants = pd.read_csv(RESTAURANTS_PATH, low_memory=False)
    orders = pd.read_csv(
        ORDERS_PATH,
        parse_dates=["order_timestamp", "order_date"],
        low_memory=False,
    )
    dates = pd.read_csv(DATES_PATH, parse_dates=["date"])

    with METADATA_PATH.open("r", encoding="utf-8") as file:
        metadata = json.load(file)

    checks: list[dict[str, object]] = []

    checks.append(
        check_result(
            "Order row count preserved",
            len(orders) == metadata["source_order_rows"],
            f"{len(orders):,} processed vs {metadata['source_order_rows']:,} source",
        )
    )
    checks.append(
        check_result(
            "Restaurant row count preserved",
            len(restaurants) == metadata["source_restaurant_rows"],
            f"{len(restaurants):,} processed vs "
            f"{metadata['source_restaurant_rows']:,} source",
        )
    )

    expected_customer_rows = metadata["source_customer_rows"] + (
        1 if metadata["unknown_customer_order_count"] > 0 else 0
    )
    checks.append(
        check_result(
            "Customer row count correctly adjusted",
            len(customers) == expected_customer_rows,
            f"{len(customers):,} processed vs {expected_customer_rows:,} expected",
        )
    )

    checks.append(
        check_result(
            "Unique order IDs",
            not orders["order_id"].duplicated().any(),
            f"{int(orders['order_id'].duplicated().sum()):,} duplicate IDs",
        )
    )
    checks.append(
        check_result(
            "Unique customer IDs",
            not customers["customer_id"].duplicated().any(),
            f"{int(customers['customer_id'].duplicated().sum()):,} duplicate IDs",
        )
    )
    checks.append(
        check_result(
            "Unique restaurant IDs",
            not restaurants["restaurant_id"].duplicated().any(),
            f"{int(restaurants['restaurant_id'].duplicated().sum()):,} duplicate IDs",
        )
    )

    unmatched_customers = int(
        (~orders["customer_id"].isin(customers["customer_id"])).sum()
    )
    checks.append(
        check_result(
            "Customer referential integrity",
            unmatched_customers == 0,
            f"{unmatched_customers:,} unmatched order rows",
        )
    )

    unmatched_restaurants = int(
        (~orders["restaurant_id"].isin(restaurants["restaurant_id"])).sum()
    )
    checks.append(
        check_result(
            "Restaurant referential integrity",
            unmatched_restaurants == 0,
            f"{unmatched_restaurants:,} unmatched order rows",
        )
    )

    expected_net = (orders["order_amount"] - orders["discount_amount"]).round(2)
    checks.append(
        check_result(
            "Net order value formula",
            np.allclose(
                orders["net_order_value"], expected_net, rtol=0, atol=0.01
            ),
            "net_order_value = order_amount - discount_amount",
        )
    )

    expected_bill = (orders["net_order_value"] + orders["delivery_fee"]).round(2)
    checks.append(
        check_result(
            "Customer bill formula",
            np.allclose(
                orders["customer_bill_value"], expected_bill, rtol=0, atol=0.01
            ),
            "customer_bill_value = net_order_value + delivery_fee",
        )
    )

    non_delivered_revenue = float(
        orders.loc[
            orders["order_status"].ne("Delivered"), "recognized_revenue"
        ].abs().sum()
    )
    checks.append(
        check_result(
            "Recognized revenue status rule",
            non_delivered_revenue < 0.01,
            f"Non-delivered recognized revenue: {non_delivered_revenue:,.2f}",
        )
    )

    coupon_rule_matches = (
        orders["coupon_used_flag"]
        == orders["discount_amount"].gt(0).astype(int)
    ).all()
    checks.append(
        check_result(
            "Coupon rule",
            bool(coupon_rule_matches),
            "coupon_used_flag = 1 when discount_amount > 0",
        )
    )

    status_flag_total = orders[
        ["delivered_flag", "cancelled_flag", "refunded_flag"]
    ].sum(axis=1)
    checks.append(
        check_result(
            "Exactly one status flag per order",
            status_flag_total.eq(1).all(),
            f"{int(status_flag_total.ne(1).sum()):,} invalid rows",
        )
    )

    expected_date_rows = (
        orders["order_date"].max() - orders["order_date"].min()
    ).days + 1
    checks.append(
        check_result(
            "Continuous date dimension",
            len(dates) == expected_date_rows
            and not dates["date"].duplicated().any(),
            f"{len(dates):,} rows vs {expected_date_rows:,} expected",
        )
    )

    unknown_orders = int(orders["customer_id"].eq("UNKNOWN_CUSTOMER").sum())
    checks.append(
        check_result(
            "Unknown customer mapping",
            unknown_orders == metadata["unknown_customer_order_count"],
            f"{unknown_orders:,} mapped vs "
            f"{metadata['unknown_customer_order_count']:,} expected",
        )
    )

    chronology_count = int(orders["order_before_signup_flag"].sum())
    checks.append(
        check_result(
            "Signup chronology flags preserved",
            chronology_count == metadata["orders_before_signup"],
            f"{chronology_count:,} flagged vs "
            f"{metadata['orders_before_signup']:,} expected",
        )
    )

    gross_total = round(float(orders["order_amount"].sum()), 2)
    discount_total = round(float(orders["discount_amount"].sum()), 2)
    delivery_total = round(float(orders["delivery_fee"].sum()), 2)

    checks.append(
        check_result(
            "Gross order value preserved",
            np.isclose(gross_total, metadata["raw_gross_order_value"], atol=0.01),
            f"{gross_total:,.2f}",
        )
    )
    checks.append(
        check_result(
            "Discount total preserved",
            np.isclose(discount_total, metadata["raw_total_discount"], atol=0.01),
            f"{discount_total:,.2f}",
        )
    )
    checks.append(
        check_result(
            "Delivery fee total preserved",
            np.isclose(delivery_total, metadata["raw_total_delivery_fee"], atol=0.01),
            f"{delivery_total:,.2f}",
        )
    )

    order_revenue = round(float(orders["recognized_revenue"].sum()), 2)
    customer_revenue = round(float(customers["customer_recognized_revenue"].sum()), 2)
    checks.append(
        check_result(
            "Customer revenue aggregates match orders",
            np.isclose(order_revenue, customer_revenue, atol=0.01),
            f"Orders {order_revenue:,.2f} vs customers {customer_revenue:,.2f}",
        )
    )

    order_counts = int(orders["order_id"].nunique())
    customer_order_counts = int(customers["total_orders"].sum())
    checks.append(
        check_result(
            "Customer order aggregates match orders",
            order_counts == customer_order_counts,
            f"Orders {order_counts:,} vs customers {customer_order_counts:,}",
        )
    )

    valid_activity_labels = set(customers["activity_status"].dropna()).issubset(
        {"Active", "Churned", "No Delivered Order"}
    )
    checks.append(
        check_result(
            "Valid customer activity labels",
            valid_activity_labels,
            ", ".join(sorted(customers["activity_status"].dropna().unique())),
        )
    )

    report = pd.DataFrame(checks)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    report.to_csv(
        OUTPUT_DIR / "processed_data_validation.csv",
        index=False,
        encoding="utf-8-sig",
    )

    text_lines = [
        "ZOMATO PHASE 3 VALIDATION",
        "=" * 72,
        "",
    ]

    print("=" * 72)
    print("ZOMATO PHASE 3 VALIDATION")
    print("=" * 72)

    for item in checks:
        status = "PASS" if item["passed"] else "FAIL"
        line = f"[{status}] {item['check']}: {item['details']}"
        print(line)
        text_lines.append(line)

    failures = report.loc[~report["passed"]]

    if failures.empty:
        final_status = (
            "\nPHASE 3 STATUS: COMPLETE\n"
            "All processed tables passed validation.\n"
            "Next phase: SQL database creation and business analysis."
        )
    else:
        final_status = (
            "\nPHASE 3 STATUS: FAILED\n"
            "Fix every failed validation before moving forward."
        )

    print(final_status)
    text_lines.append(final_status)
    (OUTPUT_DIR / "processed_data_validation.txt").write_text(
        "\n".join(text_lines), encoding="utf-8"
    )

    if not failures.empty:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
