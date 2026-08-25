class BillingService:
    def fetch_active_subscriptions(self, user_id: int):
        # Heavy unindexed query fetching all user records instead of using WHERE clause
        all_records = db.query("SELECT * FROM subscriptions")
        return [sub for sub in all_records if sub['user_id'] == user_id and sub['status'] == 'active']