
"""
Offline JSON parsing tests for Project 02.

Verifies the existing shared ScaleDown client
without modifying it or making API requests.
"""

import json
import sys
import unittest

from pathlib import Path
from unittest.mock import patch


REPO_ROOT = Path(__file__).resolve().parents[2]

sys.path.insert(0, str(REPO_ROOT))

from sd_client import (
    _content,
    extract,
    ScaleDownError,
)


def make_response(content, finish_reason="stop"):
    """Build a synthetic chat completion response."""

    return {
        "choices": [
            {
                "finish_reason": finish_reason,
                "message": {
                    "content": content,
                },
            }
        ]
    }


class TestResponseParsing(unittest.TestCase):

    def test_valid_json_string(self):

        expected = {
            "entities": [
                {
                    "type": "total",
                    "text": "$380.00",
                }
            ]
        }

        raw = make_response(
            json.dumps(expected)
        )

        self.assertEqual(
            _content(raw),
            expected,
        )

    def test_already_parsed_dictionary(self):

        expected = {"entities": []}

        raw = make_response(expected)

        self.assertEqual(
            _content(raw),
            expected,
        )

    def test_malformed_json_string(self):

        raw = make_response(
            '{"entities": ['
        )

        with self.assertRaises(ScaleDownError):
            _content(raw)

    def test_missing_choices(self):

        with self.assertRaises(ScaleDownError):
            _content({})

    def test_empty_choices(self):

        with self.assertRaises(ScaleDownError):
            _content({"choices": []})

    def test_missing_message(self):

        raw = {"choices": [{}]}

        with self.assertRaises(ScaleDownError):
            _content(raw)

    def test_json_array_instead_of_object(self):

        raw = make_response("[]")

        with self.assertRaises(ScaleDownError):
            _content(raw)

    def test_null_content(self):

        raw = make_response(None)

        with self.assertRaises(ScaleDownError):
            _content(raw)

    def test_truncated_model_output(self):

        raw = make_response(
            '{"entities": []}',
            finish_reason="length",
        )

        with self.assertRaises(ScaleDownError):
            _content(raw)

    @patch("sd_client._post")
    def test_multiple_entities_preserved(
        self,
        mock_post,
    ):

        expected = {
            "entities": [
                {
                    "type": "total",
                    "text": "$360.00",
                },
                {
                    "type": "total",
                    "text": "$380.00",
                },
            ]
        }

        mock_post.return_value = make_response(
            json.dumps(expected)
        )

        result = extract(
            "Synthetic invoice",
            {"total": {"type": "string"}},
        )

        self.assertEqual(result, expected)

        self.assertEqual(
            len(result["entities"]),
            2,
        )

        mock_post.assert_called_once()

    @patch("sd_client._post")
    def test_invalid_entities_container(
        self,
        mock_post,
    ):

        mock_post.return_value = make_response(
            '{"entities": "invalid"}'
        )

        with self.assertRaises(ScaleDownError):

            extract(
                "Synthetic invoice",
                {"total": {"type": "string"}},
            )

        mock_post.assert_called_once()

    @patch("sd_client._post")
    def test_invalid_entity_item(
        self,
        mock_post,
    ):

        mock_post.return_value = make_response(
            '{"entities": [null]}'
        )

        with self.assertRaises(ScaleDownError):

            extract(
                "Synthetic invoice",
                {"total": {"type": "string"}},
            )

        mock_post.assert_called_once()


if __name__ == "__main__":

    unittest.main(verbosity=2)
