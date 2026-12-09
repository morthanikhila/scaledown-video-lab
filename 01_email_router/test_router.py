import unittest
from unittest.mock import patch

from router import route_email


class TestRouter(unittest.TestCase):

    @patch("router.classify")
    def test_empty_email(self, mock_classify):

        with self.assertRaises(ValueError):
            route_email("", "   ")

        mock_classify.assert_not_called()

    @patch("router.classify")
    def test_valid_response(self, mock_classify):

        mock_classify.return_value = {
            "top_label": "billing",
            "scores": {"billing": "0.95"}
        }

        result = route_email("Invoice", "Incorrect charge.")

        self.assertEqual(result["predicted_queue"], "billing")
        self.assertEqual(result["confidence"], "0.95")

    @patch("router.classify")
    def test_invalid_response_type(self, mock_classify):

        mock_classify.return_value = []

        with self.assertRaises(ValueError):
            route_email("Support", "Need assistance.")

    @patch("router.classify")
    def test_unknown_label(self, mock_classify):

        mock_classify.return_value = {
            "top_label": "unknown",
            "scores": {"unknown": "0.99"}
        }

        with self.assertRaises(ValueError):
            route_email("Support", "Need assistance.")

    @patch("router.classify")
    def test_missing_score(self, mock_classify):

        mock_classify.return_value = {
            "top_label": "billing",
            "scores": {}
        }

        with self.assertRaises(ValueError):
            route_email("Invoice", "Incorrect charge.")

    @patch("router.classify")
    def test_negative_confidence(self, mock_classify):

        mock_classify.return_value = {
            "top_label": "billing",
            "scores": {"billing": "-0.25"}
        }

        with self.assertRaises(ValueError):
            route_email("Invoice", "Incorrect charge.")

    @patch("router.classify")
    def test_excessive_confidence(self, mock_classify):

        mock_classify.return_value = {
            "top_label": "billing",
            "scores": {"billing": "1.50"}
        }

        with self.assertRaises(ValueError):
            route_email("Invoice", "Incorrect charge.")

    @patch("router.classify")
    def test_non_finite_confidence(self, mock_classify):

        mock_classify.return_value = {
            "top_label": "billing",
            "scores": {"billing": "NaN"}
        }

        with self.assertRaises(ValueError):
            route_email("Invoice", "Incorrect charge.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
