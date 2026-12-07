"""Phase 1: Zomato dataset audit.

Run from the project root:
    python scripts/01_data_audit.py

The script reads the three Excel sheets, validates their structure and creates
CSV, text and PNG audit outputs inside outputs/audit.
"""

from __future__ import annotations

import sys
from pathlib import Path
from typing import Any

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
INPUT_FILE = PROJECT_ROOT / "data" / "raw" / "Zomato_Order_Data.xlsx"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "audit"

EXPECTED_COLUMNS = {
    "Customer": [
        "Customer_id",
        "Customer_name",
        "City",
        "Signup_Time",
        "Acquisition_channel",
    ],
    "Restaurants": [
        "restaurant_id",
        "restaurant_name",
        "cuisine",
        "city",
        "avg_rating",
    ],
    "Orders": [
        "order_id",
        "customer_id",
        "restaurant_id",
        "order_timestamp",
        "order_amount",
        "discount_amount",
        "delivery_fee",
        "payment_mode",
        "order_status",
    ],
}


def convert_excel_datetime(series: pd.Series) -> pd.Series:
    """Convert either Excel serial dates or normal date strings to datetime."""
    numeric = pd.to_numeric(series, errors="coerce")
    parsed_numeric = pd.to_datetime(
        numeric,
        unit="D",
        origin="1899-12-30",
        errors="coerce",
    )
    parsed_text = pd.to_datetime(series, errors="coerce")
    return parsed_numeric.fillna(parsed_text)


def yes_no(value: bool) -> str:
    return "Yes" if bool(value) else "No"


def load_data() -> dict[str, pd.DataFrame]:
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Input file not found: {INPUT_FILE}\n"
            "Place Zomato_Order_Data.xlsx inside data/raw/."
        )

    workbook = pd.ExcelFile(INPUT_FILE)
    missing_sheets = sorted(set(EXPECTED_COLUMNS) - set(workbook.sheet_names))
    if missing_sheets:
        raise ValueError(f"Missing required sheets: {missing_sheets}")

    frames = {
        sheet_name: pd.read_excel(INPUT_FILE, sheet_name=sheet_name)
        for sheet_name in EXPECTED_COLUMNS
    }

    for sheet_name, expected in EXPECTED_COLUMNS.items():
        frames[sheet_name].columns = frames[sheet_name].columns.astype(str).str.strip()
        missing_columns = sorted(set(expected) - set(frames[sheet_name].columns))
        if missing_columns:
            raise ValueError(
                f"Sheet '{sheet_name}' is missing columns: {missing_columns}"
            )

    return frames


def build_table_summary(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    rows: list[dict[str, Any]] = []
    for name, df in frames.items():
        rows.append(
            {
                "table": name,
                "rows": len(df),
                "columns": len(df.columns),
                "duplicate_full_rows": int(df.duplicated().sum()),
                "completely_empty_rows": int(df.isna().all(axis=1).sum()),
                "total_missing_cells": int(df.isna().sum().sum()),
            }
        )
    return pd.DataFrame(rows)


def build_missing_summary(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    records: list[dict[str, Any]] = []
    for table_name, df in frames.items():
        for column in df.columns:
            missing = int(df[column].isna().sum())
            records.append(
                {
                    "table": table_name,
                    "column": column,
                    "data_type": str(df[column].dtype),
                    "missing_values": missing,
                    "missing_percent": round((missing / len(df) * 100), 2)
                    if len(df)
                    else 0,
                    "unique_values": int(df[column].nunique(dropna=True)),
                }
            )
    return pd.DataFrame(records)


def build_categorical_summary(frames: dict[str, pd.DataFrame]) -> pd.DataFrame:
    selected = {
        "Customer": ["City", "Acquisition_channel"],
        "Restaurants": ["cuisine", "city"],
        "Orders": ["payment_mode", "order_status"],
    }
    records: list[dict[str, Any]] = []
    for table_name, columns in selected.items():
        df = frames[table_name]
        for column in columns:
            counts = (
                df[column]
                .fillna("<MISSING>")
                .astype(str)
                .str.strip()
                .value_counts(dropna=False)
            )
            for value, count in counts.items():
                records.append(
                    {
                        "table": table_name,
                        "column": column,
                        "value": value,
                        "count": int(count),
                        "percent": round(count / len(df) * 100, 2),
                    }
                )
    return pd.DataFrame(records)


def audit_business_rules(
    customers: pd.DataFrame,
    restaurants: pd.DataFrame,
    orders: pd.DataFrame,
) -> tuple[pd.DataFrame, dict[str, Any]]:
    customers = customers.copy()
    restaurants = restaurants.copy()
    orders = orders.copy()

    customers["Signup_Time"] = convert_excel_datetime(customers["Signup_Time"])
    orders["order_timestamp"] = convert_excel_datetime(orders["order_timestamp"])

    for column in ["order_amount", "discount_amount", "delivery_fee"]:
        orders[column] = pd.to_numeric(orders[column], errors="coerce")
    restaurants["avg_rating"] = pd.to_numeric(
        restaurants["avg_rating"], errors="coerce"
    )

    customer_ids = set(customers["Customer_id"].dropna().astype(str))
    restaurant_ids = set(restaurants["restaurant_id"].dropna().astype(str))

    unknown_customer_mask = ~orders["customer_id"].astype(str).isin(customer_ids)
    unknown_restaurant_mask = ~orders["restaurant_id"].astype(str).isin(restaurant_ids)

    chronology = orders[["order_id", "customer_id", "order_timestamp"]].merge(
        customers[["Customer_id", "Signup_Time"]],
        left_on="customer_id",
        right_on="Customer_id",
        how="left",
    )
    orders_before_signup_mask = (
        chronology["Signup_Time"].notna()
        & chronology["order_timestamp"].notna()
        & (chronology["order_timestamp"] < chronology["Signup_Time"])
    )

    issues = [
        {
            "check": "Duplicate customer IDs",
            "issue_count": int(customers["Customer_id"].duplicated().sum()),
            "severity": "High",
            "passed": yes_no(not customers["Customer_id"].duplicated().any()),
            "recommended_action": "Investigate duplicate customer records.",
        },
        {
            "check": "Duplicate restaurant IDs",
            "issue_count": int(restaurants["restaurant_id"].duplicated().sum()),
            "severity": "High",
            "passed": yes_no(not restaurants["restaurant_id"].duplicated().any()),
            "recommended_action": "Investigate duplicate restaurant records.",
        },
        {
            "check": "Duplicate order IDs",
            "issue_count": int(orders["order_id"].duplicated().sum()),
            "severity": "High",
            "passed": yes_no(not orders["order_id"].duplicated().any()),
            "recommended_action": "Remove or resolve duplicate orders before analysis.",
        },
        {
            "check": "Orders referencing missing customers",
            "issue_count": int(unknown_customer_mask.sum()),
            "severity": "High",
            "passed": yes_no(not unknown_customer_mask.any()),
            "recommended_action": "Create an Unknown Customer record; do not delete valid orders.",
        },
        {
            "check": "Orders referencing missing restaurants",
            "issue_count": int(unknown_restaurant_mask.sum()),
            "severity": "High",
            "passed": yes_no(not unknown_restaurant_mask.any()),
            "recommended_action": "Resolve the restaurant foreign-key mismatch.",
        },
        {
            "check": "Orders occurring before customer signup",
            "issue_count": int(orders_before_signup_mask.sum()),
            "severity": "Medium",
            "passed": yes_no(not orders_before_signup_mask.any()),
            "recommended_action": (
                "Preserve Signup_Time but use First Order Date for cohort and tenure analysis."
            ),
        },
        {
            "check": "Negative order amounts",
            "issue_count": int((orders["order_amount"] < 0).sum()),
            "severity": "High",
            "passed": yes_no(not (orders["order_amount"] < 0).any()),
            "recommended_action": "Investigate invalid monetary values.",
        },
        {
            "check": "Discount greater than order amount",
            "issue_count": int(
                (orders["discount_amount"] > orders["order_amount"]).sum()
            ),
            "severity": "High",
            "passed": yes_no(
                not (orders["discount_amount"] > orders["order_amount"]).any()
            ),
            "recommended_action": "Validate discount rules and monetary fields.",
        },
        {
            "check": "Restaurant ratings outside 0 to 5",
            "issue_count": int(
                (~restaurants["avg_rating"].between(0, 5, inclusive="both")).sum()
            ),
            "severity": "Medium",
            "passed": yes_no(
                restaurants["avg_rating"].between(0, 5, inclusive="both").all()
            ),
            "recommended_action": "Correct or exclude invalid ratings.",
        },
    ]

    latest_order = orders["order_timestamp"].max()
    earliest_order = orders["order_timestamp"].min()

    key_facts = {
        "customer_rows": len(customers),
        "restaurant_rows": len(restaurants),
        "order_rows": len(orders),
        "distinct_order_customers": int(orders["customer_id"].nunique()),
        "distinct_order_restaurants": int(orders["restaurant_id"].nunique()),
        "earliest_order_timestamp": earliest_order,
        "latest_order_timestamp": latest_order,
        "unknown_customer_orders": int(unknown_customer_mask.sum()),
        "unknown_restaurant_orders": int(unknown_restaurant_mask.sum()),
        "orders_before_signup": int(orders_before_signup_mask.sum()),
        "gross_order_value": float(orders["order_amount"].sum()),
        "total_discount": float(orders["discount_amount"].sum()),
        "total_delivery_fee": float(orders["delivery_fee"].sum()),
    }

    return pd.DataFrame(issues), key_facts


def create_charts(orders: pd.DataFrame) -> None:
    chart_data = orders.copy()
    chart_data["order_timestamp"] = convert_excel_datetime(
        chart_data["order_timestamp"]
    )

    status_counts = chart_data["order_status"].fillna("Missing").value_counts()
    fig, ax = plt.subplots(figsize=(9, 5))
    status_counts.plot(kind="bar", ax=ax)
    ax.set_title("Order Status Distribution")
    ax.set_xlabel("Order Status")
    ax.set_ylabel("Number of Orders")
    ax.tick_params(axis="x", rotation=0)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "order_status_distribution.png", dpi=180)
    plt.close(fig)

    monthly = (
        chart_data.dropna(subset=["order_timestamp"])
        .set_index("order_timestamp")
        .resample("MS")
        .size()
    )
    fig, ax = plt.subplots(figsize=(11, 5))
    monthly.plot(ax=ax, marker="o")
    ax.set_title("Monthly Order Volume")
    ax.set_xlabel("Month")
    ax.set_ylabel("Number of Orders")
    ax.grid(alpha=0.25)
    fig.tight_layout()
    fig.savefig(OUTPUT_DIR / "monthly_order_volume.png", dpi=180)
    plt.close(fig)


def write_text_report(
    table_summary: pd.DataFrame,
    issues: pd.DataFrame,
    key_facts: dict[str, Any],
) -> None:
    lines = [
        "ZOMATO DATA AUDIT REPORT",
        "=" * 70,
        "",
        "1. TABLE SUMMARY",
        table_summary.to_string(index=False),
        "",
        "2. KEY FACTS",
    ]
    for key, value in key_facts.items():
        if isinstance(value, pd.Timestamp):
            value = value.strftime("%Y-%m-%d %H:%M:%S")
        elif isinstance(value, float):
            value = f"{value:,.2f}"
        lines.append(f"- {key}: {value}")

    lines.extend(
        [
            "",
            "3. DATA QUALITY CHECKS",
            issues.to_string(index=False),
            "",
            "Decision: Do not clean the source workbook directly. The next phase will",
            "create reproducible cleaned CSV files while preserving the raw data.",
        ]
    )
    (OUTPUT_DIR / "audit_report.txt").write_text("\n".join(lines), encoding="utf-8")


def main() -> int:
    try:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
        frames = load_data()

        customers = frames["Customer"]
        restaurants = frames["Restaurants"]
        orders = frames["Orders"]

        table_summary = build_table_summary(frames)
        missing_summary = build_missing_summary(frames)
        categorical_summary = build_categorical_summary(frames)
        quality_issues, key_facts = audit_business_rules(
            customers, restaurants, orders
        )

        table_summary.to_csv(OUTPUT_DIR / "table_summary.csv", index=False)
        missing_summary.to_csv(OUTPUT_DIR / "missing_values.csv", index=False)
        categorical_summary.to_csv(
            OUTPUT_DIR / "categorical_summary.csv", index=False
        )
        quality_issues.to_csv(
            OUTPUT_DIR / "data_quality_issues.csv", index=False
        )

        create_charts(orders)
        write_text_report(table_summary, quality_issues, key_facts)

        print("\nPHASE 1 DATA AUDIT COMPLETED")
        print("=" * 50)
        print(table_summary.to_string(index=False))
        print("\nImportant checks:")
        print(
            quality_issues[
                ["check", "issue_count", "severity", "passed"]
            ].to_string(index=False)
        )
        print(f"\nOutputs saved to: {OUTPUT_DIR}")
        return 0

    except Exception as exc:  # friendly error for a beginner project workflow
        print(f"\nERROR: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
