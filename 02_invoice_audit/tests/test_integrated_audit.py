
"""End-to-end offline tests for the integrated audit pipeline."""

import json
import unittest

from copy import deepcopy
from decimal import Decimal
from unittest.mock import patch

from integrated_audit import (
    run_integrated_audit,
    serialize_audit_result,
)


class TestIntegratedAudit(unittest.TestCase):

    def setUp(self):

        self.po_fields = {
            "vendor": "Acme Parts",
            "document_id": "PO-227",
            "quantity": "3",
            "unit_price": "$120.00",
            "total": "$360.00",
            "currency": "USD",
        }

        self.invoice_fields = {
            **self.po_fields,
            "document_id": "INV-1042",
            "total": "$380.00",
            "po_reference": "PO-227",
        }

    def make_document(self, fields):

        source = "\n".join(
            f"{field}: {value}"
            for field, value in fields.items()
        )

        response = {
            "entities": [
                {
                    "type": field,
                    "text": value,
                    "confidence": "0.98",
                }
                for field, value in fields.items()
            ]
        }

        return response, source

    def run_audit(self, history=None):

        invoice_response, invoice_source = (
            self.make_document(self.invoice_fields)
        )

        po_response, po_source = (
            self.make_document(self.po_fields)
        )

        return run_integrated_audit(
            invoice_response,
            po_response,
            invoice_source,
            po_source,
            history if history is not None else [],
        )

    def exception_codes(self, result):

        return {
            item["code"]
            for item in result["audit_result"]["exceptions"]
        }

    def test_original_invoice_discrepancy(self):

        result = self.run_audit()

        self.assertEqual(
            result["status"],
            "AUDIT_EXCEPTION",
        )

        self.assertTrue(
            result["reconciliation_executed"]
        )

        self.assertEqual(
            self.exception_codes(result),
            {
                "INVOICE_ARITHMETIC_MISMATCH",
                "PO_TOTAL_MISMATCH",
            },
        )

        self.assertTrue(result["human_review_required"])
        self.assertFalse(result["payment_authorized"])

    def test_exact_match_requires_review(self):

        self.invoice_fields["total"] = "$360.00"

        result = self.run_audit()

        self.assertEqual(result["status"], "AUDIT_MATCH")
        self.assertTrue(result["human_review_required"])
        self.assertFalse(result["payment_authorized"])

        self.assertIn(
            "MANDATORY_HUMAN_APPROVAL",
            result["review_reasons"],
        )

    def test_missing_unit_price_blocks_audit(self):

        del self.invoice_fields["unit_price"]

        with patch("integrated_audit.audit_invoice") as audit:

            result = self.run_audit()

            audit.assert_not_called()

        self.assertEqual(
            result["status"],
            "EXTRACTION_BLOCKED",
        )

        self.assertFalse(
            result["reconciliation_executed"]
        )

        self.assertIsNone(result["audit_result"])

        self.assertIn(
            "INVOICE:MISSING_FIELD:unit_price",
            result["review_reasons"],
        )

    def test_low_confidence_blocks_audit(self):

        invoice_response, invoice_source = (
            self.make_document(self.invoice_fields)
        )

        po_response, po_source = (
            self.make_document(self.po_fields)
        )

        invoice_response["entities"][4][
            "confidence"
        ] = "0.60"

        with patch("integrated_audit.audit_invoice") as audit:

            result = run_integrated_audit(
                invoice_response,
                po_response,
                invoice_source,
                po_source,
                [],
            )

            audit.assert_not_called()

        self.assertEqual(
            result["status"],
            "EXTRACTION_BLOCKED",
        )

        self.assertIn(
            "INVOICE:EVIDENCE:total[4]:LOW_CONFIDENCE",
            result["review_reasons"],
        )

    def test_invalid_po_blocks_audit(self):

        del self.po_fields["total"]

        result = self.run_audit()

        self.assertEqual(
            result["status"],
            "EXTRACTION_BLOCKED",
        )

        self.assertFalse(
            result["reconciliation_executed"]
        )

        self.assertIn(
            "PO:MISSING_FIELD:total",
            result["review_reasons"],
        )

    def test_supplier_mismatch(self):

        self.invoice_fields["vendor"] = "Nova Supplies"

        result = self.run_audit()

        self.assertIn(
            "PO_SUPPLIER_MISMATCH",
            self.exception_codes(result),
        )

    def test_duplicate_invoice(self):

        history = [{
            "vendor": "Acme Parts",
            "document_id": "INV-1042",
        }]

        result = self.run_audit(history)

        self.assertIn(
            "DUPLICATE_INVOICE",
            self.exception_codes(result),
        )

    def test_po_reference_mismatch(self):

        self.invoice_fields["po_reference"] = "PO-999"

        result = self.run_audit()

        self.assertIn(
            "PO_REFERENCE_MISMATCH",
            self.exception_codes(result),
        )

    def test_source_evidence_preserved(self):

        invoice_response, invoice_source = (
            self.make_document(self.invoice_fields)
        )

        po_response, po_source = (
            self.make_document(self.po_fields)
        )

        original = deepcopy(invoice_response)

        result = run_integrated_audit(
            invoice_response,
            po_response,
            invoice_source,
            po_source,
            [],
        )

        evidence = result["source_evidence"]["invoice"]

        self.assertEqual(
            evidence["source_text"],
            invoice_source,
        )

        self.assertEqual(
            evidence["extraction_response"],
            original,
        )

        self.assertIsNot(
            evidence["extraction_response"],
            invoice_response,
        )

        self.assertEqual(invoice_response, original)

    def test_json_decimal_serialization(self):

        result = self.run_audit()

        serialized = serialize_audit_result(result)
        parsed = json.loads(serialized)

        exceptions = parsed["audit_result"]["exceptions"]

        self.assertEqual(
            exceptions[0]["difference"],
            "20.00",
        )

        self.assertIsInstance(
            exceptions[0]["difference"],
            str,
        )

        self.assertIsInstance(
            result["audit_result"]["exceptions"][0]["difference"],
            Decimal,
        )

        self.assertFalse(parsed["payment_authorized"])

    def test_nonfinite_decimal_rejected(self):

        with self.assertRaises(ValueError):
            serialize_audit_result({
                "amount": Decimal("NaN"),
            })


if __name__ == "__main__":
    unittest.main()
