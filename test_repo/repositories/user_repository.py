class UserRepository:

    def find_by_id(self, user_id):
        # Existing repository abstraction
        return database.users.find_one({"id": user_id})