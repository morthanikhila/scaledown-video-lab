
"""
Integrated validation pipeline for Project 02.

Combines independent validation controls and
enforces a centralized human-review gate.

This module does not authorize payments.
"""

from response_validator import (
    validate_response_structure,
)

from field_validator import (
    validate_required_fields,
)

from entity_validator import (
    validate_entities,
)

from evidence_validator import (
    validate_evidence,
)


def validate_document(
    response: dict,
    document_type: str,
    source_text: str,
) -> dict:
    """Execute the integrated validation pipeline."""

    if document_type not in ("po", "invoice"):
        raise ValueError("Unsupported document type")

    checks = {}
    issues = []

    structure = validate_response_structure(response)

    checks["structure"] = structure

    if not structure["valid"]:

        issues.append("INVALID_RESPONSE_STRUCTURE")

        return {
            "document_type": document_type,
            "status": "HUMAN_REVIEW_REQUIRED",
            "review_required": True,
            "checks": checks,
            "issues": issues,
            "resolved_fields": {},
            "payment_authorized": False,
        }

    completeness = validate_required_fields(
        response,
        document_type,
    )

    checks["completeness"] = completeness

    for field in completeness["missing_fields"]:
        issues.append(f"MISSING_FIELD:{field}")

    cardinality = validate_entities(
        response,
        document_type,
    )

    checks["cardinality"] = cardinality

    for issue in cardinality["issues"]:
        issues.append(f"ENTITY:{issue}")

    evidence = validate_evidence(
        response,
        source_text,
    )

    checks["evidence"] = evidence

    for issue in evidence["issues"]:
        issues.append(f"EVIDENCE:{issue}")

    review_required = any([
        not structure["valid"],
        completeness["review_required"],
        cardinality["review_required"],
        evidence["review_required"],
    ])

    resolved_fields = {}

    if not review_required:

        resolved_fields = {
            field: details["resolved_value"]
            for field, details
            in cardinality["fields"].items()
        }

    return {
        "document_type": document_type,
        "status": (
            "HUMAN_REVIEW_REQUIRED"
            if review_required
            else "READY_FOR_RECONCILIATION"
        ),
        "review_required": review_required,
        "checks": checks,
        "issues": issues,
        "resolved_fields": resolved_fields,
        "payment_authorized": False,
    }


if __name__ == "__main__":

    from copy import deepcopy

    source = (
        "Invoice: INV-1042\n"
        "Vendor: Acme Parts\n"
        "Quantity: 3\n"
        "Unit Price: $120.00\n"
        "Total: $380.00\n"
        "Currency: USD\n"
        "PO Reference: PO-227"
    )

    base_response = {
        "entities": [
            {
                "type": field,
                "text": value,
                "confidence": "0.98",
            }
            for field, value in [
                ("vendor", "Acme Parts"),
                ("document_id", "INV-1042"),
                ("quantity", "3"),
                ("unit_price", "$120.00"),
                ("total", "$380.00"),
                ("currency", "USD"),
                ("po_reference", "PO-227"),
            ]
        ]
    }

    missing_price = deepcopy(base_response)

    missing_price["entities"] = [
        entity
        for entity in missing_price["entities"]
        if entity["type"] != "unit_price"
    ]

    conflicting_total = deepcopy(base_response)

    conflicting_total["entities"].append({
        "type": "total",
        "text": "$360.00",
        "confidence": "0.98",
    })

    low_confidence = deepcopy(base_response)

    low_confidence["entities"][4]["confidence"] = "0.60"

    unsupported_total = deepcopy(base_response)

    unsupported_total["entities"][4]["text"] = "$480.00"

    repeated_total = deepcopy(base_response)

    repeated_total["entities"].append({
        "type": "total",
        "text": "$380.00",
        "confidence": "0.98",
    })

    missing_confidence = deepcopy(base_response)

    del missing_confidence["entities"][4]["confidence"]

    test_cases = [
        (
            "Complete grounded invoice",
            base_response,
            source,
            False,
            None,
        ),
        (
            "Missing unit price",
            missing_price,
            source,
            True,
            "MISSING_FIELD:unit_price",
        ),
        (
            "Conflicting totals",
            conflicting_total,
            source,
            True,
            "ENTITY:total:CONFLICTING",
        ),
        (
            "Low confidence total",
            low_confidence,
            source,
            True,
            "EVIDENCE:total[4]:LOW_CONFIDENCE",
        ),
        (
            "Unsupported total",
            unsupported_total,
            source,
            True,
            "EVIDENCE:total[4]:TEXT_NOT_FOUND_IN_SOURCE",
        ),
        (
            "Repeated total",
            repeated_total,
            source,
            True,
            "ENTITY:total:REPEATED",
        ),
        (
            "Missing confidence",
            missing_confidence,
            source,
            True,
            "EVIDENCE:total[4]:MISSING_CONFIDENCE",
        ),
        (
            "Empty entities",
            {"entities": []},
            source,
            True,
            "EVIDENCE:NO_ENTITIES",
        ),
        (
            "Malformed response",
            {"entities": "invalid"},
            source,
            True,
            "INVALID_RESPONSE_STRUCTURE",
        ),
        (
            "Empty source",
            base_response,
            "",
            True,
            "EVIDENCE:EMPTY_SOURCE_DOCUMENT",
        ),
    ]

    passed = 0

    print("=== INTEGRATED VALIDATION PIPELINE ===")

    for (
        name,
        response,
        source_text,
        expected_review,
        expected_issue,
    ) in test_cases:

        original_response = deepcopy(response)

        result = validate_document(
            response,
            "invoice",
            source_text,
        )

        expected_status = (
            "HUMAN_REVIEW_REQUIRED"
            if expected_review
            else "READY_FOR_RECONCILIATION"
        )

        issue_check = (
            expected_issue in result["issues"]
            if expected_issue is not None
            else not result["issues"]
        )

        resolved_check = (
            not result["resolved_fields"]
            if expected_review
            else result["resolved_fields"] == {
                entity["type"]: entity["text"]
                for entity in base_response["entities"]
            }
        )

        success = (
            result["review_required"] == expected_review
            and result["status"] == expected_status
            and result["payment_authorized"] is False
            and issue_check
            and resolved_check
            and response == original_response
        )

        if success:
            passed += 1

        status = "PASS" if success else "FAIL"

        print(f"\n{status} | {name}")
        print("  Pipeline status:", result["status"])
        print("  Review required:", result["review_required"])
        print("  Issues:", result["issues"])
        print("  Payment authorized:",
              result["payment_authorized"])

    total = len(test_cases)
    failed = total - passed

    print("\n=== INTEGRATION TEST SUMMARY ===")
    print("Total cases:", total)
    print("Passed:", passed)
    print("Failed:", failed)
    print("Live API requests: 0")

    if failed:
        raise SystemExit(1)

    print("All integrated validation checks passed.")
