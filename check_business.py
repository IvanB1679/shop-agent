from agent.business import (
    check_refund_eligibility,
    check_certificate_eligibility
)

email = input("Email покупателя: ").strip()
order_id = input("Номер заказа: ").strip()

print("\nПроверка возврата")
print(check_refund_eligibility(email, order_id))

print("\nПроверка сертификата")
print(check_certificate_eligibility(email, order_id))