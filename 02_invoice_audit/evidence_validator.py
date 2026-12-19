
"""
Confidence and source evidence validation
for Project 02 - AI Invoice Audit.

Uncertain or unsupported extraction values
must be routed to human review.
"""

from decimal import Decimal, InvalidOperation

from response_validator import (
    validate_response_structure,
)


CONFIDENCE_THRESHOLD = Decimal("0.90")


def parse_confidence(value: object) -> Decimal | None:
    """Parse a finite confidence score between 0 and 1."""

    if isinstance(value, bool):
        return None

    if not isinstance(value, (int, float, str, Decimal)):
        return None

    try:
        score = Decimal(str(value))

    except (InvalidOperation, ValueError):
        return None

    if not score.is_finite():
        return None

    if not Decimal("0") <= score <= Decimal("1"):
        return None

    return score


def validate_evidence(
    response: dict,
    source_text: str,
) -> dict:
    """Validate confidence and literal source evidence."""

    structure = validate_response_structure(response)

    if not structure["valid"]:
        return {
            "valid": False,
            "issues": ["INVALID_RESPONSE_STRUCTURE"],
            "entities": [],
            "review_required": True,
        }

    if not source_text.strip():
        return {
            "valid": False,
            "issues": ["EMPTY_SOURCE_DOCUMENT"],
            "entities": [],
            "review_required": True,
        }

    if not response["entities"]:
        return {
            "valid": False,
            "issues": ["NO_ENTITIES"],
            "entities": [],
            "review_required": True,
        }

    issues = []
    entity_results = []

    for index, entity in enumerate(response["entities"]):

        field = entity["type"]
        text = entity["text"]

        entity_issues = []

        score = parse_confidence(
            entity.get("confidence")
        )

        if "confidence" not in entity:
            entity_issues.append("MISSING_CONFIDENCE")

        elif score is None:
            entity_issues.append("INVALID_CONFIDENCE")

        elif score < CONFIDENCE_THRESHOLD:
            entity_issues.append("LOW_CONFIDENCE")

        grounded = text in source_text

        if not grounded:
            entity_issues.append(
                "TEXT_NOT_FOUND_IN_SOURCE"
            )

        for issue in entity_issues:
            issues.append(
                f"{field}[{index}]:{issue}"
            )

        entity_results.append({
            "field": field,
            "text": text,
            "confidence": (
                str(score)
                if score is not None
                else None
            ),
            "grounded": grounded,
            "issues": entity_issues,
            "original_entity": entity,
            "review_required": bool(entity_issues),
        })

    return {
        "valid": not issues,
        "issues": issues,
        "entities": entity_results,
        "review_required": bool(issues),
    }


if __name__ == "__main__":

    source = (
        "Invoice: INV-1042\n"
        "Vendor: Acme Parts\n"
        "Quantity: 3\n"
        "Unit Price: $120.00\n"
        "Total: $380.00\n"
        "Currency: USD\n"
        "PO Reference: PO-227"
    )

    test_cases = [
        (
            "High confidence and grounded",
            {"type": "total", "text": "$380.00",
             "confidence": "0.98"},
            [],
        ),
        (
            "Low confidence",
            {"type": "total", "text": "$380.00",
             "confidence": "0.65"},
            ["LOW_CONFIDENCE"],
        ),
        (
            "High confidence but unsupported",
            {"type": "total", "text": "$480.00",
             "confidence": "0.99"},
            ["TEXT_NOT_FOUND_IN_SOURCE"],
        ),
        (
            "Missing confidence",
            {"type": "total", "text": "$380.00"},
            ["MISSING_CONFIDENCE"],
        ),
        (
            "Invalid confidence above one",
            {"type": "total", "text": "$380.00",
             "confidence": "1.50"},
            ["INVALID_CONFIDENCE"],
        ),
        (
            "Invalid confidence below zero",
            {"type": "total", "text": "$380.00",
             "confidence": "-0.20"},
            ["INVALID_CONFIDENCE"],
        ),
        (
            "Non-numeric confidence",
            {"type": "total", "text": "$380.00",
             "confidence": "unknown"},
            ["INVALID_CONFIDENCE"],
        ),
        (
            "Threshold boundary",
            {"type": "total", "text": "$380.00",
             "confidence": "0.90"},
            [],
        ),
        (
            "NaN confidence",
            {"type": "total", "text": "$380.00",
             "confidence": "NaN"},
            ["INVALID_CONFIDENCE"],
        ),
        (
            "Boolean confidence",
            {"type": "total", "text": "$380.00",
             "confidence": True},
            ["INVALID_CONFIDENCE"],
        ),
        (
            "Low confidence and unsupported",
            {"type": "total", "text": "$480.00",
             "confidence": "0.40"},
            [
                "LOW_CONFIDENCE",
                "TEXT_NOT_FOUND_IN_SOURCE",
            ],
        ),
    ]

    passed = 0

    print("=== CONFIDENCE AND EVIDENCE VALIDATION ===")
    print("Confidence threshold:", CONFIDENCE_THRESHOLD)

    for name, entity, expected_issues in test_cases:

        result = validate_evidence(
            {"entities": [entity]},
            source,
        )

        actual_issues = result["entities"][0]["issues"]

        success = (
            actual_issues == expected_issues
            and result["review_required"]
            == bool(expected_issues)
            and result["valid"]
            == (not expected_issues)
        )

        if success:
            passed += 1

        status = "PASS" if success else "FAIL"

        print(f"\n{status} | {name}")
        print("  Issues:", actual_issues)
        print("  Review required:", result["review_required"])

    additional_cases = [
        (
            "Empty entities",
            {"entities": []},
            source,
            ["NO_ENTITIES"],
        ),
        (
            "Malformed response",
            {"entities": "invalid"},
            source,
            ["INVALID_RESPONSE_STRUCTURE"],
        ),
        (
            "Empty source document",
            {
                "entities": [
                    {
                        "type": "total",
                        "text": "$380.00",
                        "confidence": "0.98",
                    }
                ]
            },
            "",
            ["EMPTY_SOURCE_DOCUMENT"],
        ),
    ]

    for name, response, text, expected in additional_cases:

        result = validate_evidence(response, text)

        success = (
            result["issues"] == expected
            and result["review_required"] is True
            and result["valid"] is False
        )

        if success:
            passed += 1

        status = "PASS" if success else "FAIL"
        print(f"\n{status} | {name}")

    total = len(test_cases) + len(additional_cases)
    failed = total - passed

    print("\n=== EVIDENCE VALIDATION TEST SUMMARY ===")
    print("Total cases:", total)
    print("Passed:", passed)
    print("Failed:", failed)
    print("Live API requests: 0")

    if failed:
        raise SystemExit(1)

    print("All confidence and evidence checks passed.")
