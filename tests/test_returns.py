import shutil
import sqlite3

import pytest

import agent.db as db
from agent.business import execute_refund


@pytest.fixture
def test_db(tmp_path, monkeypatch):
    source = db.DB_FILE
    test_database = tmp_path / "test_shop.db"

    shutil.copy2(source, test_database)
    monkeypatch.setattr(db, "DB_FILE", test_database)

    return test_database


def find_eligible_order(database):
    with sqlite3.connect(database) as connection:
        return connection.execute("""
            SELECT customers.email, orders.id
            FROM orders
            JOIN customers ON orders.customer_id = customers.id
            JOIN courses ON orders.course_id = courses.id
            WHERE orders.status = 'paid'
              AND NOT EXISTS (
                  SELECT 1 FROM refunds
                  WHERE refunds.order_id = orders.id
              )
              AND (
                  courses.start_date > '2026-12-15'
                  OR (
                      orders.created_at >= '2026-12-01'
                      AND orders.progress_pct < 30
                  )
              )
            LIMIT 1
        """).fetchone()


def test_refund_success(test_db):
    order = find_eligible_order(test_db)

    if not order:
        pytest.skip("В базе нет подходящего заказа для возврата.")

    email, order_id = order

    result = execute_refund(email, order_id)

    assert result["success"] is True

    with sqlite3.connect(test_db) as connection:
        status = connection.execute(
            "SELECT status FROM orders WHERE id = ?",
            (order_id,)
        ).fetchone()[0]

        refund = connection.execute(
            "SELECT amount FROM refunds WHERE order_id = ?",
            (order_id,)
        ).fetchone()

    assert status == "refunded"
    assert refund[0] == result["amount"]


def test_cannot_refund_twice(test_db):
    order = find_eligible_order(test_db)

    if not order:
        pytest.skip("В базе нет подходящего заказа для возврата.")

    email, order_id = order

    first = execute_refund(email, order_id)
    second = execute_refund(email, order_id)

    assert first["success"] is True
    assert second["success"] is False


def test_wrong_email_cannot_refund(test_db):
    order = find_eligible_order(test_db)

    if not order:
        pytest.skip("В базе нет подходящего заказа для возврата.")

    _, order_id = order

    result = execute_refund(
        "wrong@example.com",
        order_id
    )

    assert result["success"] is False