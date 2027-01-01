"""Validate synthetic meeting ground truth before AI evaluation."""

import hashlib
import json
import re
from datetime import date
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parent

TRANSCRIPT_PATH = PROJECT_DIR / "data" / "03_meeting.txt"
GROUND_TRUTH_PATH = PROJECT_DIR / "data" / "03_ground_truth.json"

CATEGORY_SCHEMA = {
    "decisions": ("decision_id", "decision", "DEC"),
    "actions": ("action_id", "action", "ACT"),
    "risks": ("risk_id", "risk", "RSK"),
    "open_questions": ("question_id", "question", "QUE"),
}

EXPECTED_COUNTS = {
    "decisions": 3,
    "actions": 3,
    "risks": 2,
    "open_questions": 2,
}

TIMESTAMP_PATTERN = r"\d{2}:[0-5]\d"


class GroundTruthValidationError(ValueError):
    """Raised when evaluation reference data is invalid."""


def require(condition, message):
    """Stop validation when a required condition fails."""
    if not condition:
        raise GroundTruthValidationError(message)


def reject_duplicate_keys(pairs):
    """Reject ambiguous JSON objects containing duplicate keys."""
    result = {}

    for key, value in pairs:
        require(
            key not in result,
            f"Duplicate JSON key: {key}",
        )
        result[key] = value

    return result


def require_text(record, field, context):
    """Require a non-empty string field."""
    value = record.get(field)

    require(
        isinstance(value, str) and bool(value.strip()),
        f"{context}: invalid or missing {field}",
    )

    return value


def validate_date(value, context):
    """Require an explicit and valid ISO calendar date."""
    require(
        isinstance(value, str)
        and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value),
        f"{context}: expected YYYY-MM-DD",
    )

    try:
        return date.fromisoformat(value)
    except ValueError as exc:
        raise GroundTruthValidationError(
            f"{context}: invalid calendar date"
        ) from exc


def parse_source_turns(transcript):
    """Index original speaker turns by timestamp."""
    turns = {}

    pattern = (
        r"^\[(\d{2}:[0-5]\d)\]\s*"
        r"([^:\r\n]+):\s*(.+)$"
    )

    for line in transcript.splitlines():
        match = re.fullmatch(pattern, line)

        if match is None:
            continue

        timestamp, speaker, text = match.groups()

        require(
            timestamp not in turns,
            f"Duplicate source timestamp: {timestamp}",
        )

        turns[timestamp] = {
            "speaker": speaker.strip(),
            "text": text,
        }

    require(bool(turns), "No valid source turns found")

    return turns


def normalize_text(value):
    """Normalize case and whitespace without changing evidence."""
    return " ".join(value.casefold().split())


def validate_ground_truth(ground_truth, transcript):
    """Validate schema and evidence for the Atlas reference dataset."""
    require(
        isinstance(ground_truth, dict),
        "Ground truth must be a JSON object",
    )

    require(
        ground_truth.get("schema_version") == "1.0",
        "Unsupported ground-truth schema version",
    )

    require(
        ground_truth.get("synthetic") is True,
        "Synthetic data declaration is mandatory",
    )

    require(
        ground_truth.get("human_review_required") is True,
        "Mandatory human review must remain enabled",
    )

    require(
        isinstance(transcript, str) and bool(transcript.strip()),
        "Transcript must be non-empty text",
    )

    meeting_id = require_text(
        ground_truth, "meeting_id", "metadata"
    )
    project = require_text(
        ground_truth, "project", "metadata"
    )
    meeting_date = require_text(
        ground_truth, "meeting_date", "metadata"
    )

    validate_date(meeting_date, "meeting_date")

    expected_headers = (
        f"MEETING ID: {meeting_id}",
        f"PROJECT: {project}",
        f"MEETING DATE: {meeting_date}",
        "DATA CLASSIFICATION: SYNTHETIC - FICTIONAL DEMO ONLY",
    )

    source_lines = transcript.splitlines()

    for header in expected_headers:
        require(
            header in source_lines,
            f"Missing or inconsistent source header: {header}",
        )

    turns = parse_source_turns(transcript)

    seen_ids = set()
    seen_evidence = set()
    counts = {}
    action_owners = set()
    action_deadlines = set()

    for category, schema in CATEGORY_SCHEMA.items():
        id_field, text_field, prefix = schema

        records = ground_truth.get(category)

        require(
            isinstance(records, list),
            f"{category}: expected a list",
        )

        require(
            len(records) == EXPECTED_COUNTS[category],
            f"{category}: unexpected reference count",
        )

        counts[category] = len(records)

        for record in records:
            require(
                isinstance(record, dict),
                f"{category}: record must be an object",
            )

            record_id = require_text(
                record, id_field, category
            )

            require(
                re.fullmatch(
                    rf"{prefix}-\d{{3}}", record_id
                ) is not None,
                f"Invalid record identifier: {record_id}",
            )

            require(
                record_id not in seen_ids,
                f"Duplicate record identifier: {record_id}",
            )

            seen_ids.add(record_id)

            fact = require_text(
                record, text_field, record_id
            )

            timestamp = require_text(
                record, "source_timestamp", record_id
            )

            source_text = require_text(
                record, "source_text", record_id
            )

            require(
                re.fullmatch(
                    TIMESTAMP_PATTERN, timestamp
                ) is not None,
                f"{record_id}: invalid timestamp",
            )

            require(
                timestamp in turns,
                f"{record_id}: timestamp not found in source",
            )

            turn = turns[timestamp]

            require(
                source_text in turn["text"],
                f"{record_id}: source evidence mismatch",
            )

            evidence_key = (
                category,
                timestamp,
                source_text,
            )

            require(
                evidence_key not in seen_evidence,
                f"{record_id}: duplicate category evidence",
            )

            seen_evidence.add(evidence_key)

            if category == "actions":
                owner = require_text(
                    record, "owner", record_id
                )

                due_date = require_text(
                    record, "due_date", record_id
                )

                validate_date(due_date, record_id)

                require(
                    owner == turn["speaker"],
                    f"{record_id}: owner/source speaker mismatch",
                )

                expected_assignment = (
                    f"I will {fact} by {due_date}."
                )

                require(
                    normalize_text(source_text)
                    == normalize_text(expected_assignment),
                    f"{record_id}: action relationship mismatch",
                )

                action_owners.add(owner)
                action_deadlines.add(due_date)

    return {
        "schema_version": ground_truth["schema_version"],
        "meeting_id": meeting_id,
        "synthetic": True,
        "human_review_required": True,
        "speaker_turns": len(turns),
        "category_counts": counts,
        "total_reference_records": len(seen_ids),
        "source_evidence_records_verified": len(seen_evidence),
        "action_relationships_verified": counts["actions"],
        "unique_action_owners": len(action_owners),
        "unique_action_deadlines": len(action_deadlines),
        "summary_semantic_validation": "manual_review_required",
        "validation_status": "PASS",
    }


def load_and_validate(
    transcript_path=TRANSCRIPT_PATH,
    ground_truth_path=GROUND_TRUTH_PATH,
):
    """Load original files and return validated reference data."""
    transcript_bytes = Path(transcript_path).read_bytes()
    ground_truth_bytes = Path(ground_truth_path).read_bytes()

    transcript = transcript_bytes.decode("utf-8-sig")

    ground_truth = json.loads(
        ground_truth_bytes.decode("utf-8-sig"),
        object_pairs_hook=reject_duplicate_keys,
    )

    report = validate_ground_truth(
        ground_truth, transcript
    )

    report["transcript_sha256"] = hashlib.sha256(
        transcript_bytes
    ).hexdigest()

    report["ground_truth_sha256"] = hashlib.sha256(
        ground_truth_bytes
    ).hexdigest()

    return ground_truth, report


if __name__ == "__main__":
    _, validation_report = load_and_validate()

    print(
        json.dumps(
            validation_report,
            indent=2,
            allow_nan=False,
        )
    )
