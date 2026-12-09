
import sqlite3
import requests
import pandas as pd
import os

from pathlib import Path
from datetime import date, timedelta
from dotenv import load_dotenv

from src.logger import logger

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "tiffintrail.db"

load_dotenv(BASE_DIR / ".env")

LAT = float(os.getenv("OPEN_METEO_LATITUDE", "12.9716"))
LON = float(os.getenv("OPEN_METEO_LONGITUDE", "77.5946"))
TIMEZONE = os.getenv("WEATHER_TIMEZONE", "Asia/Kolkata")


def fetch_weather(url, params):
    response = requests.get(
        url,
        params=params,
        timeout=30
    )
    response.raise_for_status()

    data = response.json()
    hourly = data["hourly"]

    return pd.DataFrame({
        "weather_time": hourly["time"],
        "temperature": hourly["temperature_2m"],
        "precipitation": hourly["precipitation"],
        "weather_code": hourly["weather_code"]
    })


def run_weather_etl():
    conn = sqlite3.connect(DB_PATH)

    try:
        logger.info("Weather ETL started")

        orders = pd.read_sql_query(
            "SELECT order_id, order_date FROM Orders",
            conn
        )

        if orders.empty:
            logger.warning("No orders found")
            return

        orders["order_date"] = pd.to_datetime(
            orders["order_date"],
            format="mixed",
            errors="coerce"
        )

        orders = orders.dropna(
            subset=["order_date"]
        ).copy()

        if orders.empty:
            logger.warning("No valid order dates found")
            return

        orders["weather_time"] = (
            orders["order_date"]
            .dt.floor("h")
            .dt.strftime("%Y-%m-%dT%H:00")
        )

        start = orders["order_date"].min().date()
        end = orders["order_date"].max().date()

        weather_frames = []

        # HISTORICAL WEATHER
        archive_end = min(
            end,
            date.today() - timedelta(days=6)
        )

        if start <= archive_end:
            logger.info("Fetching historical weather")

            historical = fetch_weather(
                "https://archive-api.open-meteo.com/v1/archive",
                {
                    "latitude": LAT,
                    "longitude": LON,
                    "start_date": start.isoformat(),
                    "end_date": archive_end.isoformat(),
                    "hourly": (
                        "temperature_2m,precipitation,weather_code"
                    ),
                    "timezone": TIMEZONE
                }
            )

            weather_frames.append(historical)

        # RECENT WEATHER
        if end >= date.today() - timedelta(days=5):
            logger.info("Fetching recent weather")

            recent = fetch_weather(
                "https://api.open-meteo.com/v1/forecast",
                {
                    "latitude": LAT,
                    "longitude": LON,
                    "past_days": 5,
                    "forecast_days": 1,
                    "hourly": (
                        "temperature_2m,precipitation,weather_code"
                    ),
                    "timezone": TIMEZONE
                }
            )

            weather_frames.append(recent)

        if not weather_frames:
            logger.warning("No weather data available")
            return

        weather = pd.concat(
            weather_frames,
            ignore_index=True
        )

        weather = weather.drop_duplicates(
            subset=["weather_time"],
            keep="last"
        )

        # MERGE
        merged = orders.merge(
            weather,
            on="weather_time",
            how="left"
        )

        records = []

        for row in merged.itertuples(index=False):
            records.append((
                int(row.order_id),
                None if pd.isna(row.temperature)
                else float(row.temperature),
                None if pd.isna(row.precipitation)
                else float(row.precipitation),
                None if pd.isna(row.weather_code)
                else int(row.weather_code)
            ))

        # LOAD
        conn.executemany("""
            INSERT INTO Weather
            (order_id, temperature, precipitation, weather_code)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(order_id) DO UPDATE SET
                temperature=excluded.temperature,
                precipitation=excluded.precipitation,
                weather_code=excluded.weather_code
        """, records)

        conn.commit()

        matched = merged["temperature"].notna().sum()

        logger.info("Weather ETL completed successfully")
        logger.info("Orders processed: %s", len(merged))
        logger.info("Weather matches: %s", matched)
        logger.info(
            "Missing weather records: %s",
            len(merged) - matched
        )

        print("\nWeather integration completed!")
        print("Orders processed:", len(merged))
        print("Orders with weather data:", matched)
        print(
            "Orders without weather data:",
            len(merged) - matched
        )

        print("\nWeather sample:")
        print(merged.head())

    except requests.RequestException:
        conn.rollback()
        logger.exception("Weather API request failed")
        raise

    except Exception:
        conn.rollback()
        logger.exception("Weather ETL failed")
        raise

    finally:
        conn.close()


if __name__ == "__main__":
    run_weather_etl()
