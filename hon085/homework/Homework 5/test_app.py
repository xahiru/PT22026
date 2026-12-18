import unittest

from app import app, DEFAULTS, MODEL, predict
from train import train


class PredictorTest(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_home_and_health(self):
        home = self.client.get("/")
        self.assertEqual(home.status_code, 200)
        self.assertIn(b"Student score predictor", home.data)
        self.assertEqual(self.client.get("/health").get_json()["status"], "ok")

    def test_prediction_and_curve(self):
        response = self.client.post("/api/predict", json=DEFAULTS)
        self.assertEqual(response.status_code, 200)
        result = response.get_json()
        self.assertEqual(result["prediction"], predict(DEFAULTS))
        self.assertEqual(len(result["curve"]), 7)
        self.assertLess(result["curve"][0]["score"], result["prediction"])
        self.assertGreater(result["curve"][-1]["score"], result["prediction"])

    def test_valid_limits(self):
        for values in [(0, 0, 0, 0), (30, 100, 100, 100), (7.5, 91, 85, 74)]:
            data = dict(zip(DEFAULTS, values))
            result = self.client.post("/api/predict", json=data)
            self.assertEqual(result.status_code, 200)
            self.assertTrue(0 <= result.get_json()["prediction"] <= 100)

    def test_invalid_inputs(self):
        for bad in [True, None, -0.1, "nan", "inf", [], 30.1, ""]:
            response = self.client.post("/api/predict", json={**DEFAULTS, "hours": bad})
            self.assertEqual(response.status_code, 400)
            self.assertIn("error", response.get_json())
        for data in [{}, [], {**DEFAULTS, "extra": 0}, {**DEFAULTS, "attendance": 101}]:
            self.assertEqual(self.client.post("/api/predict", json=data).status_code, 400)
        self.assertEqual(self.client.post("/api/predict", data="invalid").status_code, 400)

    def test_model_reproducibility(self):
        self.assertEqual(train(), MODEL)


if __name__ == "__main__":
    unittest.main()
