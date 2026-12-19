
"""
Document ingestion and extraction orchestration
for Project 02 - AI Invoice Audit.

Only synthetic financial documents are used.
"""

from pathlib import Path
from typing import Callable

from extraction_schema import (
    PO_PROPERTIES,
    INVOICE_PROPERTIES,
)


PROJECT_DIR = Path(__file__).resolve().parent
DATA_DIR = PROJECT_DIR / "data"

PO_PATH = DATA_DIR / "02_po.txt"
INVOICE_PATH = DATA_DIR / "02_invoice.txt"


class DocumentInputError(ValueError):
    """Raised when a source document cannot be processed."""


class ExtractionError(RuntimeError):
    """Raised when extraction cannot be completed."""


def read_document(document_path: Path) -> str:
    """Read and validate a UTF-8 text document."""

    path = Path(document_path)

    if not path.is_file():
        raise DocumentInputError(
            f"Document not found: {path.name}"
        )

    try:
        text = path.read_text(encoding="utf-8-sig")

    except (OSError, UnicodeError) as exc:
        raise DocumentInputError(
            f"Unable to read {path.name}: "
            f"{type(exc).__name__}"
        ) from None

    if not text.strip():
        raise DocumentInputError(
            f"Document is empty: {path.name}"
        )

    return text


def prepare_document(document_type: str) -> dict:
    """Prepare a document and its extraction properties."""

    if document_type == "po":
        path = PO_PATH
        properties = PO_PROPERTIES

    elif document_type == "invoice":
        path = INVOICE_PATH
        properties = INVOICE_PROPERTIES

    else:
        raise DocumentInputError(
            "Unsupported document type"
        )

    text = read_document(path)

    return {
        "document_type": document_type,
        "source_file": path.name,
        "text": text,
        "properties": properties,
    }


def extract_document(
    document_type: str,
    extract_fn: Callable[[str, dict], dict],
) -> dict:
    """Extract entities using an injected provider."""

    document = prepare_document(document_type)

    result = extract_fn(
        document["text"],
        document["properties"],
    )

    if not isinstance(result, dict):
        raise ExtractionError(
            "Extraction response must be a dictionary"
        )

    if not isinstance(result.get("entities"), list):
        raise ExtractionError(
            "Extraction response must contain an entities list"
        )

    return {
        "document_type": document["document_type"],
        "source_file": document["source_file"],
        "source_text": document["text"],
        "raw_response": result,
    }


def mock_extract(text: str, properties: dict) -> dict:
    """Simulate an extraction provider without network access."""

    print("Provider: OFFLINE MOCK")
    print("Input characters:", len(text))
    print("Requested fields:", len(properties))

    return {
        "entities": []
    }


if __name__ == "__main__":

    print("=== EXTRACTION ORCHESTRATION CHECK ===")

    for document_type in ("po", "invoice"):

        print(f"\nDocument type: {document_type}")

        result = extract_document(
            document_type,
            mock_extract,
        )

        print("Source file:", result["source_file"])
        print(
            "Entities returned:",
            len(result["raw_response"]["entities"]),
        )
        print("Status: ORCHESTRATION PASSED")
        print("Audit status: NOT EVALUATED")

    print("\n=== EXECUTION SUMMARY ===")
    print("Documents processed: 2")
    print("Mock extraction calls: 2")
    print("Live API requests: 0")
    print("Extraction accuracy: NOT MEASURED")
    print("Orchestration check completed successfully.")
