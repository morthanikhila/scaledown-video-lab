"""Deterministic entity evaluation for synthetic meeting extraction."""

from collections import Counter
from datetime import date
from decimal import Decimal, ROUND_HALF_UP, localcontext
import json
import re


ENTITY_TYPES = ("action", "owner", "due_date")

METRIC_PRECISION = Decimal("0.0001")


class EntityEvaluationError(ValueError):
    """Raised when evaluation inputs are structurally invalid."""


def normalize_entity(entity_type, value):
    """Apply conservative normalization without semantic guessing."""

    if not isinstance(value, str) or not value.strip():
        raise EntityEvaluationError(
            "Entity text must be a non-empty string"
        )

    normalized = " ".join(value.casefold().split())

    if entity_type == "due_date":

        if re.fullmatch(r"\d{4}-\d{2}-\d{2}", normalized):
            try:
                return date.fromisoformat(
                    normalized
                ).isoformat()
            except ValueError:
                pass

        # Preserve invalid dates as unmatched predictions.
        return normalized

    return normalized


def build_expected_entities(ground_truth):
    """Build extraction references from validated ground truth."""

    expected = []

    for action in ground_truth["actions"]:

        for entity_type in ENTITY_TYPES:

            expected.append({
                "type": entity_type,
                "text": action[entity_type],
            })

    return expected


def entity_counter(entities):
    """Build a multiset of normalized typed entities."""

    if not isinstance(entities, list):
        raise EntityEvaluationError(
            "Entities must be supplied as a list"
        )

    result = Counter()

    for entity in entities:

        if not isinstance(entity, dict):
            raise EntityEvaluationError(
                "Each entity must be an object"
            )

        entity_type = entity.get("type")

        if (
            not isinstance(entity_type, str)
            or not entity_type.strip()
        ):
            raise EntityEvaluationError(
                "Entity type must be a non-empty string"
            )

        entity_type = entity_type.strip().casefold()

        value = normalize_entity(
            entity_type,
            entity.get("text"),
        )

        result[(entity_type, value)] += 1

    return result


def safe_ratio(numerator, denominator):
    """Return a JSON-compatible Decimal ratio or None."""

    if denominator == 0:
        return None

    with localcontext() as context:

        context.prec = 40

        result = (
            Decimal(numerator)
            / Decimal(denominator)
        )

        return str(
            result.quantize(
                METRIC_PRECISION,
                rounding=ROUND_HALF_UP,
            )
        )


def calculate_metrics(tp, fp, fn):
    """Calculate precision, recall and F1 from exact counts."""

    for count in (tp, fp, fn):

        if type(count) is not int or count < 0:
            raise EntityEvaluationError(
                "Metric counts must be non-negative integers"
            )

    return {
        "true_positives": tp,
        "false_positives": fp,
        "false_negatives": fn,
        "expected_count": tp + fn,
        "predicted_count": tp + fp,
        "precision": safe_ratio(tp, tp + fp),
        "recall": safe_ratio(tp, tp + fn),
        "f1": safe_ratio(
            2 * tp,
            2 * tp + fp + fn,
        ),
    }


def counter_records(counter):
    """Convert multiset differences into stable JSON records."""

    return [
        {
            "type": entity_type,
            "normalized_text": value,
            "count": count,
        }
        for (entity_type, value), count
        in sorted(counter.items())
    ]


def compare_counters(expected, predicted):
    """Calculate one-to-one occurrence matches."""

    matched = expected & predicted

    unexpected = predicted - expected

    missing = expected - predicted

    metrics = calculate_metrics(
        sum(matched.values()),
        sum(unexpected.values()),
        sum(missing.values()),
    )

    metrics["matched_entities"] = counter_records(
        matched
    )

    metrics["unexpected_entities"] = counter_records(
        unexpected
    )

    metrics["missing_entities"] = counter_records(
        missing
    )

    return metrics


def filter_counter(counter, entity_type):
    """Select entities belonging to one category."""

    return Counter({
        key: count
        for key, count in counter.items()
        if key[0] == entity_type
    })


def evaluate_entities(expected_entities, predicted_entities):
    """Evaluate typed entities without modifying either input."""

    expected = entity_counter(expected_entities)

    predicted = entity_counter(predicted_entities)

    unexpected_reference_types = {
        entity_type
        for entity_type, _ in expected
        if entity_type not in ENTITY_TYPES
    }

    if unexpected_reference_types:
        raise EntityEvaluationError(
            "Ground truth contains unsupported entity types"
        )

    observed_types = {
        entity_type
        for entity_type, _ in predicted
    }

    categories = sorted(
        set(ENTITY_TYPES) | observed_types
    )

    per_type = {}

    for entity_type in categories:

        per_type[entity_type] = compare_counters(
            filter_counter(expected, entity_type),
            filter_counter(predicted, entity_type),
        )

    overall = compare_counters(
        expected,
        predicted,
    )

    return {
        "evaluation_version": "1.0",
        "matching_policy": "normalized_exact_multiset",
        "aggregation": "micro",
        "metric_format": "decimal_string_0_to_1",
        "overall": overall,
        "per_type": per_type,
        "unknown_predicted_types": sorted(
            observed_types - set(ENTITY_TYPES)
        ),
        "human_review_required": True,
        "automatic_approval": False,
    }


def run_offline_demo():
    """Demonstrate metrics using controlled synthetic predictions."""

    from ground_truth_validator import load_and_validate

    ground_truth, validation = load_and_validate()

    expected = build_expected_entities(
        ground_truth
    )

    # Controlled fixture, not an actual API response.
    predicted = [
        dict(entity)
        for entity in expected
        if not (
            entity["type"] == "owner"
            and entity["text"] == "Maya"
        )
    ]

    predicted.append({
        "type": "owner",
        "text": "Daniel",
    })

    report = evaluate_entities(
        expected,
        predicted,
    )

    report["measurement_mode"] = (
        "offline_controlled_fixture"
    )

    report["live_ai_measurement"] = False

    report["meeting_id"] = validation["meeting_id"]

    report["transcript_sha256"] = validation[
        "transcript_sha256"
    ]

    report["ground_truth_sha256"] = validation[
        "ground_truth_sha256"
    ]

    overall = report["overall"]

    required = {
        "true_positives": 8,
        "false_positives": 1,
        "false_negatives": 1,
        "precision": "0.8889",
        "recall": "0.8889",
        "f1": "0.8889",
    }

    for key, expected_value in required.items():

        if overall[key] != expected_value:
            raise EntityEvaluationError(
                f"Offline fixture mismatch: {key}"
            )

    owner_metrics = report["per_type"]["owner"]

    if owner_metrics["f1"] != "0.6667":
        raise EntityEvaluationError(
            "Owner fixture F1 mismatch"
        )

    print(
        json.dumps(
            report,
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    run_offline_demo()
