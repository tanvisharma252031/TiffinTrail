
import sqlite3
import pandas as pd
from pathlib import Path

from src.logger import logger

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "tiffintrail.db"


def run_etl():
    conn = sqlite3.connect(DB_PATH)

    try:
        logger.info("ETL pipeline started")

        # EXTRACT
        df = pd.read_sql_query("""
            SELECT o.order_id, o.customer_id,
                   o.restaurant_id, r.name AS restaurant_name,
                   o.order_date, o.total_amount,
                   d.delivered_at, d.expected_delivery
            FROM Orders o
            JOIN Restaurant r
                ON o.restaurant_id = r.restaurant_id
            LEFT JOIN Delivery d
                ON o.order_id = d.order_id
        """, conn)

        logger.info("Extracted %s orders", len(df))
        print("Extracted:", len(df), "orders")

        # SIMULATE DATA QUALITY ISSUES
        if not df.empty:
            df = pd.concat(
                [df, df.iloc[[0]]],
                ignore_index=True
            )

            df.loc[df.index[::100], "delivered_at"] = None

            df.loc[df.index[::50], "restaurant_name"] = (
                df.loc[df.index[::50], "restaurant_name"]
                .str.upper()
                .str.strip() + " "
            )

        # TRANSFORM
        before = len(df)

        df = df.drop_duplicates(
            subset=["order_id"],
            keep="first"
        ).copy()

        logger.info(
            "Removed %s duplicate records",
            before - len(df)
        )

        df["restaurant_name"] = (
            df["restaurant_name"].str.strip().str.title()
        )

        df["order_date"] = pd.to_datetime(
            df["order_date"],
            format="mixed",
            errors="coerce"
        )

        df["delivered_at"] = pd.to_datetime(
            df["delivered_at"],
            format="mixed",
            errors="coerce"
        )

        df["expected_delivery"] = pd.to_datetime(
            df["expected_delivery"],
            format="mixed",
            errors="coerce"
        )

        df["delivery_minutes"] = (
            (df["delivered_at"] - df["order_date"])
            .dt.total_seconds() / 60
        )

        df["delay_minutes"] = (
            (df["delivered_at"] - df["expected_delivery"])
            .dt.total_seconds() / 60
        ).clip(lower=0)

        df["delivery_status"] = "ON TIME"

        df.loc[
            df["delay_minutes"] > 0,
            "delivery_status"
        ] = "LATE"

        df.loc[
            df["delivered_at"].isna(),
            "delivery_status"
        ] = "UNKNOWN"

        for column in [
            "order_date", "delivered_at", "expected_delivery"
        ]:
            df[column] = df[column].astype(str)

        # SAVE CLEANED CSV
        output = (
            BASE_DIR / "data" / "processed" / "cleaned_orders.csv"
        )

        output.parent.mkdir(parents=True, exist_ok=True)
        df.to_csv(output, index=False)

        logger.info("Cleaned records: %s", len(df))

        # LOAD
        conn.execute("""
            CREATE TABLE IF NOT EXISTS OrderAnalytics (
                order_id INTEGER PRIMARY KEY,
                customer_id INTEGER,
                restaurant_id INTEGER,
                restaurant_name TEXT,
                order_date TEXT,
                total_amount REAL,
                delivered_at TEXT,
                expected_delivery TEXT,
                delivery_minutes REAL,
                delay_minutes REAL,
                delivery_status TEXT
            )
        """)

        records = df.where(pd.notna(df), None).values.tolist()

        conn.executemany("""
            INSERT INTO OrderAnalytics VALUES (
                ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
            )
            ON CONFLICT(order_id) DO UPDATE SET
                customer_id=excluded.customer_id,
                restaurant_id=excluded.restaurant_id,
                restaurant_name=excluded.restaurant_name,
                order_date=excluded.order_date,
                total_amount=excluded.total_amount,
                delivered_at=excluded.delivered_at,
                expected_delivery=excluded.expected_delivery,
                delivery_minutes=excluded.delivery_minutes,
                delay_minutes=excluded.delay_minutes,
                delivery_status=excluded.delivery_status
        """, records)

        conn.commit()

        logger.info("ETL pipeline completed successfully")
        print("Cleaned records:", len(df))
        print("ETL completed successfully!")

        # GROUPBY ANALYSIS
        print("\nRestaurant-wise sales:")

        print(
            df.groupby("restaurant_name")["total_amount"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )

    except Exception:
        conn.rollback()
        logger.exception("ETL pipeline failed")
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    run_etl()
