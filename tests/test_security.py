from agent.safety import validate_tool_call


def test_unknown_tool():
    valid, _ = validate_tool_call(
        "delete_database",
        {}
    )
    assert valid is False


def test_extra_arguments():
    valid, _ = validate_tool_call(
        "search_orders",
        {
            "email": "test@example.com",
            "sql": "SELECT * FROM customers"
        }
    )
    assert valid is False


def test_invalid_email():
    valid, _ = validate_tool_call(
        "search_orders",
        {"email": "not-an-email"}
    )
    assert valid is False


def test_invalid_order_id():
    valid, _ = validate_tool_call(
        "check_refund",
        {
            "email": "test@example.com",
            "order_id": "A-101; DROP TABLE orders"
        }
    )
    assert valid is False


def test_valid_search():
    valid, _ = validate_tool_call(
        "search_orders",
        {"email": "test@example.com"}
    )
    assert valid is True