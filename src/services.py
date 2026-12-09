
from src.database import get_connection


class TiffinTrailService:

    def add_customer(self, name, phone, email=None):
        with get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO Customer(name, phone, email)
                   VALUES (?, ?, ?)""",
                (name, phone, email)
            )
            return cur.lastrowid

    def add_restaurant(self, name, location):
        with get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO Restaurant(name, location)
                   VALUES (?, ?)""",
                (name, location)
            )
            return cur.lastrowid

    def add_partner(self, name, phone):
        with get_connection() as conn:
            cur = conn.execute(
                """INSERT INTO DeliveryPartner(name, phone)
                   VALUES (?, ?)""",
                (name, phone)
            )
            return cur.lastrowid

    def view_records(self, table):
        allowed = {
            "Customer", "Restaurant",
            "DeliveryPartner", "Orders", "OrderItem"
        }
        if table not in allowed:
            raise ValueError("Invalid table name")

        with get_connection() as conn:
            return conn.execute(
                f"SELECT * FROM {table}"
            ).fetchall()

    def update_customer(self, customer_id, name, phone):
        with get_connection() as conn:
            cur = conn.execute(
                """UPDATE Customer
                   SET name=?, phone=?
                   WHERE customer_id=?""",
                (name, phone, customer_id)
            )
            return cur.rowcount

    def delete_customer(self, customer_id):
        with get_connection() as conn:
            cur = conn.execute(
                "DELETE FROM Customer WHERE customer_id=?",
                (customer_id,)
            )
            return cur.rowcount

    def delete_restaurant(self, restaurant_id):
        with get_connection() as conn:
            cur = conn.execute(
                "DELETE FROM Restaurant WHERE restaurant_id=?",
                (restaurant_id,)
            )
            return cur.rowcount

    def place_order(self, customer_id, restaurant_id, items,
                    order_date, partner_id=None):

        if not items:
            raise ValueError("Order must contain at least one item")

        total = 0

        for item in items:
            if (item["quantity"] <= 0 or
                    item["unit_price"] < 0):
                raise ValueError("Invalid item quantity or price")

            total += item["quantity"] * item["unit_price"]

        conn = get_connection()

        try:
            conn.execute("BEGIN")

            cur = conn.execute(
                """INSERT INTO Orders
                   (customer_id, restaurant_id, partner_id,
                    order_date, total_amount)
                   VALUES (?, ?, ?, ?, ?)""",
                (customer_id, restaurant_id, partner_id,
                 order_date, total)
            )

            order_id = cur.lastrowid

            for item in items:
                conn.execute(
                    """INSERT INTO OrderItem
                       (order_id, item_name, quantity, unit_price)
                       VALUES (?, ?, ?, ?)""",
                    (order_id, item["item_name"],
                     item["quantity"], item["unit_price"])
                )

            points = int(total // 100)

            conn.execute(
                """UPDATE Customer
                   SET loyalty_points = loyalty_points + ?
                   WHERE customer_id = ?""",
                (points, customer_id)
            )

            conn.commit()
            return order_id

        except Exception:
            conn.rollback()
            raise

        finally:
            conn.close()
