
"""Deterministic financial normalization for synthetic USD invoices."""

import re
from decimal import Decimal, InvalidOperation


class FinancialValidationError(ValueError):
    """Raised when a financial value cannot be safely normalized."""


MONEY_PATTERN = re.compile(
    r"(?:USD[ ]+|\$)?"
    r"(?P<amount>"
    r"(?:[0-9]+|[0-9]{1,3}(?:,[0-9]{3})+)"
    r"(?:\.[0-9]{1,2})?"
    r")"
)

QUANTITY_PATTERN = re.compile(r"[0-9]+")

MAX_AMOUNT = Decimal("999999999999.99")
MAX_QUANTITY = Decimal("999999999")


def normalize_money(value: object) -> Decimal:
    """Normalize a non-negative USD amount without rounding."""

    if not isinstance(value, str):
        raise FinancialValidationError(
            "Money must be supplied as a string"
        )

    text = value.strip()

    if len(text) > 64:
        raise FinancialValidationError(
            "Money value exceeds supported length"
        )

    match = MONEY_PATTERN.fullmatch(text)

    if match is None:
        raise FinancialValidationError(
            "Invalid USD money format"
        )

    normalized = match.group("amount").replace(",", "")

    try:
        amount = Decimal(normalized)
    except InvalidOperation as exc:
        raise FinancialValidationError(
            "Invalid decimal amount"
        ) from exc

    if not amount.is_finite():
        raise FinancialValidationError(
            "Money must be finite"
        )

    if amount < Decimal("0") or amount > MAX_AMOUNT:
        raise FinancialValidationError(
            "Money outside supported range"
        )

    return amount


def normalize_quantity(value: object) -> Decimal:
    """Normalize a positive whole-number quantity."""

    if not isinstance(value, str):
        raise FinancialValidationError(
            "Quantity must be supplied as a string"
        )

    text = value.strip()

    if len(text) > 32:
        raise FinancialValidationError(
            "Quantity exceeds supported length"
        )

    if QUANTITY_PATTERN.fullmatch(text) is None:
        raise FinancialValidationError(
            "Quantity must be a whole number"
        )

    quantity = Decimal(text)

    if quantity <= Decimal("0") or quantity > MAX_QUANTITY:
        raise FinancialValidationError(
            "Quantity outside supported range"
        )

    return quantity


def normalize_currency(value: object) -> str:
    """Accept only the supported USD currency."""

    if not isinstance(value, str):
        raise FinancialValidationError(
            "Currency must be supplied as a string"
        )

    currency = value.strip().upper()

    if currency != "USD":
        raise FinancialValidationError(
            "Unsupported currency; expected USD"
        )

    return currency
