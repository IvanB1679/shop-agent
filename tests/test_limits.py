from agent.limits import (
    validate_user_message,
    limit_history,
    MAX_MESSAGE_LENGTH,
    MAX_HISTORY_MESSAGES
)


def test_empty_message_rejected():
    valid, error = validate_user_message("")

    assert valid is False


def test_normal_message_accepted():
    valid, error = validate_user_message("Здравствуйте!")

    assert valid is True


def test_long_message_rejected():
    message = "А" * (MAX_MESSAGE_LENGTH + 1)

    valid, error = validate_user_message(message)

    assert valid is False


def test_history_limit():
    history = [
        {"role": "user", "content": str(i)}
        for i in range(25)
    ]

    result = limit_history(history)

    assert len(result) == MAX_HISTORY_MESSAGES
    assert result[-1]["content"] == "24"


def test_short_history_preserved():
    history = [
        {"role": "user", "content": "Привет"}
    ]

    result = limit_history(history)

    assert result == history