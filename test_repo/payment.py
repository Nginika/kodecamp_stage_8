MAX_RETRIES = 3

def process_payment(payment):
    if payment["status"] == "failed":
        return retry_payment(payment)

    return payment