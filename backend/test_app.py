import unittest
from unittest.mock import patch

import app as application


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = application.app.test_client()

    def test_health_endpoint(self):
        response = self.client.get("/api/health")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["status"], "ok")

    def test_sentiment_requires_text(self):
        response = self.client.post("/api/sentiment", json={"text": "   "})
        self.assertEqual(response.status_code, 400)
        self.assertIn("error", response.get_json())

    def test_sentiment_rejects_oversized_text(self):
        response = self.client.post("/api/sentiment", json={"text": "x" * 5001})
        self.assertEqual(response.status_code, 400)

    @patch("app.db.add_prediction")
    def test_sentiment_saves_prediction(self, add_prediction):
        add_prediction.side_effect = lambda record: {**record, "id": "test-1", "created_at": "2026-01-01T00:00:00+00:00"}
        response = self.client.post("/api/sentiment", json={"text": "I love this excellent app"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.get_json()["label"], "positive")
        self.assertEqual(response.get_json()["method"], "rule-based demo (not a trained ML model)")
        add_prediction.assert_called_once()

    def test_image_requires_upload(self):
        response = self.client.post("/api/classify")
        self.assertEqual(response.status_code, 400)

    def test_invalid_prediction_id_returns_not_found(self):
        response = self.client.delete("/api/predictions/not-a-valid-id")
        self.assertEqual(response.status_code, 404)


if __name__ == "__main__":
    unittest.main()
