"""Validated meeting entity extraction.

Extracted entities are candidates, not confirmed assignments.
Only synthetic transcripts are permitted in this demo.
"""

from copy import deepcopy
from hashlib import sha256

from response_validator import (
    parse_chat_completion,
    ResponseValidationError,
)


CHAT_ENDPOINT = "/v1/chat/completions"

EXTRACT_PROPERTIES = {
    "action": {
        "type": "string",
        "description": (
            "An explicit committed next task. "
            "Exclude proposals and hypothetical tasks. "
            "Preserve the original source wording."
        ),
    },
    "owner": {
        "type": "string",
        "description": (
            "Explicitly named responsible action owner. "
            "Do not infer ownership from speaker order. "
            "Do not invent missing names."
        ),
    },
    "due_date": {
        "type": "string",
        "description": (
            "Explicit deadline for a committed action. "
            "Preserve the original date wording. "
            "Do not infer or invent missing deadlines."
        ),
    },
}


def build_extract_request(transcript):
    """Build an Extract request using the original transcript."""

    if not isinstance(transcript, str):
        raise TypeError("Transcript must be a string")

    if not transcript.strip():
        raise ValueError("Transcript must not be empty")

    return {
        "model": "extract",
        "messages": [
            {
                "role": "user",
                "content": transcript,
            }
        ],
        "response_format": {
            "type": "json_schema",
            "json_schema": {
                "name": "meeting_action_fields",
                "schema": {
                    "type": "object",
                    "properties": deepcopy(
                        EXTRACT_PROPERTIES
                    ),
                },
            },
        },
    }


def validate_extract_response(raw):
    """Validate structure while preserving every entity."""

    completion = parse_chat_completion(raw)

    entities = completion["content"].get("entities")

    if not isinstance(entities, list):
        raise ResponseValidationError(
            "Extract entities must be a list"
        )

    validated = []

    for index, entity in enumerate(entities):

        if not isinstance(entity, dict):
            raise ResponseValidationError(
                f"Entity {index} must be an object"
            )

        entity_type = entity.get("type")

        if (
            not isinstance(entity_type, str)
            or entity_type not in EXTRACT_PROPERTIES
        ):
            raise ResponseValidationError(
                f"Entity {index} has an unsupported type"
            )

        text = entity.get("text")

        if not isinstance(text, str) or not text.strip():
            raise ResponseValidationError(
                f"Entity {index} requires non-empty text"
            )

        validated.append(deepcopy(entity))

    counts = {
        field: sum(
            entity["type"] == field
            for entity in validated
        )
        for field in EXTRACT_PROPERTIES
    }

    missing_types = [
        field
        for field, count in counts.items()
        if count == 0
    ]

    return {
        "entities": validated,
        "entity_counts": counts,
        "missing_entity_types": missing_types,
        "finish_reason": completion["finish_reason"],
        "structural_validation_passed": True,
        "source_grounding_verified": False,
        "associations_verified": False,
        "human_review_required": True,
        "approval_status": "pending_review",
    }


def extract_meeting(transcript, transport):
    """Return validated extraction candidates."""

    if not callable(transport):
        raise TypeError("Transport must be callable")

    payload = build_extract_request(transcript)

    raw_response = transport(
        CHAT_ENDPOINT,
        payload,
    )

    validated = validate_extract_response(
        raw_response
    )

    return {
        **validated,
        "model": "extract",
        "source_sha256": sha256(
            transcript.encode("utf-8")
        ).hexdigest(),
        "source_character_count": len(transcript),
    }
