import sqlite3

connection = sqlite3.connect("shop.db")

order = connection.execute(
    "SELECT id, status FROM orders WHERE id = ?",
    ("A-102",)
).fetchone()

refund = connection.execute(
    "SELECT order_id, amount FROM refunds WHERE order_id = ?",
    ("A-102",)
).fetchone()

print("Заказ:", order)
print("Возврат:", refund)

connection.close()