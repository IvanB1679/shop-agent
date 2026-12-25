from .db import get_customer_orders
from .rag import search_knowledge
from .business import (
    check_refund_eligibility,
    check_certificate_eligibility
)


def search_orders(email: str):

    if not email or "@" not in email:
        return {
            "success": False,
            "message": "Для поиска заказов укажите корректный email."
        }

    orders = get_customer_orders(email)

    return {
        "success": True,
        "orders": orders
    }


def check_refund(email: str, order_id: str):

    result = check_refund_eligibility(email, order_id)

    return result


def check_certificate(email: str, order_id: str):

    result = check_certificate_eligibility(email, order_id)

    return result

def search_knowledge_tool(query: str):

    results = search_knowledge(query)

    if not results:
        return {
            "found": False,
            "message": "В документах магазина информация не найдена."
        }

    return {
        "found": True,
        "results": results
    }

# Список инструментов, доступных агенту
TOOLS = {
    "search_orders": search_orders,
    "check_refund": check_refund,
    "check_certificate": check_certificate,
    "search_knowledge": search_knowledge_tool,
}