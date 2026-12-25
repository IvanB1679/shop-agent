from agent.tools import TOOLS

print("Доступные инструменты:")

for name in TOOLS:
    print("-", name)

print("\nПроверка поиска заказов:")

email = input("Введите email: ")

result = TOOLS["search_orders"](email)

print(result)