def get_user_orders(users, db):
    results = []

    for user in users:
        orders = db.query(
            "SELECT * FROM orders WHERE user_id = ?",
            user.id
        )
        results.append(orders)
    return results