
"""Offline regression tests for financial reconciliation."""

import unittest
from copy import deepcopy
from decimal import Decimal, localcontext

from reconciliation_engine import reconcile_financials


class TestReconciliationEngine(unittest.TestCase):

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

    def exception_codes(self, result):
        return {
            item["code"]
            for item in result["exceptions"]
        }

    def test_exact_match(self):
        result = reconcile_financials(self.invoice, self.po)

        self.assertEqual(result["status"], "MATCH")
        self.assertEqual(result["exceptions"], [])
        self.assertTrue(result["human_review_required"])
        self.assertFalse(result["payment_authorized"])

    def test_invoice_total_mismatch(self):
        self.invoice["total"] = "380.00"

        result = reconcile_financials(self.invoice, self.po)

        self.assertEqual(result["status"], "EXCEPTION")

        self.assertEqual(
            self.exception_codes(result),
            {
                "INVOICE_ARITHMETIC_MISMATCH",
                "PO_TOTAL_MISMATCH",
            },
        )

        for exception in result["exceptions"]:
            self.assertEqual(
                exception["difference"],
                Decimal("20.00"),
            )

        self.assertTrue(result["human_review_required"])
        self.assertFalse(result["payment_authorized"])

    def test_quantity_mismatch(self):
        self.invoice["quantity"] = "4"
        self.invoice["total"] = "480.00"

        result = reconcile_financials(self.invoice, self.po)

        self.assertEqual(
            self.exception_codes(result),
            {
                "PO_QUANTITY_MISMATCH",
                "PO_TOTAL_MISMATCH",
            },
        )

    def test_unit_price_mismatch(self):
        self.invoice["unit_price"] = "130.00"
        self.invoice["total"] = "390.00"

        result = reconcile_financials(self.invoice, self.po)

        self.assertEqual(
            self.exception_codes(result),
            {
                "PO_UNIT_PRICE_MISMATCH",
                "PO_TOTAL_MISMATCH",
            },
        )

    def test_po_arithmetic_mismatch(self):
        self.po["total"] = "350.00"

        result = reconcile_financials(self.invoice, self.po)

        self.assertEqual(
            self.exception_codes(result),
            {
                "PO_ARITHMETIC_MISMATCH",
                "PO_TOTAL_MISMATCH",
            },
        )

    def test_missing_unit_price(self):
        del self.invoice["unit_price"]

        result = reconcile_financials(self.invoice, self.po)

        self.assertEqual(
            self.exception_codes(result),
            {"INVOICE_INVALID_UNIT_PRICE"},
        )

        self.assertNotIn(
            "invoice",
            result["calculated_totals"],
        )

        self.assertTrue(result["human_review_required"])

    def test_invalid_total(self):
        self.invoice["total"] = "NaN"

        result = reconcile_financials(self.invoice, self.po)

        self.assertEqual(
            self.exception_codes(result),
            {"INVOICE_INVALID_TOTAL"},
        )

    def test_unsupported_currency(self):
        self.invoice["currency"] = "EUR"
        self.invoice["total"] = "380.00"

        result = reconcile_financials(self.invoice, self.po)

        self.assertEqual(
            self.exception_codes(result),
            {"INVOICE_INVALID_CURRENCY"},
        )

        self.assertNotIn(
            "invoice",
            result["calculated_totals"],
        )

    def test_source_values_preserved(self):
        self.invoice["unit_price"] = "$120.00"

        original_invoice = deepcopy(self.invoice)
        original_po = deepcopy(self.po)

        result = reconcile_financials(self.invoice, self.po)

        self.assertEqual(self.invoice, original_invoice)
        self.assertEqual(self.po, original_po)

        self.assertEqual(
            result["source_values"]["invoice"],
            original_invoice,
        )

        self.assertIsNot(
            result["source_values"]["invoice"],
            self.invoice,
        )

    def test_decimal_precision(self):
        self.invoice.update({
            "quantity": "3",
            "unit_price": "0.10",
            "total": "0.30",
        })

        self.po.update({
            "quantity": "3",
            "unit_price": "0.10",
            "total": "0.30",
        })

        result = reconcile_financials(self.invoice, self.po)

        self.assertEqual(result["status"], "MATCH")

        self.assertEqual(
            result["calculated_totals"]["invoice"],
            Decimal("0.30"),
        )

    def test_independent_arithmetic_precision(self):
        with localcontext() as context:
            context.prec = 2

            result = reconcile_financials(
                self.invoice,
                self.po,
            )

        self.assertEqual(result["status"], "MATCH")

        self.assertEqual(
            result["calculated_totals"]["invoice"],
            Decimal("360.00"),
        )

    def test_negative_discrepancy(self):
        self.invoice["total"] = "340.00"

        result = reconcile_financials(self.invoice, self.po)

        for exception in result["exceptions"]:
            self.assertEqual(
                exception["difference"],
                Decimal("-20.00"),
            )


if __name__ == "__main__":
    unittest.main()
