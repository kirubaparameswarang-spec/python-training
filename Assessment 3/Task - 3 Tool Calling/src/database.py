
import sqlite3
from pathlib import Path

DB_NAME = Path(__file__).resolve().parent.parent / "data" / "orders.db"


def initialize_database():
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS orders (
            order_id INTEGER PRIMARY KEY,
            customer_id INTEGER NOT NULL,
            product TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    cursor.executemany("""
    INSERT INTO orders
    (order_id, customer_id, product, status)
    VALUES (?, ?, ?, ?)
    ON CONFLICT(order_id) DO UPDATE SET
        customer_id = excluded.customer_id,
        product = excluded.product,
        status = excluded.status
    """, [
        (1042, 2, "Laptop", "Out for delivery"),
        (1043, 2, "Mobile Phone", "Shipped"),
        (1044, 3, "Headphones", "Processing")
    ])

    connection.commit()
    connection.close()


def get_order_from_db(order_id: int):
    connection = sqlite3.connect(DB_NAME)
    cursor = connection.cursor()

    cursor.execute("""
        SELECT order_id, customer_id, product, status
        FROM orders
        WHERE order_id = ?
    """, (order_id,))

    result = cursor.fetchone()
    connection.close()

    if result is None:
        return None

    return {
        "order_id": result[0],
        "customer_id": result[1],
        "product": result[2],
        "status": result[3]
    }
