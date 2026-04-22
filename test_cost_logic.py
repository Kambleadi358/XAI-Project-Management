import unittest
from prediction import predict_project, load_inference_artifacts, AVG_DEV_MONTHLY_COST_INR, HIGH_COST_THRESHOLD_INR

class TestCostPrediction(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        # Load artifacts once for all tests
        cls.artifacts = load_inference_artifacts()

    def test_reasonable_project_cost(self):
        """Test a standard project to verify Effort x 80000 logic."""
        sample_input = {
            "project_size": 20000,
            "team_size": 5,
            "team_experience": 4,
            "requirement_clarity": "High",
            "requirement_volatility": 10,
            "development_methodology": "Agile",
            "schedule_constraint": "Low"
        }
        
        result = predict_project(sample_input, self.artifacts)
        
        effort = result['effort']
        expected_cost = round(effort * AVG_DEV_MONTHLY_COST_INR)
        
        self.assertEqual(result['cost_inr'], expected_cost, f"Cost should be {effort} * {AVG_DEV_MONTHLY_COST_INR}")
        self.assertIsNone(result['cost_warning'], "Cost should be below 5 Crore threshold")
        print(f"\n[Test] Reasonable Project: Effort={effort} PM, Cost={result['cost_inr']} INR")

    def test_high_cost_warning(self):
        """Test an extremely large project to verify the 5 Crore warning."""
        sample_input = {
            "project_size": 1500000, # Very large
            "team_size": 100,
            "team_experience": 2,
            "requirement_clarity": "Low",
            "requirement_volatility": 40,
            "development_methodology": "Waterfall",
            "schedule_constraint": "High"
        }
        
        result = predict_project(sample_input, self.artifacts)
        
        self.assertGreater(result['cost_inr'], HIGH_COST_THRESHOLD_INR)
        self.assertIsNotNone(result['cost_warning'], "Should have a warning for cost > 5 Crore")
        self.assertIn("Estimated cost unusually high", result['cost_warning'])
        print(f"\n[Test] High Cost Project: Effort={result['effort']} PM, Cost={result['cost_inr']} INR, Warning={result['cost_warning']}")

    def test_non_negative_logic(self):
        """Test that effort and cost are never negative even if model predicts it."""
        # Force a case that might predict negative (e.g., very high experience for tiny project)
        sample_input = {
            "project_size": 100,
            "team_size": 50,
            "team_experience": 20,
            "requirement_clarity": "High",
            "requirement_volatility": 0,
            "development_methodology": "Hybrid",
            "schedule_constraint": "Low"
        }
        
        result = predict_project(sample_input, self.artifacts)
        self.assertGreaterEqual(result['effort'], 0)
        self.assertGreaterEqual(result['cost_inr'], 0)

if __name__ == '__main__':
    unittest.main()
