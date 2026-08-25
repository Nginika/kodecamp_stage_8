from payment import process_payment

def checkout(payment):
    result = process_payment(payment)

    if result["status"] == "success":
        return "Payment successful"

    return "Payment failed"