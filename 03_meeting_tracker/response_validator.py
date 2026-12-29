"""Validate ScaleDown chat completion responses.

Project 03: Meeting to Action Tracker.

Structural validation does not establish factual accuracy.
All meeting outputs remain subject to human review.
"""

import json


class ResponseValidationError(ValueError):
    """Raised when an API response cannot be safely accepted."""


def _reject_duplicate_keys(pairs):
    """Reject ambiguous JSON objects containing duplicate keys."""
    result = {}

    for key, value in pairs:
        if key in result:
            raise ResponseValidationError(
                f"Duplicate JSON key: {key}"
            )

        result[key] = value

    return result


def _reject_nonfinite(value):
    """Reject non-standard JSON numeric constants."""
    raise ResponseValidationError(
        f"Invalid JSON numeric constant: {value}"
    )


def parse_chat_completion(raw):
    """Validate the response envelope and parse inner JSON."""

    if not isinstance(raw, dict):
        raise ResponseValidationError(
            "API response must be a JSON object"
        )

    choices = raw.get("choices")

    if not isinstance(choices, list) or len(choices) != 1:
        raise ResponseValidationError(
            "Expected exactly one completion choice"
        )

    choice = choices[0]

    if not isinstance(choice, dict):
        raise ResponseValidationError(
            "Completion choice must be an object"
        )

    finish_reason = choice.get("finish_reason")

    if finish_reason == "length":
        raise ResponseValidationError(
            "Completion truncated: finish_reason=length"
        )

    if finish_reason != "stop":
        raise ResponseValidationError(
            "Completion status missing or unsupported"
        )

    message = choice.get("message")

    if not isinstance(message, dict):
        raise ResponseValidationError(
            "Completion message must be an object"
        )

    content = message.get("content")

    if not isinstance(content, str) or not content.strip():
        raise ResponseValidationError(
            "Completion content must be a non-empty JSON string"
        )

    try:
        parsed = json.loads(
            content,
            object_pairs_hook=_reject_duplicate_keys,
            parse_constant=_reject_nonfinite,
        )
    except json.JSONDecodeError as exc:
        raise ResponseValidationError(
            "Completion content contains invalid JSON"
        ) from exc

    if not isinstance(parsed, dict):
        raise ResponseValidationError(
            "Parsed completion content must be an object"
        )

    return {
        "content": parsed,
        "finish_reason": finish_reason,
    }


def validate_summary_response(raw):
    """Validate a ScaleDown Summarize response."""

    completion = parse_chat_completion(raw)

    summary = completion["content"].get("summary")

    if not isinstance(summary, str) or not summary.strip():
        raise ResponseValidationError(
            "Summary must be a non-empty string"
        )

    return {
        "summary": summary,
        "finish_reason": completion["finish_reason"],
        "structural_validation_passed": True,
        "human_review_required": True,
        "factual_accuracy_verified": False,
    }
