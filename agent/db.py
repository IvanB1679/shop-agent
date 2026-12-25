import sqlite3
from pathlib import Path

DB_FILE = Path(__file__).resolve().parent.parent / "shop.db"


def get_connection():
    connection = sqlite3.connect(DB_FILE)
    connection.row_factory = sqlite3.Row
    return connection


def get_customer_orders(email: str):

    email = email.strip().lower()

    if not email:
        return []

    with get_connection() as connection:
        rows = connection.execute("""
            SELECT
                orders.id AS order_id,
                courses.title AS course_title,
                orders.amount,
                orders.status,
                orders.created_at,
                orders.progress_pct,
                courses.start_date
            FROM orders
            JOIN customers ON orders.customer_id = customers.id
            JOIN courses ON orders.course_id = courses.id
            WHERE LOWER(customers.email) = ?
            ORDER BY orders.created_at DESC
        """, (email,)).fetchall()

    return [dict(row) for row in rows]


def get_order_by_id(email: str, order_id: str):

    email = email.strip().lower()
    order_id = order_id.strip()

    if not email or not order_id:
        return None

    with get_connection() as connection:
        row = connection.execute("""
            SELECT
                orders.id AS order_id,
                courses.title AS course_title,
                orders.amount,
                orders.status,
                orders.created_at,
                orders.progress_pct,
                courses.start_date
            FROM orders
            JOIN customers ON orders.customer_id = customers.id
            JOIN courses ON orders.course_id = courses.id
            WHERE LOWER(customers.email) = ?
              AND orders.id = ?
        """, (email, order_id)).fetchone()

    return dict(row) if row else None