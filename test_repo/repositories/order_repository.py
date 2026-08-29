
def get_orders_for_users(user_ids, db):
    # Existing optimized implementation
    return db.query(
        "SELECT * FROM orders WHERE user_id IN (?)",
        user_ids
    )