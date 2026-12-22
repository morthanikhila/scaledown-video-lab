
"""Deterministic reconciliation for synthetic single-line USD invoices."""

from copy import deepcopy
from decimal import Decimal, localcontext

from financial_validator import (
    FinancialValidationError,
    normalize_money,
    normalize_quantity,
    normalize_currency,
)


def reconcile_financials(invoice: dict, po: dict) -> dict:
    """Compare financial fields without modifying source values."""

    exceptions = []
    normalized = {}
    calculated_totals = {}

    source_values = {
        "invoice": deepcopy(invoice),
        "po": deepcopy(po),
    }

    validators = {
        "quantity": normalize_quantity,
        "unit_price": normalize_money,
        "total": normalize_money,
        "currency": normalize_currency,
    }

    def add_exception(code, field, actual, expected, difference=None):
        exceptions.append({
            "code": code,
            "field": field,
            "actual": actual,
            "expected": expected,
            "difference": difference,
        })

    for document_type, document in source_values.items():
        values = {}

        for field, validator in validators.items():
            raw = document.get(field)

            try:
                values[field] = validator(raw)

            except FinancialValidationError as exc:
                add_exception(
                    code=f"{document_type.upper()}_INVALID_{field.upper()}",
                    field=field,
                    actual=raw,
                    expected=str(exc),
                )

        normalized[document_type] = values

    # Explicit precision protects calculations from changes
    # to the caller's Decimal precision settings.
    with localcontext() as context:
        context.prec = 40

        for document_type, values in normalized.items():

            required = {"quantity", "unit_price", "currency"}

            if not required.issubset(values):
                continue

            calculated = (
                values["quantity"] * values["unit_price"]
            )

            calculated_totals[document_type] = calculated

            if "total" not in values:
                continue

            stated = values["total"]

            if stated != calculated:
                add_exception(
                    code=f"{document_type.upper()}_ARITHMETIC_MISMATCH",
                    field="total",
                    actual=stated,
                    expected=calculated,
                    difference=stated - calculated,
                )

        invoice_values = normalized["invoice"]
        po_values = normalized["po"]

        # Quantities can be compared independently of currency.
        if (
            "quantity" in invoice_values
            and "quantity" in po_values
        ):
            actual = invoice_values["quantity"]
            expected = po_values["quantity"]

            if actual != expected:
                add_exception(
                    code="PO_QUANTITY_MISMATCH",
                    field="quantity",
                    actual=actual,
                    expected=expected,
                    difference=actual - expected,
                )

        # Compare money only when both currencies are valid.
        currencies_valid = (
            invoice_values.get("currency") == "USD"
            and po_values.get("currency") == "USD"
        )

        if currencies_valid:
            for field in ("unit_price", "total"):

                if (
                    field not in invoice_values
                    or field not in po_values
                ):
                    continue

                actual = invoice_values[field]
                expected = po_values[field]

                if actual != expected:
                    add_exception(
                        code=f"PO_{field.upper()}_MISMATCH",
                        field=field,
                        actual=actual,
                        expected=expected,
                        difference=actual - expected,
                    )

    return {
        "status": "EXCEPTION" if exceptions else "MATCH",
        "source_values": source_values,
        "normalized_values": normalized,
        "calculated_totals": calculated_totals,
        "exceptions": exceptions,
        "human_review_required": True,
        "payment_authorized": False,
    }
