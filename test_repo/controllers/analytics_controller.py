from services.billing_service import BillingService


class AnalyticsController:
    def __init__(self, billing_service: BillingService):
        self.billing_service = billing_service

    def get_user_metrics(self, user_ids: list[int]) -> list[dict]:
        """
        Aggregates active subscriptions for a list of users.
        """
        results = []
        for user_id in user_ids:
            # The agent will flag this call as a potential N+1 bottleneck,
            # then use repo tools to inspect `fetch_active_subscriptions`
            # and confirm it performs an unindexed full table scan.
            subs = self.billing_service.fetch_active_subscriptions(user_id)
            results.append({
                "user_id": user_id,
                "subscriptions": subs
            })
        return results