
"""Offline tests for supplier and duplicate invoice controls."""

import unittest
from copy import deepcopy
from decimal import Decimal

from business_controls import audit_invoice


class TestBusinessControls(unittest.TestCase):

    def setUp(self):
        self.po = {
            "document_id": "PO-227",
            "vendor": "Acme Parts",
            "quantity": "3",
            "unit_price": "120.00",
            "total": "360.00",
            "currency": "USD",
        }

        self.invoice = {
            **self.po,
            "document_id": "INV-1042",
        }

    def codes(self, result):
        return {
            item["code"]
            for item in result["exceptions"]
        }

    def test_exact_match(self):
        result = audit_invoice(
            self.invoice, self.po, []
        )

        self.assertEqual(result["status"], "MATCH")
        self.assertEqual(result["exceptions"], [])
        self.assertTrue(result["human_review_required"])
        self.assertFalse(result["payment_authorized"])

    def test_supplier_mismatch(self):
        self.invoice["vendor"] = "Nova Supplies"

        result = audit_invoice(
            self.invoice, self.po, []
        )

        self.assertEqual(
            self.codes(result),
            {"PO_SUPPLIER_MISMATCH"},
        )

    def test_supplier_normalization(self):
        self.invoice["vendor"] = "  ACME   PARTS  "

        result = audit_invoice(
            self.invoice, self.po, []
        )

        self.assertEqual(result["status"], "MATCH")

    def test_missing_supplier(self):
        del self.invoice["vendor"]

        result = audit_invoice(
            self.invoice, self.po, []
        )

        self.assertIn(
            "INVOICE_INVALID_SUPPLIER",
            self.codes(result),
        )

        self.assertEqual(
            result["business_controls"]["duplicate_status"],
            "NOT_VERIFIED",
        )

    def test_duplicate_invoice(self):
        history = [deepcopy(self.invoice)]

        result = audit_invoice(
            self.invoice, self.po, history
        )

        self.assertEqual(
            self.codes(result),
            {"DUPLICATE_INVOICE"},
        )

        self.assertEqual(
            result["business_controls"]["duplicate_status"],
            "DUPLICATE_CANDIDATE",
        )

    def test_duplicate_normalization(self):
        history = [{
            "vendor": " acme parts ",
            "document_id": " inv-1042 ",
        }]

        result = audit_invoice(
            self.invoice, self.po, history
        )

        self.assertIn(
            "DUPLICATE_INVOICE",
            self.codes(result),
        )

    def test_same_id_different_supplier(self):
        history = [{
            "vendor": "Nova Supplies",
            "document_id": "INV-1042",
        }]

        result = audit_invoice(
            self.invoice, self.po, history
        )

        self.assertEqual(result["status"], "MATCH")

        self.assertEqual(
            result["business_controls"]["duplicate_status"],
            "NO_MATCH_IN_HISTORY",
        )

    def test_different_id_same_supplier(self):
        history = [{
            "vendor": "Acme Parts",
            "document_id": "INV-1041",
        }]

        result = audit_invoice(
            self.invoice, self.po, history
        )

        self.assertEqual(result["status"], "MATCH")

    def test_missing_invoice_id(self):
        del self.invoice["document_id"]

        result = audit_invoice(
            self.invoice, self.po, []
        )

        self.assertIn(
            "INVOICE_INVALID_DOCUMENT_ID",
            self.codes(result),
        )

    def test_unavailable_history(self):
        result = audit_invoice(
            self.invoice, self.po
        )

        self.assertIn(
            "INVOICE_HISTORY_UNAVAILABLE",
            self.codes(result),
        )

        self.assertEqual(
            result["business_controls"]["duplicate_status"],
            "NOT_VERIFIED",
        )

    def test_invalid_history_record(self):
        history = [{"vendor": "Acme Parts"}]

        result = audit_invoice(
            self.invoice, self.po, history
        )

        self.assertIn(
            "INVALID_HISTORY_RECORD",
            self.codes(result),
        )

        self.assertEqual(
            result["business_controls"]["duplicate_status"],
            "NOT_VERIFIED",
        )

    def test_multiple_duplicate_matches(self):
        history = [
            deepcopy(self.invoice),
            deepcopy(self.invoice),
        ]

        result = audit_invoice(
            self.invoice, self.po, history
        )

        matches = result["business_controls"][
            "duplicate_matches"
        ]

        self.assertEqual(len(matches), 2)

    def test_duplicate_with_invalid_history_record(self):
        history = [
            deepcopy(self.invoice),
            {},
        ]

        result = audit_invoice(
            self.invoice, self.po, history
        )

        self.assertEqual(
            self.codes(result),
            {
                "DUPLICATE_INVOICE",
                "INVALID_HISTORY_RECORD",
            },
        )

    def test_combined_financial_business_exceptions(self):
        self.invoice["total"] = "380.00"
        self.invoice["vendor"] = "Nova Supplies"

        history = [deepcopy(self.invoice)]

        result = audit_invoice(
            self.invoice, self.po, history
        )

        self.assertEqual(
            self.codes(result),
            {
                "INVOICE_ARITHMETIC_MISMATCH",
                "PO_TOTAL_MISMATCH",
                "PO_SUPPLIER_MISMATCH",
                "DUPLICATE_INVOICE",
            },
        )

        financial_exceptions = [
            item for item in result["exceptions"]
            if item["difference"] is not None
        ]

        for item in financial_exceptions:
            self.assertEqual(
                item["difference"],
                Decimal("20.00"),
            )

        self.assertTrue(result["human_review_required"])
        self.assertFalse(result["payment_authorized"])

    def test_history_evidence_preserved(self):
        history = [deepcopy(self.invoice)]
        original = deepcopy(history)

        result = audit_invoice(
            self.invoice, self.po, history
        )

        record = result["business_controls"][
            "duplicate_matches"
        ][0]["record"]

        self.assertEqual(record, original[0])
        self.assertIsNot(record, history[0])
        self.assertEqual(history, original)


if __name__ == "__main__":
    unittest.main()
