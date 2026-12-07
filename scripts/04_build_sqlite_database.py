from __future__ import annotations

import csv
import sqlite3
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
DATABASE_DIR = PROJECT_ROOT / "database"
SQL_DIR = PROJECT_ROOT / "sql"
OUTPUT_DIR = PROJECT_ROOT / "outputs" / "sql"

DATABASE_PATH = DATABASE_DIR / "zomato_analytics.db"

FILES = {
    "dim_customers": PROCESSED_DIR / "customers_clean.csv",
    "dim_restaurants": PROCESSED_DIR / "restaurants_clean.csv",
    "dim_date": PROCESSED_DIR / "date_dimension.csv",
    "fact_orders": PROCESSED_DIR / "orders_clean.csv",
}

EXPECTED_COLUMNS = {
    "dim_customers": [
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
    ],
    "dim_restaurants": [
        "restaurant_id",
        "restaurant_name",
        "cuisine",
        "city",
        "rating",
        "rating_band",
    ],
    "dim_date": [
        "date",
        "year",
        "quarter",
        "month_number",
        "month_name",
        "year_month",
        "year_month_sort",
        "week_number",
        "day_of_month",
        "day_name",
        "day_number",
        "weekend_flag",
        "day_type",
    ],
    "fact_orders": [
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
    ],
}


def require_files() -> None:
    missing = [str(path) for path in FILES.values() if not path.exists()]
    if missing:
        raise FileNotFoundError(
            "Processed CSV files are missing:\n- "
            + "\n- ".join(missing)
            + "\nRun Phase 3 before building the SQL database."
        )

    for sql_file in ["01_schema.sql", "02_views.sql"]:
        path = SQL_DIR / sql_file
        if not path.exists():
            raise FileNotFoundError(f"Missing SQL file: {path}")


def normalize_date_column(frame: pd.DataFrame, column: str) -> None:
    parsed = pd.to_datetime(frame[column], errors="raise")
    frame[column] = parsed.dt.strftime("%Y-%m-%d")


def read_and_prepare_csv(table_name: str, path: Path) -> pd.DataFrame:
    frame = pd.read_csv(path, low_memory=False)

    expected = EXPECTED_COLUMNS[table_name]
    actual = list(frame.columns)

    missing = [column for column in expected if column not in actual]
    extra = [column for column in actual if column not in expected]

    if missing or extra:
        message = [f"Column mismatch for {table_name}."]
        if missing:
            message.append(f"Missing columns: {missing}")
        if extra:
            message.append(f"Unexpected columns: {extra}")
        raise ValueError("\n".join(message))

    frame = frame[expected].copy()

    if table_name == "dim_date":
        normalize_date_column(frame, "date")
    elif table_name == "fact_orders":
        normalize_date_column(frame, "order_date")

    # SQLite expects Python None rather than pandas NA values.
    return frame.astype(object).where(pd.notna(frame), None)


def execute_sql_file(connection: sqlite3.Connection, path: Path) -> None:
    connection.executescript(path.read_text(encoding="utf-8"))


def insert_dataframe(
    connection: sqlite3.Connection,
    table_name: str,
    dataframe: pd.DataFrame,
) -> None:
    print(
        f"Loading {table_name}: "
        f"{len(dataframe):,} rows, "
        f"{len(dataframe.columns)} columns"
    )

    # method=None uses sqlite3 executemany rather than one giant multi-row SQL
    # statement, avoiding SQLite's bound-variable limit.
    dataframe.to_sql(
        table_name,
        connection,
        if_exists="append",
        index=False,
        chunksize=1000,
        method=None,
    )


def validate_database(
    connection: sqlite3.Connection,
    expected_rows: dict[str, int],
) -> list[tuple[str, bool, str]]:
    checks: list[tuple[str, bool, str]] = []

    for table, expected_count in expected_rows.items():
        actual_count = connection.execute(
            f'SELECT COUNT(*) FROM "{table}"'
        ).fetchone()[0]
        checks.append(
            (
                f"{table} row count",
                actual_count == expected_count,
                f"{actual_count:,} rows; expected {expected_count:,}",
            )
        )

    integrity_result = connection.execute(
        "PRAGMA integrity_check;"
    ).fetchone()[0]
    checks.append(
        (
            "SQLite integrity check",
            integrity_result == "ok",
            integrity_result,
        )
    )

    foreign_key_issues = connection.execute(
        "PRAGMA foreign_key_check;"
    ).fetchall()
    checks.append(
        (
            "Foreign-key validation",
            len(foreign_key_issues) == 0,
            f"{len(foreign_key_issues):,} violations",
        )
    )

    duplicate_orders = connection.execute(
        """
        SELECT COUNT(*) - COUNT(DISTINCT order_id)
        FROM fact_orders;
        """
    ).fetchone()[0]
    checks.append(
        (
            "Unique order IDs",
            duplicate_orders == 0,
            f"{duplicate_orders:,} duplicate order IDs",
        )
    )

    recognized_revenue = connection.execute(
        """
        SELECT ROUND(SUM(recognized_revenue), 2)
        FROM fact_orders;
        """
    ).fetchone()[0]
    checks.append(
        (
            "Recognized revenue calculated",
            recognized_revenue is not None and recognized_revenue >= 0,
            f"INR {recognized_revenue:,.2f}",
        )
    )

    view_count = connection.execute(
        """
        SELECT COUNT(*)
        FROM sqlite_master
        WHERE type = 'view'
          AND name IN (
              'vw_order_details',
              'vw_customer_metrics',
              'vw_restaurant_metrics'
          );
        """
    ).fetchone()[0]
    checks.append(
        (
            "Analytical views created",
            view_count == 3,
            f"{view_count} of 3 views found",
        )
    )

    return checks


def save_validation_report(
    checks: list[tuple[str, bool, str]],
) -> None:
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    report_path = OUTPUT_DIR / "database_validation.csv"

    with report_path.open(
        "w",
        newline="",
        encoding="utf-8-sig",
    ) as file:
        writer = csv.writer(file)
        writer.writerow(["check", "passed", "details"])
        writer.writerows(checks)


def remove_incomplete_database() -> None:
    if DATABASE_PATH.exists():
        try:
            DATABASE_PATH.unlink()
        except PermissionError as error:
            raise PermissionError(
                f"Cannot replace {DATABASE_PATH}. Close SQLite Viewer, "
                "DB Browser for SQLite, Power BI, or any program using the "
                "database, then run the command again."
            ) from error

    for suffix in ["-wal", "-shm", "-journal"]:
        sidecar = Path(str(DATABASE_PATH) + suffix)
        if sidecar.exists():
            try:
                sidecar.unlink()
            except PermissionError:
                pass


def main() -> None:
    require_files()
    DATABASE_DIR.mkdir(parents=True, exist_ok=True)
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    remove_incomplete_database()

    print("=" * 72)
    print("ZOMATO PHASE 4: BUILD SQL DATABASE")
    print("=" * 72)

    frames = {
        table_name: read_and_prepare_csv(table_name, csv_path)
        for table_name, csv_path in FILES.items()
    }
    expected_rows = {
        table_name: len(frame)
        for table_name, frame in frames.items()
    }

    connection: sqlite3.Connection | None = None

    try:
        connection = sqlite3.connect(DATABASE_PATH)
        connection.execute("PRAGMA foreign_keys = ON;")
        connection.execute("PRAGMA journal_mode = DELETE;")
        connection.execute("PRAGMA synchronous = NORMAL;")

        execute_sql_file(connection, SQL_DIR / "01_schema.sql")

        insert_dataframe(connection, "dim_customers", frames["dim_customers"])
        insert_dataframe(connection, "dim_restaurants", frames["dim_restaurants"])
        insert_dataframe(connection, "dim_date", frames["dim_date"])
        insert_dataframe(connection, "fact_orders", frames["fact_orders"])

        execute_sql_file(connection, SQL_DIR / "02_views.sql")
        connection.commit()

        checks = validate_database(connection, expected_rows)

    except Exception:
        if connection is not None:
            connection.rollback()
        raise

    finally:
        if connection is not None:
            connection.close()

    save_validation_report(checks)

    print("\nDatabase validation:")
    for check, passed, details in checks:
        status = "PASS" if passed else "FAIL"
        print(f"[{status}] {check}: {details}")

    failures = [check for check in checks if not check[1]]
    if failures:
        print("\nPHASE 4 DATABASE STATUS: FAILED")
        raise SystemExit(1)

    print(f"\nDatabase created: {DATABASE_PATH}")
    print("PHASE 4 DATABASE STATUS: COMPLETE")
    print("\nRun next:")
    print("python scripts/04_run_sql_analysis.py")


if __name__ == "__main__":
    main()
