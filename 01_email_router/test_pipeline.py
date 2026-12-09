import unittest
from unittest.mock import patch

from pipeline import process_email


class TestEmailPipeline(unittest.TestCase):

    @patch("pipeline.route_email")
    def test_high_confidence(self, mock_router):
        mock_router.return_value = {
            "predicted_queue": "billing",
            "confidence": "0.99"
        }

        result = process_email("Invoice", "Duplicate charge.", False)

        self.assertEqual(result["assigned_queue"], "billing")
        self.assertIsNone(result["error_type"])

    @patch("pipeline.route_email")
    def test_low_confidence(self, mock_router):
        mock_router.return_value = {
            "predicted_queue": "technical",
            "confidence": "0.60"
        }

        result = process_email("Help", "Something is wrong.", False)

        self.assertEqual(result["assigned_queue"], "human_review")
        self.assertEqual(result["reason"], "low_confidence")

    @patch("pipeline.route_email")
    def test_high_stakes(self, mock_router):
        mock_router.return_value = {
            "predicted_queue": "billing",
            "confidence": "0.99"
        }

        result = process_email("Fraud alert", "Unauthorized payment.", True)

        self.assertEqual(result["assigned_queue"], "human_review")
        self.assertEqual(result["reason"], "high_stakes_or_unknown_risk")

    @patch("pipeline.route_email")
    def test_unknown_risk(self, mock_router):
        mock_router.return_value = {
            "predicted_queue": "sales",
            "confidence": "0.99"
        }

        result = process_email("Pricing", "Request for pricing.")

        self.assertEqual(result["assigned_queue"], "human_review")

    @patch("pipeline.route_email")
    def test_api_failure(self, mock_router):
        mock_router.side_effect = TimeoutError("Simulated API timeout")

        result = process_email("Support", "Need assistance.", False)

        self.assertEqual(result["assigned_queue"], "human_review")
        self.assertEqual(result["reason"], "processing_error")
        self.assertEqual(result["error_type"], "TimeoutError")

    @patch("pipeline.route_email")
    def test_malformed_response(self, mock_router):
        mock_router.return_value = {}

        result = process_email("Support", "Need assistance.", False)

        self.assertEqual(result["assigned_queue"], "human_review")
        self.assertEqual(result["reason"], "processing_error")
        self.assertEqual(result["error_type"], "KeyError")

    @patch("pipeline.route_email")
    def test_invalid_confidence(self, mock_router):
        mock_router.return_value = {
            "predicted_queue": "billing",
            "confidence": "NaN"
        }

        result = process_email("Invoice", "Billing issue.", False)

        self.assertEqual(result["assigned_queue"], "human_review")
        self.assertEqual(result["reason"], "invalid_confidence")


if __name__ == "__main__":
    unittest.main(verbosity=2)
