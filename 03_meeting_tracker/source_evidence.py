"""Exact source evidence validation for meeting entities.

Textual grounding does not establish semantic correctness
or prove an action-owner-deadline relationship.
"""

from copy import deepcopy
from decimal import Decimal, InvalidOperation
from hashlib import sha256


CONFIDENCE_THRESHOLD = Decimal("0.80")

SUPPORTED_TYPES = {
    "action",
    "owner",
    "due_date",
}


def find_source_matches(transcript, text):
    """Return every exact, case-sensitive source occurrence."""

    if not isinstance(transcript, str):
        raise TypeError("Transcript must be a string")

    if not isinstance(text, str) or not text.strip():
        raise ValueError("Evidence text must be non-empty")

    matches = []
    position = 0

    while True:
        start = transcript.find(text, position)

        if start == -1:
            break

        end = start + len(text)

        line_start = transcript.rfind(
            "\n", 0, start
        ) + 1

        line_end = transcript.find("\n", end)

        if line_end == -1:
            line_end = len(transcript)

        matches.append({
            "start": start,
            "end": end,
            "line_number": (
                transcript.count("\n", 0, start) + 1
            ),
            "matched_text": transcript[start:end],
            "source_context": transcript[
                line_start:line_end
            ],
        })

        position = start + 1

    return matches


def evaluate_confidence(value):
    """Evaluate confidence using a provisional review policy."""

    if value is None:
        return "missing"

    if isinstance(value, bool):
        return "invalid"

    try:
        score = Decimal(str(value))
    except (InvalidOperation, ValueError):
        return "invalid"

    if not score.is_finite():
        return "invalid"

    if score < Decimal("0") or score > Decimal("1"):
        return "invalid"

    if score < CONFIDENCE_THRESHOLD:
        return "low"

    return "meets_threshold"


def validate_entity_evidence(transcript, entity):
    """Attach evidence and review findings to one entity."""

    if not isinstance(entity, dict):
        raise TypeError("Entity must be an object")

    entity_type = entity.get("type")

    if (
        not isinstance(entity_type, str)
        or entity_type not in SUPPORTED_TYPES
    ):
        raise ValueError("Unsupported entity type")

    text = entity.get("text")

    matches = find_source_matches(
        transcript,
        text,
    )

    reasons = []

    if not matches:
        status = "unsupported"
        reasons.append("exact_source_match_missing")

    elif len(matches) > 1:
        status = "ambiguous"
        reasons.append("multiple_source_occurrences")

    else:
        status = "exact_match"

    confidence_status = evaluate_confidence(
        entity.get("confidence")
    )

    if confidence_status != "meets_threshold":
        reasons.append(
            f"confidence_{confidence_status}"
        )

    return {
        "entity": deepcopy(entity),
        "evidence_status": status,
        "evidence_matches": matches,
        "match_count": len(matches),
        "confidence_status": confidence_status,
        "review_reasons": reasons,
        "human_review_required": True,
        "semantic_accuracy_verified": False,
        "association_verified": False,
        "approval_status": "pending_review",
    }


def validate_extraction_evidence(transcript, extraction):
    """Validate all entities without inventing relationships."""

    if not isinstance(transcript, str):
        raise TypeError("Transcript must be a string")

    if not isinstance(extraction, dict):
        raise TypeError("Extraction must be an object")

    expected_hash = sha256(
        transcript.encode("utf-8")
    ).hexdigest()

    if extraction.get("source_sha256") != expected_hash:
        raise ValueError("Source fingerprint mismatch")

    if extraction.get(
        "structural_validation_passed"
    ) is not True:
        raise ValueError(
            "Extraction must pass structural validation"
        )

    entities = extraction.get("entities")

    if not isinstance(entities, list):
        raise ValueError("Entities must be a list")

    records = [
        validate_entity_evidence(transcript, entity)
        for entity in entities
    ]

    counts = {
        status: sum(
            record["evidence_status"] == status
            for record in records
        )
        for status in (
            "exact_match",
            "ambiguous",
            "unsupported",
        )
    }

    return {
        "source_sha256": expected_hash,
        "entity_count": len(records),
        "evidence_records": records,
        "evidence_counts": counts,
        "all_entities_have_exact_text_match": (
            bool(records)
            and counts["unsupported"] == 0
        ),
        "associations_verified": False,
        "human_review_required": True,
        "approval_status": "pending_review",
    }
