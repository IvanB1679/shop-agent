import re


# Разрешённые инструменты и их аргументы
TOOL_SCHEMAS = {
    "search_orders": {"email"},
    "check_refund": {"email", "order_id"},
    "check_certificate": {"email", "order_id"},
    "search_knowledge": {"query"},
}


def validate_tool_call(tool_name: str, arguments: dict):

    if tool_name not in TOOL_SCHEMAS:
        return False, "Неизвестный инструмент"

    if not isinstance(arguments, dict):
        return False, "Аргументы должны быть словарём"

    expected_args = TOOL_SCHEMAS[tool_name]

    if set(arguments.keys()) != expected_args:
        return False, "Неверный набор аргументов"

    for value in arguments.values():
        if not isinstance(value, str):
            return False, "Все аргументы должны быть строками"

        if not value.strip() or len(value) > 254:
            return False, "Пустой или слишком длинный аргумент"

    if "email" in arguments:
        email = arguments["email"]

        if not re.fullmatch(
            r"[^@\s]+@[^@\s]+\.[^@\s]+",
            email
        ):
            return False, "Некорректный email"

    if "order_id" in arguments:
        order_id = arguments["order_id"]

        if not re.fullmatch(r"[A-Za-z0-9_-]{1,50}", order_id):
            return False, "Некорректный номер заказа"

    return True, "OK"