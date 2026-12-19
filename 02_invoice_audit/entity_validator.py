
"""
Multiple-entity validation for Project 02.

Detects missing, unique, repeated and conflicting
extraction values without discarding source evidence.
"""

from extraction_schema import (
    REQUIRED_PO_FIELDS,
    REQUIRED_INVOICE_FIELDS,
)

from response_validator import (
    validate_response_structure,
)


def validate_entities(
    response: dict,
    document_type: str,
) -> dict:
    """Evaluate entity cardinality for required fields."""

    if document_type == "po":
        required_fields = REQUIRED_PO_FIELDS

    elif document_type == "invoice":
        required_fields = REQUIRED_INVOICE_FIELDS

    else:
        raise ValueError("Unsupported document type")

    structure = validate_response_structure(response)

    if not structure["valid"]:
        return {
            "valid": False,
            "fields": {},
            "issues": ["INVALID_RESPONSE_STRUCTURE"],
            "review_required": True,
        }

    fields = {}
    issues = []

    for field in required_fields:

        matching_entities = [
            entity
            for entity in response["entities"]
            if entity["type"] == field
        ]

        values = [
            entity["text"]
            for entity in matching_entities
        ]

        distinct_values = list(dict.fromkeys(values))

        if not values:
            status = "MISSING"

        elif len(values) == 1:
            status = "UNIQUE"

        elif len(distinct_values) == 1:
            status = "REPEATED"

        else:
            status = "CONFLICTING"

        if status != "UNIQUE":
            issues.append(f"{field}:{status}")

        fields[field] = {
            "status": status,
            "occurrences": len(values),
            "distinct_count": len(distinct_values),
            "values": values,
            "distinct_values": distinct_values,
            "entities": matching_entities,
            "resolved_value": (
                values[0]
                if status == "UNIQUE"
                else None
            ),
        }

    return {
        "valid": not issues,
        "fields": fields,
        "issues": issues,
        "review_required": bool(issues),
    }


if __name__ == "__main__":

    base_entities = [
        {"type": "vendor", "text": "Acme Parts"},
        {"type": "document_id", "text": "INV-1042"},
        {"type": "quantity", "text": "3"},
        {"type": "unit_price", "text": "$120.00"},
        {"type": "currency", "text": "USD"},
        {"type": "po_reference", "text": "PO-227"},
    ]

    test_cases = [
        (
            "Single total",
            ["$380.00"],
            "UNIQUE",
            False,
        ),
        (
            "Missing total",
            [],
            "MISSING",
            True,
        ),
        (
            "Repeated identical total",
            ["$380.00", "$380.00"],
            "REPEATED",
            True,
        ),
        (
            "Conflicting totals",
            ["$360.00", "$380.00"],
            "CONFLICTING",
            True,
        ),
        (
            "Three total occurrences",
            ["$380.00", "$380.00", "$360.00"],
            "CONFLICTING",
            True,
        ),
        (
            "Different monetary formatting",
            ["$380.00", "380.00"],
            "CONFLICTING",
            True,
        ),
    ]

    passed = 0

    print("=== MULTIPLE-ENTITY VALIDATION ===")

    for (
        name,
        totals,
        expected_status,
        expected_review,
    ) in test_cases:

        response = {
            "entities": base_entities + [
                {"type": "total", "text": value}
                for value in totals
            ]
        }

        result = validate_entities(response, "invoice")

        total_field = result["fields"]["total"]

        expected_resolved = (
            totals[0]
            if expected_status == "UNIQUE"
            else None
        )

        success = (
            total_field["status"] == expected_status
            and result["review_required"] == expected_review
            and result["valid"] == (not expected_review)
            and total_field["values"] == totals
            and total_field["occurrences"] == len(totals)
            and total_field["distinct_count"]
            == len(set(totals))
            and total_field["resolved_value"]
            == expected_resolved
        )

        if success:
            passed += 1

        status = "PASS" if success else "FAIL"

        print(f"\n{status} | {name}")
        print("  Values:", total_field["values"])
        print("  Occurrences:", total_field["occurrences"])
        print("  Distinct values:", total_field["distinct_count"])
        print("  Classification:", total_field["status"])
        print("  Resolved value:", total_field["resolved_value"])
        print("  Review required:", result["review_required"])

    malformed = validate_entities(
        {"entities": "invalid"},
        "invoice",
    )

    success = (
        malformed["valid"] is False
        and malformed["review_required"] is True
        and malformed["issues"]
        == ["INVALID_RESPONSE_STRUCTURE"]
    )

    if success:
        passed += 1

    status = "PASS" if success else "FAIL"
    print(f"\n{status} | Malformed response")

    total = len(test_cases) + 1
    failed = total - passed

    print("\n=== ENTITY VALIDATION TEST SUMMARY ===")
    print("Total cases:", total)
    print("Passed:", passed)
    print("Failed:", failed)
    print("Live API requests: 0")

    if failed:
        raise SystemExit(1)

    print("All multiple-entity checks passed.")
