
"""Offline tests for deterministic financial normalization."""

import unittest
from decimal import Decimal

from financial_validator import (
    FinancialValidationError,
    normalize_money,
    normalize_quantity,
    normalize_currency,
)


class TestFinancialValidator(unittest.TestCase):

    def test_valid_money(self):
        cases = [
            ("120.00", "120.00"),
            ("$380.00", "380.00"),
            ("USD 360.00", "360.00"),
            ("1,200.50", "1200.50"),
            ("0.10", "0.10"),
            ("0", "0"),
            ("120", "120"),
            ("120.5", "120.5"),
            ("  $380.00  ", "380.00"),
            ("999999999999.99", "999999999999.99"),
        ]

        for raw, expected in cases:
            with self.subTest(raw=raw):
                result = normalize_money(raw)
                self.assertIsInstance(result, Decimal)
                self.assertEqual(result, Decimal(expected))

    def test_invalid_money(self):
        cases = [
            None,
            "",
            " ",
            "abc",
            "NaN",
            "Infinity",
            "-120.00",
            "120.005",
            "12,00.50",
            "1,,200.00",
            "1e3",
            "EUR 120.00",
            "120 USD",
            "1000000000000.00",
            "9" * 65,
            120,
            True,
            Decimal("120.00"),
            120.0,
        ]

        for raw in cases:
            with self.subTest(raw=raw):
                with self.assertRaises(FinancialValidationError):
                    normalize_money(raw)

    def test_valid_quantity(self):
        cases = [
            ("3", "3"),
            ("1", "1"),
            (" 3 ", "3"),
            ("999999999", "999999999"),
        ]

        for raw, expected in cases:
            with self.subTest(raw=raw):
                result = normalize_quantity(raw)
                self.assertIsInstance(result, Decimal)
                self.assertEqual(result, Decimal(expected))

    def test_invalid_quantity(self):
        cases = [
            None,
            "",
            "0",
            "-3",
            "3.5",
            "3.0",
            "three",
            "NaN",
            "Infinity",
            "1000000000",
            "9" * 33,
            True,
            3,
            3.0,
        ]

        for raw in cases:
            with self.subTest(raw=raw):
                with self.assertRaises(FinancialValidationError):
                    normalize_quantity(raw)

    def test_valid_currency(self):
        for raw in ["USD", "usd", " USD "]:
            with self.subTest(raw=raw):
                self.assertEqual(normalize_currency(raw), "USD")

    def test_invalid_currency(self):
        for raw in [None, "", "EUR", "INR", "$", 123]:
            with self.subTest(raw=raw):
                with self.assertRaises(FinancialValidationError):
                    normalize_currency(raw)

    def test_exact_decimal_arithmetic(self):
        result = normalize_money("0.10") + normalize_money("0.20")

        self.assertEqual(result, Decimal("0.30"))

    def test_synthetic_financial_scenario(self):
        quantity = normalize_quantity("3")
        unit_price = normalize_money("120.00")
        invoice_total = normalize_money("380.00")
        po_total = normalize_money("360.00")

        calculated_total = quantity * unit_price

        self.assertEqual(calculated_total, Decimal("360.00"))
        self.assertEqual(calculated_total, po_total)
        self.assertEqual(
            invoice_total - calculated_total,
            Decimal("20.00"),
        )
        self.assertEqual(
            invoice_total - po_total,
            Decimal("20.00"),
        )

    def test_source_value_preserved(self):
        raw = "  $1,200.50  "
        result = normalize_money(raw)

        self.assertEqual(raw, "  $1,200.50  ")
        self.assertEqual(result, Decimal("1200.50"))


if __name__ == "__main__":
    unittest.main()
