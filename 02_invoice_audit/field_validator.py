
"""
Business-field completeness validation
for Project 02 - AI Invoice Audit.
"""

from extraction_schema import (
    REQUIRED_PO_FIELDS,
    REQUIRED_INVOICE_FIELDS,
)

from response_validator import (
    validate_response_structure,
)


def validate_required_fields(
    response: dict,
    document_type: str,
) -> dict:
    """Check whether mandatory extraction fields exist."""

    if document_type == "po":
        required_fields = REQUIRED_PO_FIELDS

    elif document_type == "invoice":
        required_fields = REQUIRED_INVOICE_FIELDS

    else:
        raise ValueError("Unsupported document type")

    structure = validate_response_structure(response)

    if not structure["valid"]:
        return {
            "complete": False,
            "missing_fields": [],
            "present_fields": [],
            "review_required": True,
            "reason": "INVALID_RESPONSE_STRUCTURE",
        }

    present_types = {
        entity["type"]
        for entity in response["entities"]
    }

    present_fields = [
        field
        for field in required_fields
        if field in present_types
    ]

    missing_fields = [
        field
        for field in required_fields
        if field not in present_types
    ]

    return {
        "complete": not missing_fields,
        "missing_fields": missing_fields,
        "present_fields": present_fields,
        "review_required": bool(missing_fields),
        "reason": (
            "MISSING_REQUIRED_FIELDS"
            if missing_fields
            else "REQUIRED_FIELDS_PRESENT"
        ),
    }


if __name__ == "__main__":

    po_entities = [
        {"type": "vendor", "text": "Acme Parts"},
        {"type": "document_id", "text": "PO-227"},
        {"type": "quantity", "text": "3"},
        {"type": "unit_price", "text": "$120.00"},
        {"type": "total", "text": "$360.00"},
        {"type": "currency", "text": "USD"},
    ]

    invoice_entities = [
        {"type": "vendor", "text": "Acme Parts"},
        {"type": "document_id", "text": "INV-1042"},
        {"type": "quantity", "text": "3"},
        {"type": "unit_price", "text": "$120.00"},
        {"type": "total", "text": "$380.00"},
        {"type": "currency", "text": "USD"},
        {"type": "po_reference", "text": "PO-227"},
    ]

    test_cases = [
        (
            "Complete purchase order",
            {"entities": po_entities},
            "po",
            "REQUIRED_FIELDS_PRESENT",
            [],
        ),
        (
            "Complete invoice",
            {"entities": invoice_entities},
            "invoice",
            "REQUIRED_FIELDS_PRESENT",
            [],
        ),
        (
            "Missing unit price",
            {
                "entities": [
                    entity
                    for entity in invoice_entities
                    if entity["type"] != "unit_price"
                ]
            },
            "invoice",
            "MISSING_REQUIRED_FIELDS",
            ["unit_price"],
        ),
        (
            "Missing PO reference",
            {
                "entities": [
                    entity
                    for entity in invoice_entities
                    if entity["type"] != "po_reference"
                ]
            },
            "invoice",
            "MISSING_REQUIRED_FIELDS",
            ["po_reference"],
        ),
        (
            "Empty invoice entities",
            {"entities": []},
            "invoice",
            "MISSING_REQUIRED_FIELDS",
            list(REQUIRED_INVOICE_FIELDS),
        ),
        (
            "Malformed response",
            {"entities": "invalid"},
            "invoice",
            "INVALID_RESPONSE_STRUCTURE",
            [],
        ),
    ]

    passed = 0

    print("=== MANDATORY FIELD VALIDATION ===")

    for (
        name,
        response,
        document_type,
        expected_reason,
        expected_missing,
    ) in test_cases:

        result = validate_required_fields(
            response,
            document_type,
        )

        expected_complete = (
            expected_reason == "REQUIRED_FIELDS_PRESENT"
        )

        success = (
            result["reason"] == expected_reason
            and result["missing_fields"] == expected_missing
            and result["complete"] == expected_complete
            and result["review_required"]
            == (not expected_complete)
        )

        if success:
            passed += 1

        status = "PASS" if success else "FAIL"

        print(f"\n{status} | {name}")
        print("  Complete:", result["complete"])
        print("  Missing fields:", result["missing_fields"])
        print("  Review required:", result["review_required"])
        print("  Reason:", result["reason"])

    total = len(test_cases)
    failed = total - passed

    print("\n=== FIELD VALIDATION TEST SUMMARY ===")
    print("Total cases:", total)
    print("Passed:", passed)
    print("Failed:", failed)
    print("Live API requests: 0")

    if failed:
        raise SystemExit(1)

    print("All mandatory field checks passed.")
