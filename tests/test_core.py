import unittest

from agents.input_parser import parse_event_description
from agents.orchestrator import FestivaOrchestrator
from models.vendor_recommender import VendorRecommendationRequest, vendor_recommender


class FestivaPlannerCoreTest(unittest.TestCase):
    def test_parse_event_description(self):
        parsed = parse_event_description("Wedding in Bangalore, budget 10L with premium food")

        self.assertEqual(parsed["event_type"], "Wedding")
        self.assertEqual(parsed["city"], "Bangalore")
        self.assertEqual(parsed["budget"], 1000000)

    def test_orchestrator_returns_complete_plan(self):
        result = FestivaOrchestrator().orchestrate(
            event_type="Wedding",
            city="Bangalore",
            budget=1000000,
            preferences="premium food, decor, and cinematic photography",
        )

        self.assertIn("timeline", result)
        self.assertIn("checklist", result)
        self.assertIn("budget_breakdown", result)
        self.assertIn("vendor_recommendations", result)
        self.assertGreater(len(result["timeline"]), 0)
        self.assertGreater(len(result["vendor_recommendations"]), 0)

    def test_vendor_recommender_ranks_matches(self):
        request = VendorRecommendationRequest(
            event_type="Birthday",
            city="Pune",
            budget_breakdown={
                "venue_cost": 50000,
                "catering_cost": 40000,
                "decor_cost": 25000,
                "photography_cost": 20000,
                "miscellaneous_cost": 15000,
            },
            preferences="cake, games, decor",
            top_n=2,
        )

        recommendations = vendor_recommender.recommend(request)

        self.assertIn("Venue", recommendations)
        self.assertLessEqual(len(recommendations["Venue"]), 2)
        self.assertGreaterEqual(recommendations["Venue"][0].match_score, 0)


if __name__ == "__main__":
    unittest.main()
