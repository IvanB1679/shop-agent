from agent.db import get_customer_orders, get_order_by_id

email = input("Введите email покупателя: ").strip()

orders = get_customer_orders(email)

if not orders:
    print("Заказы не найдены.")
else:
    print(f"\nНайдено заказов: {len(orders)}")

    for order in orders:
        print(
            f"\nЗаказ: {order['order_id']}"
            f"\nКурс: {order['course_title']}"
            f"\nСумма: {order['amount']} руб."
            f"\nСтатус: {order['status']}"
            f"\nПрогресс: {order['progress_pct']}%"
        )

    order_id = input("\nВведите номер заказа для проверки: ")
    result = get_order_by_id(email, order_id)

    print("\nРезультат:", result)