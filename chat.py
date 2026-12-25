import json

from agent.agent import run_agent
from agent.business import execute_refund


CONFIRM_WORDS = {
    "да",
    "подтверждаю",
    "да, подтверждаю",
    "подтверждаю возврат",
}

CANCEL_WORDS = {
    "нет",
    "отмена",
    "нет, отмена",
    "нет отмена",
    "не подтверждаю",
    "отказываюсь",
}


def main():
    print("Агент поддержки онлайн-магазина курсов")
    print("Для выхода напишите: выход\n")

    conversation_history = []

    while True:
        message = input("Вы: ").strip()

        if message.lower() in ("выход", "exit", "quit"):
            print("До свидания!")
            break

        if not message:
            continue

        # Ищем ожидающее подтверждение возврата
        pending = next(
            (
                item for item in reversed(conversation_history)
                if item["role"] == "pending_refund"
            ),
            None
        )

        normalized = message.lower().strip()

        if pending:
            if normalized in CONFIRM_WORDS:
                details = json.loads(pending["content"])

                result = execute_refund(
                    details["email"],
                    details["order_id"]
                )

                conversation_history.remove(pending)
                conversation_history.append({
                    "role": "user",
                    "content": message
                })

                answer = (
                    f"Возврат по заказу {details['order_id']} "
                    f"оформлен. Сумма: {result['amount']} руб. "
                    "Деньги поступят на карту в течение 5–10 рабочих дней."
                    if result["success"]
                    else f"Не удалось оформить возврат: {result['reason']}"
                )

                conversation_history.append({
                    "role": "assistant",
                    "content": answer
                })

                print(f"\nАгент: {answer}\n")
                continue

            if normalized in CANCEL_WORDS:
                conversation_history.remove(pending)
                print("\nАгент: Оформление возврата отменено.\n")
                continue

            print(
                "\nАгент: У вас ожидает подтверждения возврат. "
                "Напишите «Да, подтверждаю» или «Нет, отмена».\n"
            )
            continue

        answer = run_agent(message, conversation_history)
        print(f"\nАгент: {answer}\n")


if __name__ == "__main__":
    main()