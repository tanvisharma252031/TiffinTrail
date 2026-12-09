
import sqlite3
import pytest
from pathlib import Path


@pytest.fixture
def db():
    conn = sqlite3.connect(":memory:")
    conn.execute("PRAGMA foreign_keys = ON")

    schema_path = (
        Path(__file__).resolve().parent.parent
        / "database" / "schema.sql"
    )

    conn.executescript(schema_path.read_text())

    conn.execute(
        "INSERT INTO Customer(name, phone) VALUES (?, ?)",
        ("Test Customer", "9999999999")
    )

    conn.execute(
        "INSERT INTO Restaurant(name, location) VALUES (?, ?)",
        ("Test Kitchen", "Bengaluru")
    )

    # Finish fixture setup before individual tests
    conn.commit()

    yield conn
    conn.close()


def test_customer_creation(db):
    result = db.execute(
        "SELECT name FROM Customer"
    ).fetchone()

    assert result[0] == "Test Customer"


def test_order_and_loyalty_transaction(db):
    try:
        db.execute("BEGIN")

        cur = db.execute("""
            INSERT INTO Orders
            (customer_id, restaurant_id, order_date, total_amount)
            VALUES (1, 1, '2026-12-05', 500)
        """)

        order_id = cur.lastrowid

        db.execute("""
            INSERT INTO OrderItem
            (order_id, item_name, quantity, unit_price)
            VALUES (?, ?, ?, ?)
        """, (order_id, "Paneer Biryani", 2, 250))

        db.execute("""
            UPDATE Customer
            SET loyalty_points = loyalty_points + 5
            WHERE customer_id = 1
        """)

        db.commit()

    except Exception:
        db.rollback()
        raise

    points = db.execute(
        "SELECT loyalty_points FROM Customer WHERE customer_id=1"
    ).fetchone()[0]

    assert points == 5


def test_transaction_rollback(db):
    db.execute("BEGIN")

    with pytest.raises(sqlite3.IntegrityError):
        db.execute("""
            INSERT INTO Orders
            (customer_id, restaurant_id, order_date, total_amount)
            VALUES (999, 1, '2026-12-05', 500)
        """)

    db.rollback()

    count = db.execute(
        "SELECT COUNT(*) FROM Orders"
    ).fetchone()[0]

    assert count == 0


def test_duplicate_phone_rejected(db):
    with pytest.raises(sqlite3.IntegrityError):
        db.execute(
            "INSERT INTO Customer(name, phone) VALUES (?, ?)",
            ("Another Customer", "9999999999")
        )
