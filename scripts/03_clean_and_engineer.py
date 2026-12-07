"""Phase 3: clean the Zomato dataset and create Power BI-ready tables.

Run from the project root:
    python scripts/03_clean_and_engineer.py

Inputs:
    data/raw/Zomato_Order_Data.xlsx
    config/business_rules.json

Outputs:
    data/processed/customers_clean.csv
    data/processed/restaurants_clean.csv
    data/processed/orders_clean.csv
    data/processed/date_dimension.csv
    outputs/cleaning/baseline_kpis.csv
    outputs/cleaning/cleaning_summary.csv
    outputs/cleaning/cleaning_metadata.json
    outputs/cleaning/cleaning_report.txt
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "cleaning"
CONFIG_PATH = PROJECT_ROOT / "config" / "business_rules.json"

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
    """Parse normal datetimes and Excel serial dates safely."""
    numeric = pd.to_numeric(series, errors="coerce")
    serial_mask = numeric.between(20_000, 80_000, inclusive="both")

    parsed_text = pd.to_datetime(series, errors="coerce")
    parsed_serial = pd.to_datetime(
        numeric.where(serial_mask),
        unit="D",
        origin="1899-12-30",
        errors="coerce",
    )

    return parsed_text.where(~serial_mask, parsed_serial)


def clean_text(series: pd.Series, *, title_case: bool = False) -> pd.Series:
    result = series.astype("string").str.strip()
    result = result.replace({"": pd.NA, "nan": pd.NA, "None": pd.NA})
    if title_case:
        result = result.str.title()
    return result


def find_input_workbook(explicit_path: str | None) -> Path:
    if explicit_path:
        path = Path(explicit_path).expanduser().resolve()
        if not path.exists():
            raise FileNotFoundError(f"Workbook not found: {path}")
        return path

    preferred = RAW_DIR / "Zomato_Order_Data.xlsx"
    if preferred.exists():
        return preferred

    candidates = [
        path
        for path in RAW_DIR.glob("*.xlsx")
        if not path.name.startswith("~$")
        and "zomato" in path.name.lower()
        and "order" in path.name.lower()
    ]

    if not candidates:
        raise FileNotFoundError(
            "No Zomato order workbook was found in data/raw/. "
            "Copy Zomato_Order_Data.xlsx into that folder."
        )

    if len(candidates) > 1:
        names = "\n".join(f"- {path.name}" for path in candidates)
        raise RuntimeError(
            "Multiple Zomato workbooks were found. Run with --input and the "
            f"exact workbook path:\n{names}"
        )

    return candidates[0]


def load_rules() -> dict[str, Any]:
    if not CONFIG_PATH.exists():
        raise FileNotFoundError(
            f"Missing Phase 2 configuration: {CONFIG_PATH}. "
            "Complete Phase 2 before running Phase 3."
        )

    with CONFIG_PATH.open("r", encoding="utf-8") as file:
        return json.load(file)


def load_source_tables(workbook_path: Path) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    workbook = pd.ExcelFile(workbook_path)

    missing_sheets = sorted(set(EXPECTED_COLUMNS) - set(workbook.sheet_names))
    if missing_sheets:
        raise ValueError(f"Missing required sheets: {missing_sheets}")

    frames = {
        sheet: pd.read_excel(workbook_path, sheet_name=sheet)
        for sheet in EXPECTED_COLUMNS
    }

    for sheet, expected in EXPECTED_COLUMNS.items():
        frames[sheet].columns = frames[sheet].columns.astype(str).str.strip()
        missing_columns = sorted(set(expected) - set(frames[sheet].columns))
        if missing_columns:
            raise ValueError(
                f"Sheet '{sheet}' is missing columns: {missing_columns}"
            )

    return frames["Customer"], frames["Restaurants"], frames["Orders"]


def prepare_customers(customers: pd.DataFrame) -> pd.DataFrame:
    customers = customers[EXPECTED_COLUMNS["Customer"]].copy()
    customers = customers.rename(
        columns={
            "Customer_id": "customer_id",
            "Customer_name": "customer_name",
            "City": "city",
            "Signup_Time": "signup_time",
            "Acquisition_channel": "acquisition_channel",
        }
    )

    customers["customer_id"] = clean_text(customers["customer_id"]).str.upper()
    customers["customer_name"] = clean_text(customers["customer_name"])
    customers["city"] = clean_text(customers["city"], title_case=True)
    customers["acquisition_channel"] = clean_text(
        customers["acquisition_channel"], title_case=True
    )
    customers["signup_time"] = convert_excel_datetime(customers["signup_time"])

    if customers["customer_id"].isna().any():
        raise ValueError("Customer table contains missing customer IDs.")

    if customers["customer_id"].duplicated().any():
        duplicates = customers.loc[
            customers["customer_id"].duplicated(keep=False), "customer_id"
        ].tolist()
        raise ValueError(f"Duplicate customer IDs found: {duplicates[:10]}")

    return customers


def prepare_restaurants(restaurants: pd.DataFrame) -> pd.DataFrame:
    restaurants = restaurants[EXPECTED_COLUMNS["Restaurants"]].copy()
    restaurants = restaurants.rename(columns={"avg_rating": "rating"})

    restaurants["restaurant_id"] = clean_text(
        restaurants["restaurant_id"]
    ).str.upper()
    restaurants["restaurant_name"] = clean_text(restaurants["restaurant_name"])
    restaurants["cuisine"] = clean_text(restaurants["cuisine"], title_case=True)
    restaurants["city"] = clean_text(restaurants["city"], title_case=True)
    restaurants["rating"] = pd.to_numeric(restaurants["rating"], errors="coerce")

    if restaurants["restaurant_id"].isna().any():
        raise ValueError("Restaurant table contains missing restaurant IDs.")

    if restaurants["restaurant_id"].duplicated().any():
        duplicates = restaurants.loc[
            restaurants["restaurant_id"].duplicated(keep=False), "restaurant_id"
        ].tolist()
        raise ValueError(f"Duplicate restaurant IDs found: {duplicates[:10]}")

    invalid_ratings = restaurants["rating"].isna() | ~restaurants["rating"].between(0, 5)
    if invalid_ratings.any():
        raise ValueError("Restaurant ratings must be numeric values between 0 and 5.")

    restaurants["rating_band"] = pd.cut(
        restaurants["rating"],
        bins=[-np.inf, 4.0, 4.5, np.inf],
        labels=["Average", "Good", "Excellent"],
        right=False,
    ).astype("string")

    return restaurants.sort_values("restaurant_id").reset_index(drop=True)


def standardize_status(series: pd.Series) -> pd.Series:
    status = clean_text(series, title_case=True)
    return status.replace(
        {
            "Canceled": "Cancelled",
            "Cancel": "Cancelled",
            "Complete": "Delivered",
            "Completed": "Delivered",
            "Refund": "Refunded",
        }
    )


def create_meal_period(hour: pd.Series) -> pd.Series:
    conditions = [
        hour.between(5, 10),
        hour.between(11, 15),
        hour.between(16, 18),
        hour.between(19, 23),
    ]
    labels = ["Breakfast", "Lunch", "Evening", "Dinner"]
    values = np.select(conditions, labels, default="Late Night")
    return pd.Series(values, index=hour.index, dtype="string")


def prepare_orders(
    orders: pd.DataFrame,
    customers: pd.DataFrame,
    restaurants: pd.DataFrame,
    rules: dict[str, Any],
) -> tuple[pd.DataFrame, dict[str, Any]]:
    orders = orders[EXPECTED_COLUMNS["Orders"]].copy()

    orders["order_id"] = clean_text(orders["order_id"]).str.upper()
    orders["customer_id"] = clean_text(orders["customer_id"]).str.upper()
    orders["restaurant_id"] = clean_text(orders["restaurant_id"]).str.upper()
    orders["order_timestamp"] = convert_excel_datetime(orders["order_timestamp"])

    for column in ["order_amount", "discount_amount", "delivery_fee"]:
        orders[column] = pd.to_numeric(orders[column], errors="coerce")

    orders["payment_mode"] = clean_text(orders["payment_mode"], title_case=True)
    orders["order_status"] = standardize_status(orders["order_status"])

    required_columns = [
        "order_id",
        "customer_id",
        "restaurant_id",
        "order_timestamp",
        "order_amount",
        "discount_amount",
        "delivery_fee",
        "payment_mode",
        "order_status",
    ]
    missing = orders[required_columns].isna().sum()
    missing = missing[missing > 0]
    if not missing.empty:
        raise ValueError(
            "Orders contain missing or invalid required values:\n"
            f"{missing.to_string()}"
        )

    if orders["order_id"].duplicated().any():
        duplicates = orders.loc[
            orders["order_id"].duplicated(keep=False), "order_id"
        ].tolist()
        raise ValueError(f"Duplicate order IDs found: {duplicates[:10]}")

    if (orders[["order_amount", "discount_amount", "delivery_fee"]] < 0).any().any():
        raise ValueError("Negative monetary values were found in Orders.")

    if (orders["discount_amount"] > orders["order_amount"]).any():
        raise ValueError("At least one discount is greater than its order amount.")

    valid_statuses = {
        rules["order_status_rules"]["recognized_revenue_status"],
        rules["order_status_rules"]["cancelled_status"],
        rules["order_status_rules"]["refunded_status"],
    }
    unknown_statuses = sorted(set(orders["order_status"]) - valid_statuses)
    if unknown_statuses:
        raise ValueError(
            f"Unexpected order statuses found: {unknown_statuses}. "
            f"Expected: {sorted(valid_statuses)}"
        )

    customer_ids = set(customers["customer_id"])
    restaurant_ids = set(restaurants["restaurant_id"])

    orders["source_customer_id"] = orders["customer_id"]
    missing_customer_mask = ~orders["customer_id"].isin(customer_ids)
    missing_customer_ids = sorted(
        orders.loc[missing_customer_mask, "customer_id"].unique().tolist()
    )

    unknown_customer_id = rules["unknown_customer"]["customer_id"]
    orders.loc[missing_customer_mask, "customer_id"] = unknown_customer_id

    missing_restaurant_mask = ~orders["restaurant_id"].isin(restaurant_ids)
    if missing_restaurant_mask.any():
        values = sorted(
            orders.loc[missing_restaurant_mask, "restaurant_id"].unique().tolist()
        )
        raise ValueError(
            "Orders reference restaurant IDs absent from Restaurants: "
            f"{values[:10]}"
        )

    signup_lookup = customers.set_index("customer_id")["signup_time"]
    orders["customer_signup_time"] = orders["source_customer_id"].map(signup_lookup)
    orders["order_before_signup_flag"] = (
        orders["customer_signup_time"].notna()
        & (orders["order_timestamp"] < orders["customer_signup_time"])
    ).astype("int8")
    orders = orders.drop(columns="customer_signup_time")

    delivered_status = rules["order_status_rules"]["recognized_revenue_status"]
    cancelled_status = rules["order_status_rules"]["cancelled_status"]
    refunded_status = rules["order_status_rules"]["refunded_status"]

    orders["gross_order_value"] = orders["order_amount"].round(2)
    orders["net_order_value"] = (
        orders["order_amount"] - orders["discount_amount"]
    ).round(2)
    orders["customer_bill_value"] = (
        orders["net_order_value"] + orders["delivery_fee"]
    ).round(2)

    orders["delivered_flag"] = orders["order_status"].eq(delivered_status).astype("int8")
    orders["cancelled_flag"] = orders["order_status"].eq(cancelled_status).astype("int8")
    orders["refunded_flag"] = orders["order_status"].eq(refunded_status).astype("int8")
    orders["coupon_used_flag"] = orders["discount_amount"].gt(0).astype("int8")
    orders["coupon_used"] = np.where(
        orders["coupon_used_flag"].eq(1), "Yes", "No"
    )

    orders["recognized_revenue"] = np.where(
        orders["delivered_flag"].eq(1), orders["net_order_value"], 0.0
    ).round(2)
    orders["recognized_customer_bill"] = np.where(
        orders["delivered_flag"].eq(1), orders["customer_bill_value"], 0.0
    ).round(2)
    orders["revenue_lost_to_cancellation"] = np.where(
        orders["cancelled_flag"].eq(1), orders["net_order_value"], 0.0
    ).round(2)

    orders["order_date"] = orders["order_timestamp"].dt.normalize()
    orders["order_year"] = orders["order_timestamp"].dt.year.astype("int16")
    orders["order_quarter"] = "Q" + orders["order_timestamp"].dt.quarter.astype(str)
    orders["order_month_number"] = orders["order_timestamp"].dt.month.astype("int8")
    orders["order_month_name"] = orders["order_timestamp"].dt.month_name()
    orders["order_year_month"] = orders["order_timestamp"].dt.strftime("%Y-%m")
    orders["order_year_month_sort"] = (
        orders["order_timestamp"].dt.year * 100
        + orders["order_timestamp"].dt.month
    ).astype("int32")
    orders["order_day_name"] = orders["order_timestamp"].dt.day_name()
    orders["order_day_number"] = (
        orders["order_timestamp"].dt.dayofweek + 1
    ).astype("int8")
    orders["order_hour"] = orders["order_timestamp"].dt.hour.astype("int8")
    orders["weekend_flag"] = orders["order_timestamp"].dt.dayofweek.ge(5).astype("int8")
    orders["day_type"] = np.where(
        orders["weekend_flag"].eq(1), "Weekend", "Weekday"
    )
    orders["meal_period"] = create_meal_period(orders["order_hour"])

    ordered_columns = [
        "order_id",
        "customer_id",
        "source_customer_id",
        "restaurant_id",
        "order_timestamp",
        "order_date",
        "order_year",
        "order_quarter",
        "order_month_number",
        "order_month_name",
        "order_year_month",
        "order_year_month_sort",
        "order_day_name",
        "order_day_number",
        "order_hour",
        "day_type",
        "weekend_flag",
        "meal_period",
        "order_amount",
        "discount_amount",
        "delivery_fee",
        "gross_order_value",
        "net_order_value",
        "customer_bill_value",
        "recognized_revenue",
        "recognized_customer_bill",
        "revenue_lost_to_cancellation",
        "coupon_used",
        "coupon_used_flag",
        "payment_mode",
        "order_status",
        "delivered_flag",
        "cancelled_flag",
        "refunded_flag",
        "order_before_signup_flag",
    ]

    metadata = {
        "unknown_customer_order_count": int(missing_customer_mask.sum()),
        "unmatched_source_customer_ids": missing_customer_ids,
        "orders_before_signup": int(orders["order_before_signup_flag"].sum()),
        "raw_gross_order_value": round(float(orders["order_amount"].sum()), 2),
        "raw_total_discount": round(float(orders["discount_amount"].sum()), 2),
        "raw_total_delivery_fee": round(float(orders["delivery_fee"].sum()), 2),
    }

    return (
        orders[ordered_columns]
        .sort_values(["order_timestamp", "order_id"])
        .reset_index(drop=True),
        metadata,
    )


def add_unknown_customer(
    customers: pd.DataFrame,
    rules: dict[str, Any],
    unknown_customer_orders: int,
) -> pd.DataFrame:
    if unknown_customer_orders == 0:
        return customers.copy()

    unknown = rules["unknown_customer"]
    unknown_row = pd.DataFrame(
        [
            {
                "customer_id": unknown["customer_id"],
                "customer_name": unknown["customer_name"],
                "city": unknown["city"],
                "signup_time": pd.NaT,
                "acquisition_channel": unknown["acquisition_channel"],
            }
        ]
    )

    return pd.concat([customers, unknown_row], ignore_index=True)


def build_customer_features(
    customers: pd.DataFrame,
    orders: pd.DataFrame,
    rules: dict[str, Any],
) -> tuple[pd.DataFrame, dict[str, Any]]:
    customers = customers.copy()

    analysis_timestamp = orders["order_timestamp"].max()
    churn_days = int(rules["customer_rules"]["churn_inactivity_days"])
    repeat_minimum = int(
        rules["customer_rules"]["repeat_customer_min_delivered_orders"]
    )
    high_value_percentile = float(
        rules["customer_rules"]["high_value_percentile"]
    )
    retention_days = int(
        rules["customer_rules"]["coupon_retention_window_days"]
    )
    unknown_customer_id = rules["unknown_customer"]["customer_id"]

    order_summary = (
        orders.groupby("customer_id", as_index=False)
        .agg(
            first_order_timestamp=("order_timestamp", "min"),
            last_order_timestamp=("order_timestamp", "max"),
            total_orders=("order_id", "nunique"),
            delivered_orders=("delivered_flag", "sum"),
            cancelled_orders=("cancelled_flag", "sum"),
            refunded_orders=("refunded_flag", "sum"),
            coupon_orders=("coupon_used_flag", "sum"),
            gross_order_value=("gross_order_value", "sum"),
            total_discount=("discount_amount", "sum"),
            total_delivery_fee=("delivery_fee", "sum"),
            customer_recognized_revenue=("recognized_revenue", "sum"),
            customer_recognized_bill=("recognized_customer_bill", "sum"),
        )
    )

    delivered = (
        orders.loc[orders["delivered_flag"].eq(1)]
        .sort_values(["customer_id", "order_timestamp", "order_id"])
        .copy()
    )
    delivered["delivered_sequence"] = delivered.groupby("customer_id").cumcount() + 1

    first_delivered = delivered.loc[
        delivered["delivered_sequence"].eq(1),
        ["customer_id", "order_timestamp", "coupon_used_flag"],
    ].rename(
        columns={
            "order_timestamp": "first_delivered_order_timestamp",
            "coupon_used_flag": "first_delivered_order_coupon_flag",
        }
    )

    second_delivered = delivered.loc[
        delivered["delivered_sequence"].eq(2),
        ["customer_id", "order_timestamp"],
    ].rename(columns={"order_timestamp": "second_delivered_order_timestamp"})

    last_delivered = (
        delivered.groupby("customer_id", as_index=False)
        .agg(last_delivered_order_timestamp=("order_timestamp", "max"))
    )

    result = customers.merge(
        order_summary, on="customer_id", how="left", validate="one_to_one"
    )
    result = result.merge(
        first_delivered, on="customer_id", how="left", validate="one_to_one"
    )
    result = result.merge(
        second_delivered, on="customer_id", how="left", validate="one_to_one"
    )
    result = result.merge(
        last_delivered, on="customer_id", how="left", validate="one_to_one"
    )

    count_columns = [
        "total_orders",
        "delivered_orders",
        "cancelled_orders",
        "refunded_orders",
        "coupon_orders",
    ]
    money_columns = [
        "gross_order_value",
        "total_discount",
        "total_delivery_fee",
        "customer_recognized_revenue",
        "customer_recognized_bill",
    ]

    for column in count_columns:
        result[column] = result[column].fillna(0).astype("int32")

    for column in money_columns:
        result[column] = result[column].fillna(0).round(2)

    result["first_order_date"] = result["first_order_timestamp"].dt.normalize()
    result["cohort_month"] = result["first_order_timestamp"].dt.strftime("%Y-%m")

    result["signup_data_quality_flag"] = np.select(
        [
            result["signup_time"].isna(),
            result["first_order_timestamp"].isna(),
            result["first_order_timestamp"] < result["signup_time"],
        ],
        [
            "Missing Signup",
            "No Orders",
            "First Order Before Signup",
        ],
        default="Valid",
    )
    result["first_order_before_signup_flag"] = (
        result["signup_data_quality_flag"].eq("First Order Before Signup")
    ).astype("int8")

    result["days_since_last_delivered_order"] = (
        analysis_timestamp - result["last_delivered_order_timestamp"]
    ).dt.days.astype("Int64")

    # NumPy's select requires plain boolean arrays. The nullable Int64
    # days-since column can produce pd.NA values for customers without a
    # delivered order, so convert missing inactivity checks to False.
    no_delivered = (
        result["delivered_orders"].eq(0).fillna(False).to_numpy(dtype=bool)
    )
    inactive = (
        result["days_since_last_delivered_order"]
        .gt(churn_days)
        .fillna(False)
        .to_numpy(dtype=bool)
    )

    result["activity_status"] = np.select(
        [no_delivered, inactive],
        ["No Delivered Order", "Churned"],
        default="Active",
    )
    result["churn_flag"] = result["activity_status"].isin(
        ["Churned", "No Delivered Order"]
    ).astype("int8")

    result["repeat_customer_flag"] = result["delivered_orders"].ge(
        repeat_minimum
    ).astype("int8")
    result["customer_type"] = np.select(
        [
            result["delivered_orders"].eq(0),
            result["repeat_customer_flag"].eq(1),
        ],
        ["No Delivered Order", "Repeat Customer"],
        default="One-Time Customer",
    )

    result["customer_aov"] = np.where(
        result["delivered_orders"].gt(0),
        result["customer_recognized_revenue"] / result["delivered_orders"],
        0.0,
    ).round(2)

    known_positive_revenue = result.loc[
        result["customer_id"].ne(unknown_customer_id)
        & result["customer_recognized_revenue"].gt(0),
        "customer_recognized_revenue",
    ]

    if known_positive_revenue.empty:
        high_value_threshold = 0.0
        median_revenue = 0.0
    else:
        high_value_threshold = float(
            known_positive_revenue.quantile(high_value_percentile)
        )
        median_revenue = float(known_positive_revenue.median())

    result["high_value_customer_flag"] = (
        result["customer_recognized_revenue"].gt(0)
        & result["customer_recognized_revenue"].ge(high_value_threshold)
    ).astype("int8")
    result["high_value_churned_flag"] = (
        result["high_value_customer_flag"].eq(1)
        & result["churn_flag"].eq(1)
    ).astype("int8")

    result["customer_value_segment"] = np.select(
        [
            result["customer_recognized_revenue"].le(0),
            result["customer_recognized_revenue"].ge(high_value_threshold),
            result["customer_recognized_revenue"].ge(median_revenue),
        ],
        ["No Delivered Revenue", "High Value", "Medium Value"],
        default="Low Value",
    )

    result["revenue_at_risk"] = np.where(
        result["churn_flag"].eq(1),
        result["customer_recognized_revenue"],
        0.0,
    ).round(2)

    result["first_delivered_order_coupon_flag"] = (
        result["first_delivered_order_coupon_flag"].fillna(0).astype("int8")
    )
    result["coupon_acquired_customer"] = np.where(
        result["first_delivered_order_coupon_flag"].eq(1), "Yes", "No"
    )
    result["second_order_within_90_days_flag"] = (
        result["second_delivered_order_timestamp"].notna()
        & result["first_delivered_order_timestamp"].notna()
        & (
            result["second_delivered_order_timestamp"]
            <= result["first_delivered_order_timestamp"]
            + pd.Timedelta(days=retention_days)
        )
    ).astype("int8")

    ordered_columns = [
        "customer_id",
        "customer_name",
        "city",
        "acquisition_channel",
        "signup_time",
        "signup_data_quality_flag",
        "first_order_before_signup_flag",
        "first_order_timestamp",
        "first_order_date",
        "cohort_month",
        "last_order_timestamp",
        "first_delivered_order_timestamp",
        "second_delivered_order_timestamp",
        "last_delivered_order_timestamp",
        "days_since_last_delivered_order",
        "total_orders",
        "delivered_orders",
        "cancelled_orders",
        "refunded_orders",
        "coupon_orders",
        "gross_order_value",
        "total_discount",
        "total_delivery_fee",
        "customer_recognized_revenue",
        "customer_recognized_bill",
        "customer_aov",
        "customer_type",
        "repeat_customer_flag",
        "activity_status",
        "churn_flag",
        "customer_value_segment",
        "high_value_customer_flag",
        "high_value_churned_flag",
        "revenue_at_risk",
        "first_delivered_order_coupon_flag",
        "coupon_acquired_customer",
        "second_order_within_90_days_flag",
    ]

    metadata = {
        "analysis_timestamp": analysis_timestamp.isoformat(),
        "churn_threshold_date": (
            analysis_timestamp - pd.Timedelta(days=churn_days)
        ).isoformat(),
        "churn_inactivity_days": churn_days,
        "repeat_customer_min_delivered_orders": repeat_minimum,
        "high_value_percentile": high_value_percentile,
        "high_value_revenue_threshold": round(high_value_threshold, 2),
        "coupon_retention_window_days": retention_days,
    }

    return (
        result[ordered_columns].sort_values("customer_id").reset_index(drop=True),
        metadata,
    )


def create_date_dimension(orders: pd.DataFrame) -> pd.DataFrame:
    start_date = orders["order_date"].min()
    end_date = orders["order_date"].max()

    dates = pd.DataFrame(
        {"date": pd.date_range(start=start_date, end=end_date, freq="D")}
    )
    dates["year"] = dates["date"].dt.year.astype("int16")
    dates["quarter"] = "Q" + dates["date"].dt.quarter.astype(str)
    dates["month_number"] = dates["date"].dt.month.astype("int8")
    dates["month_name"] = dates["date"].dt.month_name()
    dates["year_month"] = dates["date"].dt.strftime("%Y-%m")
    dates["year_month_sort"] = (
        dates["date"].dt.year * 100 + dates["date"].dt.month
    ).astype("int32")
    dates["week_number"] = dates["date"].dt.isocalendar().week.astype("int16")
    dates["day_of_month"] = dates["date"].dt.day.astype("int8")
    dates["day_name"] = dates["date"].dt.day_name()
    dates["day_number"] = (dates["date"].dt.dayofweek + 1).astype("int8")
    dates["weekend_flag"] = dates["date"].dt.dayofweek.ge(5).astype("int8")
    dates["day_type"] = np.where(
        dates["weekend_flag"].eq(1), "Weekend", "Weekday"
    )
    return dates


def create_baseline_kpis(
    orders: pd.DataFrame,
    customers: pd.DataFrame,
) -> pd.DataFrame:
    total_orders = int(orders["order_id"].nunique())
    delivered_orders = int(orders["delivered_flag"].sum())
    cancelled_orders = int(orders["cancelled_flag"].sum())
    refunded_orders = int(orders["refunded_flag"].sum())
    recognized_revenue = float(orders["recognized_revenue"].sum())
    delivered_customers = int((customers["delivered_orders"] > 0).sum())
    ordering_customers = int((customers["total_orders"] > 0).sum())
    repeat_customers = int(customers["repeat_customer_flag"].sum())
    churned_customers = int(
        customers.loc[customers["total_orders"].gt(0), "churn_flag"].sum()
    )

    rows = [
        ["Total Orders", total_orders, "Whole number"],
        ["Delivered Orders", delivered_orders, "Whole number"],
        ["Cancelled Orders", cancelled_orders, "Whole number"],
        ["Refunded Orders", refunded_orders, "Whole number"],
        [
            "Cancellation Rate",
            cancelled_orders / total_orders if total_orders else 0,
            "Percentage",
        ],
        [
            "Refund Rate",
            refunded_orders / total_orders if total_orders else 0,
            "Percentage",
        ],
        ["Recognized Revenue", round(recognized_revenue, 2), "Currency"],
        [
            "Average Order Value",
            round(recognized_revenue / delivered_orders, 2)
            if delivered_orders
            else 0,
            "Currency",
        ],
        ["Coupon Orders", int(orders["coupon_used_flag"].sum()), "Whole number"],
        ["Coupon Usage Rate", float(orders["coupon_used_flag"].mean()), "Percentage"],
        ["Ordering Customers", ordering_customers, "Whole number"],
        ["Delivered Customers", delivered_customers, "Whole number"],
        ["Repeat Customers", repeat_customers, "Whole number"],
        [
            "Repeat Customer Rate",
            repeat_customers / delivered_customers if delivered_customers else 0,
            "Percentage",
        ],
        ["Churned Customers", churned_customers, "Whole number"],
        [
            "Churn Rate",
            churned_customers / ordering_customers if ordering_customers else 0,
            "Percentage",
        ],
        ["Revenue at Risk", round(float(customers["revenue_at_risk"].sum()), 2), "Currency"],
        [
            "High-Value Churned Customers",
            int(customers["high_value_churned_flag"].sum()),
            "Whole number",
        ],
    ]

    return pd.DataFrame(rows, columns=["kpi_name", "value", "display_format"])


def write_outputs(
    customers: pd.DataFrame,
    restaurants: pd.DataFrame,
    orders: pd.DataFrame,
    date_dimension: pd.DataFrame,
    baseline_kpis: pd.DataFrame,
    metadata: dict[str, Any],
) -> None:
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    customers.to_csv(
        PROCESSED_DIR / "customers_clean.csv",
        index=False,
        encoding="utf-8-sig",
        date_format="%Y-%m-%d %H:%M:%S",
    )
    restaurants.to_csv(
        PROCESSED_DIR / "restaurants_clean.csv",
        index=False,
        encoding="utf-8-sig",
    )
    orders.to_csv(
        PROCESSED_DIR / "orders_clean.csv",
        index=False,
        encoding="utf-8-sig",
        date_format="%Y-%m-%d %H:%M:%S",
    )
    date_dimension.to_csv(
        PROCESSED_DIR / "date_dimension.csv",
        index=False,
        encoding="utf-8-sig",
        date_format="%Y-%m-%d",
    )
    baseline_kpis.to_csv(
        OUTPUT_DIR / "baseline_kpis.csv",
        index=False,
        encoding="utf-8-sig",
    )

    summary = pd.DataFrame(
        [
            ["Processed customer rows", len(customers)],
            ["Processed restaurant rows", len(restaurants)],
            ["Processed order rows", len(orders)],
            ["Date dimension rows", len(date_dimension)],
            ["Unknown customer orders", metadata["unknown_customer_order_count"]],
            ["Orders before signup", metadata["orders_before_signup"]],
            ["Active customers", int(customers["activity_status"].eq("Active").sum())],
            ["Churned customers", int(customers["churn_flag"].sum())],
            [
                "High-value churned customers",
                int(customers["high_value_churned_flag"].sum()),
            ],
        ],
        columns=["metric", "value"],
    )
    summary.to_csv(
        OUTPUT_DIR / "cleaning_summary.csv",
        index=False,
        encoding="utf-8-sig",
    )

    with (OUTPUT_DIR / "cleaning_metadata.json").open(
        "w", encoding="utf-8"
    ) as file:
        json.dump(metadata, file, indent=2)

    report_lines = [
        "ZOMATO PHASE 3 CLEANING REPORT",
        "=" * 72,
        "",
        f"Source workbook: {metadata['source_workbook']}",
        f"Source rows: {metadata['source_customer_rows']:,} customers, "
        f"{metadata['source_restaurant_rows']:,} restaurants, "
        f"{metadata['source_order_rows']:,} orders",
        f"Processed rows: {len(customers):,} customers, "
        f"{len(restaurants):,} restaurants, {len(orders):,} orders",
        f"Unknown customer orders retained: {metadata['unknown_customer_order_count']:,}",
        f"Orders before signup flagged: {metadata['orders_before_signup']:,}",
        f"Analysis timestamp: {metadata['analysis_timestamp']}",
        f"Churn threshold date: {metadata['churn_threshold_date']}",
        f"High-value revenue threshold: {metadata['high_value_revenue_threshold']:,.2f}",
        "",
        "Created files:",
        "- data/processed/customers_clean.csv",
        "- data/processed/restaurants_clean.csv",
        "- data/processed/orders_clean.csv",
        "- data/processed/date_dimension.csv",
        "- outputs/cleaning/baseline_kpis.csv",
        "- outputs/cleaning/cleaning_summary.csv",
        "- outputs/cleaning/cleaning_metadata.json",
        "",
        "Next command:",
        "python scripts/03_validate_processed_data.py",
    ]
    (OUTPUT_DIR / "cleaning_report.txt").write_text(
        "\n".join(report_lines), encoding="utf-8"
    )


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Create cleaned, feature-engineered Zomato tables."
    )
    parser.add_argument(
        "--input",
        type=str,
        default=None,
        help="Optional exact path to the input .xlsx workbook.",
    )
    args = parser.parse_args()

    rules = load_rules()
    workbook_path = find_input_workbook(args.input)

    print("=" * 72)
    print("ZOMATO PHASE 3: DATA CLEANING AND FEATURE ENGINEERING")
    print("=" * 72)
    print(f"Input workbook: {workbook_path}")

    raw_customers, raw_restaurants, raw_orders = load_source_tables(workbook_path)
    print(
        f"Raw rows: {len(raw_customers):,} customers, "
        f"{len(raw_restaurants):,} restaurants, {len(raw_orders):,} orders"
    )

    customers = prepare_customers(raw_customers)
    restaurants = prepare_restaurants(raw_restaurants)
    orders, order_metadata = prepare_orders(
        raw_orders, customers, restaurants, rules
    )

    customers = add_unknown_customer(
        customers,
        rules,
        order_metadata["unknown_customer_order_count"],
    )
    customers, customer_metadata = build_customer_features(
        customers, orders, rules
    )
    date_dimension = create_date_dimension(orders)
    baseline_kpis = create_baseline_kpis(orders, customers)

    metadata = {
        "source_workbook": str(workbook_path),
        "source_customer_rows": len(raw_customers),
        "source_restaurant_rows": len(raw_restaurants),
        "source_order_rows": len(raw_orders),
        "processed_customer_rows": len(customers),
        "processed_restaurant_rows": len(restaurants),
        "processed_order_rows": len(orders),
        "date_dimension_rows": len(date_dimension),
        **order_metadata,
        **customer_metadata,
    }

    write_outputs(
        customers,
        restaurants,
        orders,
        date_dimension,
        baseline_kpis,
        metadata,
    )

    print(
        f"Mapped {metadata['unknown_customer_order_count']:,} unmatched orders "
        f"to {rules['unknown_customer']['customer_id']}."
    )
    print(f"Flagged {metadata['orders_before_signup']:,} orders before signup.")
    print("\nCreated Power BI-ready files:")
    print("- data/processed/customers_clean.csv")
    print("- data/processed/restaurants_clean.csv")
    print("- data/processed/orders_clean.csv")
    print("- data/processed/date_dimension.csv")
    print("\nPHASE 3 CLEANING STATUS: COMPLETE")
    print("Run validation next:")
    print("python scripts/03_validate_processed_data.py")


if __name__ == "__main__":
    main()
