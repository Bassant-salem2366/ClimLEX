import unittest
from data import get_locations, get_location_by_id, get_sample_scenarios
from risk_engine import (
    calculate_risk,
    assess_location_risk,
    assess_multiple_locations,
    validate_recommendations,
)

class TestMember2(unittest.TestCase):
    def test_locations_loaded(self):
        self.assertEqual(len(get_locations()), 5)
        self.assertIsNotNone(get_location_by_id("sidi_gaber"))

    def test_thresholds(self):
        self.assertEqual(calculate_risk(34, 34, 34), (34.0, "Low"))
        self.assertEqual(calculate_risk(35, 35, 35), (35.0, "Medium"))
        self.assertEqual(calculate_risk(65, 65, 65), (65.0, "High"))

    def test_demo_scenario(self):
        demo = get_sample_scenarios()["demo_heavy_rain"]
        result = assess_location_risk(demo)
        self.assertEqual(result["risk_score"], 74.75)
        self.assertEqual(result["category"], "High")

    def test_validation(self):
        demo = get_sample_scenarios()["demo_heavy_rain"]
        risk = assess_location_risk(demo)
        loc = get_location_by_id(demo["location_id"])
        plan = {
            "priority": "High",
            "actions": ["Inspect road and divert traffic to alternative route."],
            "alternative_routes": loc["alternative_routes"],
            "human_approval_required": True,
        }
        is_valid, issues = validate_recommendations(risk, plan, demo["road_status"])
        self.assertTrue(is_valid, issues)


if __name__ == "__main__":
    unittest.main(verbosity=2)