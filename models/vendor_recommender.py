import os

import pandas as pd
from pydantic import BaseModel


class VendorRecommendation(BaseModel):
    vendor_id: str
    category: str
    city: str
    estimated_cost: float
    rating: float
    match_score: float


class VendorRecommendationRequest(BaseModel):
    event_type: str
    city: str
    budget_breakdown: dict[str, float]
    preferences: str | None = None
    top_n: int = 3


class VendorRecommender:
    def __init__(self):
        data_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "vendors_dataset.csv")
        self.vendors = pd.read_csv(data_path) if os.path.exists(data_path) else pd.DataFrame()

    def recommend(self, request: VendorRecommendationRequest) -> dict[str, list[VendorRecommendation]]:
        categories = self._categories_for_event(request.event_type)
        recommendations: dict[str, list[VendorRecommendation]] = {}

        for category in categories:
            category_budget = self._category_budget(category, request.budget_breakdown)
            matches = self._rank_category(category, request.city, category_budget, request.preferences)
            if matches:
                recommendations[category] = matches[: request.top_n]

        return recommendations

    def _rank_category(
        self,
        category: str,
        city: str,
        category_budget: float,
        preferences: str | None = None,
    ) -> list[VendorRecommendation]:
        if self.vendors.empty:
            return []

        category_df = self.vendors[self.vendors["category"].str.lower() == category.lower()].copy()
        if category_df.empty:
            return []

        city_lower = city.lower()
        category_df["city_match"] = category_df["city"].str.lower().eq(city_lower).astype(float)
        category_df["rating_score"] = category_df["rating"] / 5.0

        if category_budget > 0:
            category_df["budget_fit"] = (1 - ((category_df["cost"] - category_budget).clip(lower=0) / category_budget)).clip(0, 1)
        else:
            category_df["budget_fit"] = 0.5

        preference_score = self._preference_score(category, preferences)
        category_df["match_score"] = (
            category_df["rating_score"] * 0.45
            + category_df["budget_fit"] * 0.30
            + category_df["city_match"] * 0.20
            + preference_score * 0.05
        ) * 100

        ranked = category_df.sort_values(["city_match", "match_score", "rating"], ascending=False).head(10)
        return [
            VendorRecommendation(
                vendor_id=str(row.vendor_id),
                category=str(row.category),
                city=str(row.city),
                estimated_cost=round(float(row.cost), 2),
                rating=round(float(row.rating), 1),
                match_score=round(float(row.match_score), 2),
            )
            for row in ranked.itertuples(index=False)
        ]

    def _categories_for_event(self, event_type: str) -> list[str]:
        event = event_type.lower()
        if event == "wedding":
            return ["Venue", "Catering", "Decor", "Photography", "Entertainment", "Transportation", "Attire"]
        if event == "corporate":
            return ["Venue", "Catering", "Entertainment", "Transportation", "Miscellaneous"]
        if event == "birthday":
            return ["Venue", "Catering", "Decor", "Photography", "Entertainment"]
        if event == "anniversary":
            return ["Venue", "Catering", "Decor", "Photography", "Entertainment"]
        return ["Venue", "Catering", "Decor", "Photography", "Miscellaneous"]

    def _category_budget(self, category: str, breakdown: dict[str, float]) -> float:
        mapping = {
            "Venue": "venue_cost",
            "Catering": "catering_cost",
            "Decor": "decor_cost",
            "Photography": "photography_cost",
            "Entertainment": "miscellaneous_cost",
            "Transportation": "miscellaneous_cost",
            "Attire": "miscellaneous_cost",
            "Miscellaneous": "miscellaneous_cost",
        }
        return float(breakdown.get(mapping.get(category, "miscellaneous_cost"), 0))

    def _preference_score(self, category: str, preferences: str | None) -> float:
        if not preferences:
            return 0.0

        keywords = {
            "Venue": ["venue", "resort", "garden", "hall", "outdoor", "luxury"],
            "Catering": ["food", "menu", "buffet", "catering", "veg", "vegan"],
            "Decor": ["decor", "theme", "flowers", "floral", "lighting", "stage"],
            "Photography": ["photo", "video", "cinematic", "reels"],
            "Entertainment": ["music", "dj", "band", "entertainment"],
            "Transportation": ["transport", "travel", "pickup", "drop"],
            "Attire": ["dress", "attire", "styling", "makeup"],
            "Miscellaneous": ["gift", "invite", "invitation", "security"],
        }
        text = preferences.lower()
        return 1.0 if any(keyword in text for keyword in keywords.get(category, [])) else 0.0


vendor_recommender = VendorRecommender()
