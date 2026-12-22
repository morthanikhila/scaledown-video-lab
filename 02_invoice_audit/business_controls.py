
"""Business controls for synthetic invoice reconciliation."""

from copy import deepcopy

from reconciliation_engine import reconcile_financials


class BusinessValidationError(ValueError):
    """Raised when a business identifier is invalid."""


def normalize_supplier(value: object) -> str:
    """Normalize supplier case and whitespace."""

    if not isinstance(value, str):
        raise BusinessValidationError(
            "Supplier must be a string"
        )

    normalized = " ".join(value.split()).casefold()

    if not normalized or len(normalized) > 256:
        raise BusinessValidationError(
            "Invalid supplier name"
        )

    return normalized


def normalize_invoice_id(value: object) -> str:
    """Normalize invoice ID without removing punctuation."""

    if not isinstance(value, str):
        raise BusinessValidationError(
            "Invoice ID must be a string"
        )

    normalized = value.strip().casefold()

    if not normalized or len(normalized) > 128:
        raise BusinessValidationError(
            "Invalid invoice ID"
        )

    if any(character.isspace() for character in normalized):
        raise BusinessValidationError(
            "Invoice ID contains internal whitespace"
        )

    return normalized


def invoice_key(document: dict) -> tuple[str, str]:
    """Build a supplier-scoped invoice identity."""

    return (
        normalize_supplier(document.get("vendor")),
        normalize_invoice_id(document.get("document_id")),
    )


def audit_invoice(
    invoice: dict,
    po: dict,
    invoice_history: list[dict] | None = None,
) -> dict:
    """Combine financial and business validation controls."""

    result = reconcile_financials(invoice, po)

    exceptions = result["exceptions"]

    def add_exception(code, field, actual, expected):
        exceptions.append({
            "code": code,
            "field": field,
            "actual": actual,
            "expected": expected,
            "difference": None,
        })

    suppliers = {}

    for name, document in (
        ("invoice", invoice),
        ("po", po),
    ):
        try:
            suppliers[name] = normalize_supplier(
                document.get("vendor")
            )

        except BusinessValidationError as exc:
            add_exception(
                f"{name.upper()}_INVALID_SUPPLIER",
                "vendor",
                document.get("vendor"),
                str(exc),
            )

    if {"invoice", "po"}.issubset(suppliers):

        if suppliers["invoice"] != suppliers["po"]:
            add_exception(
                "PO_SUPPLIER_MISMATCH",
                "vendor",
                invoice.get("vendor"),
                po.get("vendor"),
            )

    current_key = None

    try:
        normalized_id = normalize_invoice_id(
            invoice.get("document_id")
        )

        if "invoice" in suppliers:
            current_key = (
                suppliers["invoice"],
                normalized_id,
            )

    except BusinessValidationError as exc:
        add_exception(
            "INVOICE_INVALID_DOCUMENT_ID",
            "document_id",
            invoice.get("document_id"),
            str(exc),
        )

    duplicate_matches = []
    history_valid = isinstance(invoice_history, list)

    if not history_valid:
        add_exception(
            "INVOICE_HISTORY_UNAVAILABLE",
            "invoice_history",
            None,
            "Valid invoice history list",
        )

    else:
        for index, record in enumerate(invoice_history):

            try:
                if not isinstance(record, dict):
                    raise BusinessValidationError(
                        "History record must be a dictionary"
                    )

                historical_key = invoice_key(record)

            except BusinessValidationError as exc:
                history_valid = False

                add_exception(
                    "INVALID_HISTORY_RECORD",
                    "invoice_history",
                    {"index": index},
                    str(exc),
                )

                continue

            if current_key is not None:
                if historical_key == current_key:
                    duplicate_matches.append({
                        "history_index": index,
                        "record": deepcopy(record),
                    })

    if duplicate_matches:
        duplicate_status = "DUPLICATE_CANDIDATE"

        add_exception(
            "DUPLICATE_INVOICE",
            "document_id",
            invoice.get("document_id"),
            "Unique invoice ID within supplier history",
        )

    elif not history_valid or current_key is None:
        duplicate_status = "NOT_VERIFIED"

    else:
        duplicate_status = "NO_MATCH_IN_HISTORY"

    result["business_controls"] = {
        "normalized_suppliers": suppliers,
        "invoice_key": current_key,
        "duplicate_status": duplicate_status,
        "duplicate_matches": duplicate_matches,
        "history_valid": history_valid,
    }

    result["status"] = (
        "EXCEPTION" if exceptions else "MATCH"
    )

    result["human_review_required"] = True
    result["payment_authorized"] = False

    return result
