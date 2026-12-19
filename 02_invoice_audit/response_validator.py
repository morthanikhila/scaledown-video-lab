
"""
Response structure validation for Project 02.

Validates extraction responses before business-field
validation or financial reconciliation.
"""

from jsonschema import Draft202012Validator


RESPONSE_SCHEMA = {
    "type": "object",
    "required": ["entities"],
    "properties": {
        "entities": {
            "type": "array",
            "items": {
                "type": "object",
                "required": ["type", "text"],
                "properties": {
                    "type": {
                        "type": "string",
                        "minLength": 1,
                    },
                    "text": {
                        "type": "string",
                        "minLength": 1,
                        "pattern": r"\S",
                    },
                },
                "additionalProperties": True,
            },
        },
    },
    "additionalProperties": True,
}


Draft202012Validator.check_schema(RESPONSE_SCHEMA)

VALIDATOR = Draft202012Validator(RESPONSE_SCHEMA)


def validate_response_structure(response: object) -> dict:
    """Validate the extraction response structure."""

    errors = []

    for error in VALIDATOR.iter_errors(response):

        path = ".".join(
            str(part) for part in error.absolute_path
        )

        errors.append({
            "path": path or "$",
            "rule": error.validator,
            "message": error.message,
        })

    return {
        "valid": not errors,
        "errors": errors,
        "review_required": bool(errors),
    }


if __name__ == "__main__":

    test_cases = [
        (
            "Valid entity",
            {
                "entities": [
                    {"type": "total", "text": "$380.00"}
                ]
            },
            True,
        ),
        (
            "Empty entities",
            {"entities": []},
            True,
        ),
        (
            "Missing entities",
            {},
            False,
        ),
        (
            "Invalid entities type",
            {"entities": "invalid"},
            False,
        ),
        (
            "Missing entity text",
            {"entities": [{"type": "total"}]},
            False,
        ),
        (
            "Numeric entity text",
            {
                "entities": [
                    {"type": "total", "text": 380}
                ]
            },
            False,
        ),
        (
            "Whitespace-only text",
            {
                "entities": [
                    {"type": "total", "text": "   "}
                ]
            },
            False,
        ),
        (
            "Invalid entity item",
            {"entities": [None]},
            False,
        ),
        (
            "Invalid root response",
            [],
            False,
        ),
        (
            "Multiple matching entities",
            {
                "entities": [
                    {"type": "total", "text": "$360.00"},
                    {"type": "total", "text": "$380.00"},
                ]
            },
            True,
        ),
    ]

    passed = 0

    print("=== RESPONSE STRUCTURE VALIDATION ===")

    for name, response, expected in test_cases:

        result = validate_response_structure(response)
        actual = result["valid"]

        success = actual == expected

        if success:
            passed += 1

        status = "PASS" if success else "FAIL"

        print(
            f"{status} | {name} | "
            f"expected={expected} | actual={actual}"
        )

        for error in result["errors"]:
            print(
                f"  Path: {error['path']} | "
                f"Rule: {error['rule']}"
            )

    total = len(test_cases)
    failed = total - passed

    print("\n=== VALIDATION TEST SUMMARY ===")
    print(f"Total cases: {total}")
    print(f"Passed: {passed}")
    print(f"Failed: {failed}")
    print("Live API requests: 0")

    if failed:
        raise SystemExit(1)

    print("All structural validation checks passed.")
