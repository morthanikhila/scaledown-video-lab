
"""
Controlled live extraction for Project 02.

Uses synthetic documents only.
Preserves the existing shared ScaleDown client.
Does not authorize payments.
"""

import sys
import json

from pathlib import Path
from time import perf_counter


PROJECT_DIR = Path(__file__).resolve().parent
REPO_ROOT = PROJECT_DIR.parent

sys.path.insert(0, str(REPO_ROOT))

import sd_client

from extractor import (
    extract_document,
    DocumentInputError,
    ExtractionError,
)

from validation_pipeline import validate_document


VERIFIED_BASE_URL = "https://api.scaledown.ai"


def main() -> int:

    document_type = (
        sys.argv[1]
        if len(sys.argv) == 2
        else ""
    )

    if document_type not in ("po", "invoice"):
        print("Usage: run_live_extraction.py [po|invoice]")
        return 1

    print("=== LIVE SCALEDOWN EXTRACTION ===")
    print("Document type:", document_type)
    print("Data classification: SYNTHETIC")
    print("API host:", VERIFIED_BASE_URL)
    print("Model: extract")
    print("Execution mode: LIVE")

    original_base = sd_client.BASE

    started = perf_counter()

    try:
        # Temporary override for this process only.
        sd_client.BASE = VERIFIED_BASE_URL

        extracted = extract_document(
            document_type,
            sd_client.extract,
        )

    except (
        sd_client.ScaleDownError,
        DocumentInputError,
        ExtractionError,
    ) as exc:

        elapsed = perf_counter() - started

        print("Error type:", type(exc).__name__)
        print("Elapsed seconds:", round(elapsed, 3))
        print("Status: HUMAN_REVIEW_REQUIRED")
        print("Payment authorized: False")

        return 1

    finally:
        # Restore the original shared-client configuration.
        sd_client.BASE = original_base

    elapsed = perf_counter() - started

    raw_response = extracted["raw_response"]

    print("\n=== EXTRACTION RESPONSE ===")
    print("Source file:", extracted["source_file"])
    print("Extraction workflow seconds:", round(elapsed, 3))
    print("Entities returned:", len(raw_response["entities"]))

    print("\n=== EXTRACTED ENTITIES ===")

    for index, entity in enumerate(
        raw_response["entities"], start=1
    ):

        print(f"\nEntity {index}")
        print("  Field:", entity.get("type"))
        print("  Text:", entity.get("text"))
        print("  Confidence:", entity.get("confidence"))
        print("  Start offset:", entity.get("start"))
        print("  End offset:", entity.get("end"))

    validated = validate_document(
        raw_response,
        document_type,
        extracted["source_text"],
    )

    print("\n=== VALIDATION OUTCOME ===")
    print("Status:", validated["status"])
    print("Review required:", validated["review_required"])
    print("Payment authorized:", validated["payment_authorized"])

    print("\nValidation issues:")

    if validated["issues"]:

        for issue in validated["issues"]:
            print(" -", issue)

    else:
        print("None")

    print("\n=== RESOLVED FIELDS ===")

    print(
        json.dumps(
            validated["resolved_fields"],
            indent=2,
        )
    )

    print("\n=== EXECUTION SUMMARY ===")
    print("Successful extraction responses: 1")
    print("Entities returned:", len(raw_response["entities"]))
    print("Extraction workflow seconds:", round(elapsed, 3))
    print("Shared client source modified: No")
    print("Credentials printed: No")
    print("Financial reconciliation: NOT EXECUTED")
    print("Extraction accuracy: NOT YET MEASURED")

    return 2 if validated["review_required"] else 0


if __name__ == "__main__":
    raise SystemExit(main())
