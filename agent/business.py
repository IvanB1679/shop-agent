from .db import get_connection

BUSINESS_DATE = "2026-12-15"
REFUND_CUTOFF_DATE = "2026-12-01"


def get_authorized_order(email: str, order_id: str):

    email = email.strip().lower()
    order_id = order_id.strip()

    if not email or not order_id:
        return None

    with get_connection() as connection:
        row = connection.execute("""
            SELECT
                orders.id AS order_id,
                orders.amount,
                orders.status,
                orders.created_at,
                orders.progress_pct,
                courses.title AS course_title,
                courses.start_date
            FROM orders
            JOIN customers ON orders.customer_id = customers.id
            JOIN courses ON orders.course_id = courses.id
            WHERE LOWER(customers.email) = ?
              AND orders.id = ?
        """, (email, order_id)).fetchone()

    return dict(row) if row else None


def check_refund_eligibility(email: str, order_id: str):

    order = get_authorized_order(email, order_id)

    if not order:
        return {"eligible": False, "reason": "Заказ не найден."}

    if order["status"] != "paid":
        return {
            "eligible": False,
            "reason": "Заказ не оплачен или уже возвращён."
        }

    with get_connection() as connection:
        refund = connection.execute(
            "SELECT id FROM refunds WHERE order_id = ?",
            (order_id,)
        ).fetchone()

    if refund:
        return {
            "eligible": False,
            "reason": "По этому заказу возврат уже оформлялся."
        }

    if order["start_date"] > BUSINESS_DATE:
        return {
            "eligible": True,
            "amount": order["amount"],
            "reason": "Курс ещё не начался."
        }

    if (
        order["created_at"][:10] >= REFUND_CUTOFF_DATE
        and order["progress_pct"] < 30
    ):
        return {
            "eligible": True,
            "amount": order["amount"],
            "reason": "Курс начался, но заказ соответствует условиям возврата."
        }

    return {
        "eligible": False,
        "reason": "Заказ не соответствует условиям возврата."
    }


def check_certificate_eligibility(email: str, order_id: str):

    order = get_authorized_order(email, order_id)

    if not order:
        return {"eligible": False, "reason": "Заказ не найден."}

    with get_connection() as connection:
        certificate = connection.execute(
            "SELECT created_at FROM certificates WHERE order_id = ?",
            (order_id,)
        ).fetchone()

    if certificate:
        return {
            "eligible": False,
            "already_issued": True,
            "created_at": certificate["created_at"],
            "reason": "Сертификат по этому заказу уже выдан."
        }

    if order["status"] != "paid":
        return {
            "eligible": False,
            "reason": "Сертификат доступен только по оплаченному заказу."
        }

    if order["progress_pct"] < 80:
        return {
            "eligible": False,
            "reason": "Для получения сертификата нужно пройти не менее 80% курса."
        }

    return {
        "eligible": True,
        "reason": "Условия для получения сертификата выполнены."
    }

def execute_refund(email: str, order_id: str):

    email = email.strip().lower()
    order_id = order_id.strip()

    if not email or not order_id:
        return {"success": False, "reason": "Не указан email или номер заказа."}

    with get_connection() as connection:
        connection.execute("BEGIN IMMEDIATE")

        order = connection.execute("""
            SELECT
                orders.id,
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

        if not order:
            return {"success": False, "reason": "Заказ не найден."}

        if order["status"] != "paid":
            return {"success": False, "reason": "Заказ не оплачен или уже возвращён."}

        previous_refund = connection.execute(
            "SELECT id FROM refunds WHERE order_id = ?",
            (order_id,)
        ).fetchone()

        if previous_refund:
            return {"success": False, "reason": "Возврат уже оформлялся."}

        not_started = order["start_date"] > BUSINESS_DATE

        started_but_eligible = (
            order["created_at"][:10] >= REFUND_CUTOFF_DATE
            and order["progress_pct"] < 30
        )

        if not (not_started or started_but_eligible):
            return {
                "success": False,
                "reason": "Заказ не соответствует условиям возврата."
            }

        amount = order["amount"]

        connection.execute("""
            INSERT INTO refunds (order_id, amount, created_at, reason)
            VALUES (?, ?, ?, ?)
        """, (
            order_id,
            amount,
            BUSINESS_DATE,
            "Возврат по запросу покупателя"
        ))

        connection.execute("""
            UPDATE orders
            SET status = 'refunded'
            WHERE id = ?
        """, (order_id,))

        return {
            "success": True,
            "order_id": order_id,
            "amount": amount,
            "message": "Возврат успешно оформлен."
        }