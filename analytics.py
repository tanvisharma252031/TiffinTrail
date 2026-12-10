
import sqlite3

def run_analytics():
    conn = sqlite3.connect("database/tiffintrail.db")

    try:
        # 1. Repeat Customer Analysis
        result = conn.execute("""
            SELECT COUNT(*),
                   SUM(CASE WHEN order_count > 1 THEN 1 ELSE 0 END)
            FROM (
                SELECT customer_id, COUNT(*) AS order_count
                FROM Orders
                GROUP BY customer_id
            )
        """).fetchone()

        total, repeat = result
        rate = (repeat / total * 100) if total else 0

        print("\n========== REPEAT CUSTOMER ANALYSIS ==========")
        print("Customers who placed orders:", total)
        print("Repeat customers:", repeat)
        print(f"Repeat customer rate: {rate:.2f}%")

        # 2. Top 10 Customers by Lifetime Spend
        print("\n========== TOP 10 CUSTOMERS BY LIFETIME SPEND ==========")

        rows = conn.execute("""
            SELECT c.customer_id, c.name,
                   COUNT(o.order_id) AS total_orders,
                   ROUND(SUM(o.total_amount), 2) AS lifetime_spend
            FROM Customer c
            JOIN Orders o ON c.customer_id = o.customer_id
            GROUP BY c.customer_id, c.name
            ORDER BY lifetime_spend DESC
            LIMIT 10
        """).fetchall()

        print(f"{'Customer ID':<12} {'Name':<22} {'Orders':<10} {'Spend (₹)'}")
        print("-" * 60)

        for row in rows:
            print(f"{row[0]:<12} {row[1]:<22} {row[2]:<10} {row[3]}")

    finally:
        conn.close()


if __name__ == "__main__":
    run_analytics()
