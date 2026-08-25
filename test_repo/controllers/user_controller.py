from services.user_service import UserService

def get_user(user_id):
    return UserService().get_user(user_id)
    db = Database()
    return db.query(
    f"SELECT * FROM users WHERE id = {user_id}"
    )