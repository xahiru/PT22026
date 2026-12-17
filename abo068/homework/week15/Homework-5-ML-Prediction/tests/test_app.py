"""Basic tests for the Flask API and trained model."""
import unittest

from app import app


class PredictionApiTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.config.update(TESTING=True)
        cls.client = app.test_client()

    def test_health(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertEqual(payload["status"], "ok")
        self.assertTrue(payload["model_loaded"])
        self.assertEqual(len(payload["features"]), 4)

    def test_home_page_renders(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"GradeCast", response.data)
        self.assertIn(b"Predict final score", response.data)

    def test_prediction_returns_a_score_and_band(self):
        response = self.client.post(
            "/api/predict",
            json={
                "study_hours_per_week": 18,
                "attendance_percent": 92,
                "previous_exam_score": 80,
                "sleep_hours_per_night": 7.5,
            },
        )
        self.assertEqual(response.status_code, 200)
        payload = response.get_json()
        self.assertGreaterEqual(payload["predicted_score"], 0)
        self.assertLessEqual(payload["predicted_score"], 100)
        self.assertIn(payload["band"]["key"], {"excellent", "on-track", "needs-attention", "at-risk"})
        self.assertEqual(payload["inputs"]["attendance_percent"], 92)

    def test_better_inputs_produce_a_higher_estimate(self):
        base = {
            "study_hours_per_week": 6,
            "attendance_percent": 95,
            "previous_exam_score": 92,
            "sleep_hours_per_night": 7,
        }
        strong = {
            "study_hours_per_week": 24,
            "attendance_percent": 95,
            "previous_exam_score": 92,
            "sleep_hours_per_night": 7,
        }
        base_score = self.client.post("/api/predict", json=base).get_json()["predicted_score"]
        strong_score = self.client.post("/api/predict", json=strong).get_json()["predicted_score"]
        self.assertGreater(strong_score, base_score)

    def test_validation_rejects_out_of_range_values(self):
        response = self.client.post(
            "/api/predict",
            json={
                "study_hours_per_week": 99,
                "attendance_percent": -5,
                "previous_exam_score": "not a number",
                "sleep_hours_per_night": 7,
            },
        )
        self.assertEqual(response.status_code, 422)
        payload = response.get_json()
        self.assertIn("study_hours_per_week", payload["fields"])
        self.assertIn("attendance_percent", payload["fields"])
        self.assertIn("previous_exam_score", payload["fields"])

    def test_missing_feature_is_reported(self):
        response = self.client.post(
            "/api/predict",
            json={
                "study_hours_per_week": 18,
                "attendance_percent": 92,
                "previous_exam_score": 80,
            },
        )
        self.assertEqual(response.status_code, 422)
        self.assertIn("sleep_hours_per_night", response.get_json()["fields"])

    def test_unknown_api_route_returns_json(self):
        response = self.client.get("/api/does-not-exist")
        self.assertEqual(response.status_code, 404)
        self.assertEqual(response.get_json()["error"], "API endpoint not found.")


if __name__ == "__main__":
    unittest.main()
