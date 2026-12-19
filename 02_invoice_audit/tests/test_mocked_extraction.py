
"""
Mocked extraction integration tests for Project 02.

Exercises real document ingestion, shared-client
request construction, JSON parsing and validation.

No live API requests are permitted.
"""

import json
import sys
import unittest

from pathlib import Path
from unittest.mock import patch


PROJECT_DIR = Path(__file__).resolve().parents[1]
REPO_ROOT = PROJECT_DIR.parent

sys.path.insert(0, str(REPO_ROOT))
sys.path.insert(0, str(PROJECT_DIR))

from sd_client import extract, ScaleDownError
from extractor import extract_document
from validation_pipeline import validate_document
from extraction_schema import (
    PO_PROPERTIES,
    INVOICE_PROPERTIES,
)


PO_VALUES = {
    "vendor": "Acme Parts",
    "document_id": "PO-227",
    "quantity": "3",
    "unit_price": "120.00",
    "total": "360.00",
    "currency": "USD",
}


INVOICE_VALUES = {
    "vendor": "Acme Parts",
    "document_id": "INV-1042",
    "quantity": "3",
    "unit_price": "120.00",
    "total": "380.00",
    "currency": "USD",
    "po_reference": "PO-227",
}


def make_entities(values):
    """Create synthetic extraction entities."""

    return [
        {
            "type": field,
            "text": value,
            "confidence": 0.98,
        }
        for field, value in values.items()
    ]


def make_response(entities):
    """Simulate serialized API response content."""

    return {
        "choices": [
            {
                "finish_reason": "stop",
                "message": {
                    "content": json.dumps({
                        "entities": entities,
                    }),
                },
            }
        ]
    }


class TestMockedExtraction(unittest.TestCase):

    def run_workflow(self, document_type, entities):
        """Run extraction and validation offline."""

        with patch("sd_client._post") as mock_post:

            mock_post.return_value = make_response(
                entities
            )

            extracted = extract_document(
                document_type,
                extract,
            )

            mock_post.assert_called_once()

            path, payload = mock_post.call_args.args

            self.assertEqual(
                path,
                "/v1/chat/completions",
            )

            self.assertEqual(
                payload["model"],
                "extract",
            )

            self.assertEqual(
                payload["messages"][0]["content"],
                extracted["source_text"],
            )

            expected_properties = (
                PO_PROPERTIES
                if document_type == "po"
                else INVOICE_PROPERTIES
            )

            self.assertEqual(
                payload["response_format"]
                ["json_schema"]
                ["schema"]
                ["properties"],
                expected_properties,
            )

            self.assertEqual(
                extracted["raw_response"]["entities"],
                entities,
            )

            validated = validate_document(
                extracted["raw_response"],
                document_type,
                extracted["source_text"],
            )

            self.assertFalse(
                validated["payment_authorized"]
            )

            return validated

    def test_purchase_order_workflow(self):

        result = self.run_workflow(
            "po",
            make_entities(PO_VALUES),
        )

        self.assertEqual(
            result["status"],
            "READY_FOR_RECONCILIATION",
            msg=str(result["issues"]),
        )

        self.assertEqual(
            result["resolved_fields"],
            PO_VALUES,
        )

    def test_invoice_workflow(self):

        result = self.run_workflow(
            "invoice",
            make_entities(INVOICE_VALUES),
        )

        self.assertEqual(
            result["status"],
            "READY_FOR_RECONCILIATION",
            msg=str(result["issues"]),
        )

        self.assertEqual(
            result["resolved_fields"],
            INVOICE_VALUES,
        )

    def test_missing_invoice_unit_price(self):

        values = INVOICE_VALUES.copy()
        del values["unit_price"]

        result = self.run_workflow(
            "invoice",
            make_entities(values),
        )

        self.assertTrue(result["review_required"])

        self.assertIn(
            "MISSING_FIELD:unit_price",
            result["issues"],
        )

        self.assertEqual(
            result["resolved_fields"],
            {},
        )

    def test_conflicting_invoice_totals(self):

        entities = make_entities(INVOICE_VALUES)

        entities.append({
            "type": "total",
            "text": "360.00",
            "confidence": 0.98,
        })

        result = self.run_workflow(
            "invoice",
            entities,
        )

        self.assertTrue(result["review_required"])

        self.assertIn(
            "ENTITY:total:CONFLICTING",
            result["issues"],
        )

        self.assertEqual(
            result["resolved_fields"],
            {},
        )

    def test_low_confidence_invoice(self):

        entities = make_entities(INVOICE_VALUES)

        for entity in entities:
            if entity["type"] == "total":
                entity["confidence"] = 0.50

        result = self.run_workflow(
            "invoice",
            entities,
        )

        self.assertTrue(result["review_required"])

        self.assertTrue(
            any(
                "LOW_CONFIDENCE" in issue
                for issue in result["issues"]
            )
        )

        self.assertEqual(
            result["resolved_fields"],
            {},
        )

    def test_empty_extraction(self):

        result = self.run_workflow(
            "invoice",
            [],
        )

        self.assertTrue(result["review_required"])

        self.assertIn(
            "EVIDENCE:NO_ENTITIES",
            result["issues"],
        )

    @patch("sd_client._post")
    def test_provider_failure(self, mock_post):

        mock_post.side_effect = ScaleDownError(
            "Simulated provider failure"
        )

        with self.assertRaises(ScaleDownError):

            extract_document(
                "invoice",
                extract,
            )

        mock_post.assert_called_once()

    @patch("sd_client._post")
    def test_malformed_provider_response(
        self,
        mock_post,
    ):

        mock_post.return_value = {
            "choices": [
                {
                    "message": {
                        "content": '{"entities": [',
                    },
                }
            ]
        }

        with self.assertRaises(ScaleDownError):

            extract_document(
                "invoice",
                extract,
            )

        mock_post.assert_called_once()


if __name__ == "__main__":

    unittest.main(verbosity=2)
