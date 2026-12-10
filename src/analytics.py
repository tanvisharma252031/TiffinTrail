
import sqlite3
import pandas as pd
from pathlib import Path

DB_PATH = (
    Path(__file__).resolve().parent.parent
    / "database"
    / "tiffintrail.db"
)


def run_analytics():
    conn = sqlite3.connect(DB_PATH)

    try:
        # VIEW 1: Repeat customer rate
        conn.execute("DROP VIEW IF EXISTS RepeatCustomerAnalysis")

        conn.execute("""
            CREATE VIEW RepeatCustomerAnalysis AS
            WITH CustomerOrders AS (
                SELECT customer_id, COUNT(*) AS order_count
                FROM Orders
                GROUP BY customer_id
            )
            SELECT
                COUNT(*) AS total_customers,
                SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END)
                    AS repeat_customers,
                ROUND(
                    100.0 * SUM(
                        CASE WHEN order_count > 1 THEN 1 ELSE 0 END
                    ) / COUNT(*), 2
                ) AS repeat_rate
            FROM CustomerOrders
        """)

        print("\n--- REPEAT CUSTOMER ANALYSIS ---")
        print(pd.read_sql_query(
            "SELECT * FROM RepeatCustomerAnalysis", conn
        ))

        # VIEW 2: Top 10 customers by lifetime spend
        conn.execute("DROP VIEW IF EXISTS TopCustomers")

        conn.execute("""
            CREATE VIEW TopCustomers AS
            SELECT
                c.customer_id,
                c.name,
                COUNT(o.order_id) AS total_orders,
                ROUND(SUM(o.total_amount), 2) AS lifetime_spend,
                RANK() OVER (
                    ORDER BY SUM(o.total_amount) DESC
                ) AS customer_rank
            FROM Customer c
            JOIN Orders o
                ON c.customer_id = o.customer_id
            GROUP BY c.customer_id, c.name
        """)

        print("\n--- TOP 10 CUSTOMERS ---")
        print(pd.read_sql_query("""
            SELECT *
            FROM TopCustomers
            WHERE customer_rank <= 10
            ORDER BY customer_rank
        """, conn))

        # RESTAURANT-WISE SALES
        print("\n--- RESTAURANT SALES ---")
        print(pd.read_sql_query("""
            SELECT
                r.name,
                SUM(o.total_amount) AS total_sales
            FROM Restaurant r
            JOIN Orders o
                ON r.restaurant_id = o.restaurant_id
            GROUP BY r.restaurant_id
            ORDER BY total_sales DESC
        """, conn))

        # WINDOW FUNCTION: Running sales total
        print("\n--- RUNNING SALES TOTAL ---")
        print(pd.read_sql_query("""
            SELECT
                order_id,
                order_date,
                total_amount,
                SUM(total_amount) OVER (
                    ORDER BY order_date, order_id
                ) AS running_total
            FROM Orders
            LIMIT 10
        """, conn))

        # INDEX PERFORMANCE
        print("\n--- QUERY PLAN BEFORE INDEX ---")

        conn.execute("DROP INDEX IF EXISTS idx_orders_customer")

        before = conn.execute("""
            EXPLAIN QUERY PLAN
            SELECT * FROM Orders WHERE customer_id = 1
        """).fetchall()

        for row in before:
            print(row)

        conn.execute("""
            CREATE INDEX idx_orders_customer
            ON Orders(customer_id)
        """)

        print("\n--- QUERY PLAN AFTER INDEX ---")

        after = conn.execute("""
            EXPLAIN QUERY PLAN
            SELECT * FROM Orders WHERE customer_id = 1
        """).fetchall()

        for row in after:
            print(row)

        # PANDAS CROSS-CHECK
        print("\n--- PANDAS VERIFICATION ---")

        orders = pd.read_sql_query(
            "SELECT customer_id, total_amount FROM Orders", conn
        )

        customer_counts = orders.groupby("customer_id").size()

        repeat_rate = (
            (customer_counts > 1).sum()
            / len(customer_counts) * 100
        )

        customer_spend = (
            orders.groupby("customer_id")["total_amount"]
            .sum()
            .sort_values(ascending=False)
            .head(10)
        )

        print("Repeat customer rate:", round(repeat_rate, 2), "%")
        print("\nTop 10 customer spending:")
        print(customer_spend)

        # WEATHER IMPACT ON DELIVERY DELAYS
        print("\n--- WEATHER IMPACT ON DELIVERY DELAYS ---")

        weather_analysis = pd.read_sql_query("""
            SELECT
                CASE
                    WHEN w.precipitation > 0 THEN 'Rain'
                    ELSE 'No Rain'
                END AS weather_condition,
                COUNT(*) AS total_orders,
                ROUND(AVG(a.delay_minutes), 2)
                    AS average_delay_minutes,
                SUM(
                    CASE
                        WHEN a.delay_minutes > 0 THEN 1
                        ELSE 0
                    END
                ) AS delayed_orders
            FROM OrderAnalytics a
            JOIN Weather w
                ON a.order_id = w.order_id
            GROUP BY weather_condition
            ORDER BY weather_condition
        """, conn)

        print(weather_analysis)

    finally:
        conn.close()


if __name__ == "__main__":
    run_analytics()
