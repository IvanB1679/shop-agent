# Максимальная длина сообщения пользователя
MAX_MESSAGE_LENGTH = 2000

# Максимальное количество шагов агента за один запрос
MAX_AGENT_STEPS = 5

# Максимальное количество сообщений в истории
MAX_HISTORY_MESSAGES = 15


def validate_user_message(message: str):

    if not isinstance(message, str):
        return False, "Сообщение должно быть текстом."

    if not message.strip():
        return False, "Сообщение не может быть пустым."

    if len(message) > MAX_MESSAGE_LENGTH:
        return False, (
            f"Сообщение слишком длинное. "
            f"Максимум {MAX_MESSAGE_LENGTH} символов."
        )

    return True, "OK"


def limit_history(history: list):

    return history[-MAX_HISTORY_MESSAGES:]