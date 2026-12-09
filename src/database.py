
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "tiffintrail.db"
SCHEMA_PATH = BASE_DIR / "database" / "schema.sql"


def get_connection(db_path=DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def initialize_database():
    conn = get_connection()
    try:
        schema = SCHEMA_PATH.read_text()
        conn.executescript(schema)
        conn.commit()
    finally:
        conn.close()


if __name__ == "__main__":
    initialize_database()
    print("TiffinTrail database initialized successfully!")
