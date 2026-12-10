
import sqlite3
import random
from pathlib import Path
from datetime import datetime, timedelta
from faker import Faker

fake = Faker("en_IN")
Faker.seed(42)
random.seed(42)

DB_PATH = Path("database/tiffintrail.db")

food_items = [
    ("Paneer Biryani", 220),
    ("Masala Dosa", 100),
    ("Veg Thali", 180),
    ("Chole Bhature", 150),
    ("Pav Bhaji", 130),
    ("Dal Khichdi", 120),
    ("Veg Fried Rice", 160),
    ("Paneer Tikka", 200),
]

conn = sqlite3.connect(DB_PATH)
conn.execute("PRAGMA foreign_keys = ON")

try:
    # Generate 250 customers
    for i in range(1, 251):
        conn.execute(
            """INSERT OR IGNORE INTO Customer
               (name, phone, email)
               VALUES (?, ?, ?)""",
            (
                fake.name(),
                str(9100000000 + i),
                f"customer{i}@tiffintrail.test"
            )
        )

    # Generate 25 restaurants
    for i in range(1, 26):
        conn.execute(
            """INSERT OR IGNORE INTO Restaurant
               (name, location)
               VALUES (?, ?)""",
            (
                f"Cloud Kitchen {i:02d}",
                fake.city()
            )
        )

    # Generate 30 delivery partners
    for i in range(1, 31):
        conn.execute(
            """INSERT OR IGNORE INTO DeliveryPartner
               (name, phone)
               VALUES (?, ?)""",
            (
                fake.name(),
                str(9200000000 + i)
            )
        )

    customers = [
        row[0] for row in conn.execute(
            """SELECT customer_id FROM Customer
               WHERE email LIKE 'customer%@tiffintrail.test'
               ORDER BY email"""
        )
    ]

    restaurants = [
        row[0] for row in conn.execute(
            """SELECT restaurant_id FROM Restaurant
               WHERE name LIKE 'Cloud Kitchen %'
               ORDER BY name"""
        )
    ]

    partners = [
        row[0] for row in conn.execute(
            """SELECT partner_id FROM DeliveryPartner
               WHERE phone LIKE '92%'
               ORDER BY phone"""
        )
    ]

    # Generate 3,000 orders across 30 days
    for i in range(1, 3001):
        order_id = 10000 + i
        customer_id = random.choice(customers)
        restaurant_id = random.choice(restaurants)
        partner_id = random.choice(partners)

        order_time = datetime(2026, 10, 1) + timedelta(
            days=random.randint(0, 29),
            hours=random.randint(9, 22)
        )

        item_count = random.randint(1, 3)
        selected_items = random.sample(food_items, item_count)

        total = sum(
            price * random.randint(1, 2)
            for _, price in selected_items
        )

        conn.execute(
            """INSERT OR IGNORE INTO Orders
               (order_id, customer_id, restaurant_id,
                partner_id, order_date, total_amount, status)
               VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (
                order_id, customer_id, restaurant_id,
                partner_id, order_time.isoformat(),
                total, "DELIVERED"
            )
        )

        for j, (item_name, price) in enumerate(selected_items):
            quantity = random.randint(1, 2)

            conn.execute(
                """INSERT OR IGNORE INTO OrderItem
                   (item_id, order_id, item_name,
                    quantity, unit_price)
                   VALUES (?, ?, ?, ?, ?)""",
                (
                    order_id * 10 + j,
                    order_id,
                    item_name,
                    quantity,
                    price
                )
            )

        delivered_time = order_time + timedelta(
            minutes=random.randint(20, 75)
        )

        conn.execute(
            """INSERT OR IGNORE INTO Delivery
               (delivery_id, order_id, assigned_at,
                delivered_at, expected_delivery)
               VALUES (?, ?, ?, ?, ?)""",
            (
                20000 + i,
                order_id,
                order_time.isoformat(),
                delivered_time.isoformat(),
                (order_time + timedelta(minutes=40)).isoformat()
            )
        )

    conn.commit()

    print("Synthetic data generated successfully!")

    for table in [
        "Customer", "Restaurant", "DeliveryPartner",
        "Orders", "OrderItem", "Delivery"
    ]:
        count = conn.execute(
            f"SELECT COUNT(*) FROM {table}"
        ).fetchone()[0]
        print(f"{table}: {count} records")

except Exception:
    conn.rollback()
    raise

finally:
    conn.close()
