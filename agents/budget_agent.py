from models.budget_optimizer import BudgetPredictionRequest, BudgetPredictionResponse, predict_budget_allocation


class BudgetAgent:
    """Optimizes ML budget predictions using event preferences."""

    def optimize(self, event_type: str, city: str, budget: float, preferences: str | None = None) -> BudgetPredictionResponse:
        request = BudgetPredictionRequest(event_type=event_type, total_budget=budget, city=city)
        allocation = predict_budget_allocation(request).model_dump()

        if preferences:
            allocation = self._apply_preference_weights(allocation, budget, preferences)

        return BudgetPredictionResponse(**{key: round(value, 2) for key, value in allocation.items()})

    def _apply_preference_weights(self, allocation: dict[str, float], total_budget: float, preferences: str) -> dict[str, float]:
        text = preferences.lower()
        boosts = {
            "venue_cost": ["venue", "palace", "resort", "outdoor", "luxury", "premium"],
            "catering_cost": ["food", "menu", "buffet", "catering", "dinner", "lunch"],
            "decor_cost": ["decor", "theme", "flowers", "floral", "stage", "lighting"],
            "photography_cost": ["photo", "photography", "video", "cinematic", "reels"],
            "miscellaneous_cost": ["music", "entertainment", "transport", "gifts", "invitation"],
        }

        adjusted = allocation.copy()
        for category, keywords in boosts.items():
            if any(keyword in text for keyword in keywords):
                adjusted[category] *= 1.10

        adjusted_total = sum(adjusted.values())
        if adjusted_total <= 0:
            return allocation

        return {
            category: (amount / adjusted_total) * total_budget
            for category, amount in adjusted.items()
        }
