
"""Integrate validated extraction with deterministic invoice auditing."""

import json
from copy import deepcopy
from decimal import Decimal

from validation_pipeline import validate_document

from business_controls import (
    audit_invoice,
    normalize_invoice_id,
    BusinessValidationError,
)


def run_integrated_audit(
    invoice_response: dict,
    po_response: dict,
    invoice_source: str,
    po_source: str,
    invoice_history: list[dict] | None = None,
) -> dict:
    """Run extraction validation before financial reconciliation."""

    invoice_validation = validate_document(
        invoice_response,
        "invoice",
        invoice_source,
    )

    po_validation = validate_document(
        po_response,
        "po",
        po_source,
    )

    validations = {
        "invoice": invoice_validation,
        "po": po_validation,
    }

    result = {
        "status": "HUMAN_REVIEW_REQUIRED",
        "reconciliation_executed": False,
        "extraction_validation": deepcopy(validations),
        "source_evidence": {
            "invoice": {
                "source_text": invoice_source,
                "extraction_response": deepcopy(
                    invoice_response
                ),
            },
            "po": {
                "source_text": po_source,
                "extraction_response": deepcopy(
                    po_response
                ),
            },
        },
        "audit_result": None,
        "review_reasons": [],
        "human_review_required": True,
        "payment_authorized": False,
    }

    # Fail closed if either document fails extraction validation.
    for document_type, validation in validations.items():

        ready = (
            validation.get("status")
            == "READY_FOR_RECONCILIATION"
            and validation.get("review_required") is False
            and validation.get("payment_authorized") is False
            and not validation.get("issues")
            and isinstance(
                validation.get("resolved_fields"),
                dict,
            )
            and bool(validation["resolved_fields"])
        )

        if not ready:
            result["review_reasons"].append(
                f"{document_type.upper()}:"
                "EXTRACTION_VALIDATION_FAILED"
            )

            for issue in validation.get("issues", []):
                result["review_reasons"].append(
                    f"{document_type.upper()}:{issue}"
                )

    if result["review_reasons"]:
        result["status"] = "EXTRACTION_BLOCKED"
        return result

    invoice = invoice_validation["resolved_fields"]
    po = po_validation["resolved_fields"]

    # Execute deterministic financial and business controls.
    audit_result = audit_invoice(
        invoice,
        po,
        invoice_history,
    )

    # Verify that the invoice references the supplied PO.
    reference = invoice.get("po_reference")
    po_id = po.get("document_id")

    try:
        normalized_reference = normalize_invoice_id(
            reference
        )

        normalized_po_id = normalize_invoice_id(
            po_id
        )

        if normalized_reference != normalized_po_id:
            audit_result["exceptions"].append({
                "code": "PO_REFERENCE_MISMATCH",
                "field": "po_reference",
                "actual": reference,
                "expected": po_id,
                "difference": None,
            })

    except BusinessValidationError as exc:
        audit_result["exceptions"].append({
            "code": "INVALID_PO_REFERENCE_OR_ID",
            "field": "po_reference",
            "actual": reference,
            "expected": po_id,
            "difference": None,
            "message": str(exc),
        })

    audit_result["status"] = (
        "EXCEPTION"
        if audit_result["exceptions"]
        else "MATCH"
    )

    result["reconciliation_executed"] = True
    result["audit_result"] = audit_result

    result["status"] = (
        "AUDIT_EXCEPTION"
        if audit_result["exceptions"]
        else "AUDIT_MATCH"
    )

    for exception in audit_result["exceptions"]:
        result["review_reasons"].append(
            exception["code"]
        )

    # A financial match is not payment approval.
    result["review_reasons"].append(
        "MANDATORY_HUMAN_APPROVAL"
    )

    return result


def serialize_audit_result(result: dict) -> str:
    """Serialize audit evidence without converting Decimal to float."""

    def encode_decimal(value):
        if isinstance(value, Decimal):
            if not value.is_finite():
                raise ValueError(
                    "Non-finite Decimal cannot be serialized"
                )

            return format(value, "f")

        raise TypeError(
            f"Unsupported JSON type: {type(value).__name__}"
        )

    return json.dumps(
        result,
        default=encode_decimal,
        indent=2,
        ensure_ascii=False,
        allow_nan=False,
    )
