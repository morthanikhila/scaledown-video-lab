"""Deterministic evaluation of synthetic meeting action relationships."""

from collections import Counter, defaultdict
from copy import deepcopy
import json

from entity_evaluator import (
    calculate_metrics,
    normalize_entity,
    evaluate_entities,
    build_expected_entities,
    EntityEvaluationError,
)


RELATIONSHIP_FIELDS = (
    "action",
    "owner",
    "due_date",
)


class RelationshipEvaluationError(ValueError):
    """Raised when relationship evaluation inputs are invalid."""


def build_expected_relationships(ground_truth):
    """Build relationships from validated reference annotations."""

    return [
        {
            field: record[field]
            for field in RELATIONSHIP_FIELDS
        }
        for record in ground_truth["actions"]
    ]


def normalize_relationships(records):
    """Convert relationship objects into normalized tuples."""

    if not isinstance(records, list):
        raise RelationshipEvaluationError(
            "Relationships must be supplied as a list"
        )

    normalized = []

    for index, record in enumerate(records):

        if not isinstance(record, dict):
            raise RelationshipEvaluationError(
                f"Relationship {index}: expected an object"
            )

        try:
            relationship = tuple(
                normalize_entity(
                    field,
                    record.get(field),
                )
                for field in RELATIONSHIP_FIELDS
            )

        except EntityEvaluationError as exc:
            raise RelationshipEvaluationError(
                f"Relationship {index}: {exc}"
            ) from exc

        normalized.append(relationship)

    return normalized


def counter_records(counter, fields):
    """Serialize tuple counts into deterministic JSON records."""

    return [
        {
            **dict(zip(fields, values)),
            "count": count,
        }
        for values, count in sorted(counter.items())
    ]


def compare_relationships(expected, predicted, fields):
    """Calculate duplicate-aware relationship metrics."""

    expected_counter = Counter(expected)

    predicted_counter = Counter(predicted)

    matched = expected_counter & predicted_counter

    unexpected = predicted_counter - expected_counter

    missing = expected_counter - predicted_counter

    metrics = calculate_metrics(
        sum(matched.values()),
        sum(unexpected.values()),
        sum(missing.values()),
    )

    metrics["matched_relationships"] = counter_records(
        matched,
        fields,
    )

    metrics["unexpected_relationships"] = counter_records(
        unexpected,
        fields,
    )

    metrics["missing_relationships"] = counter_records(
        missing,
        fields,
    )

    return metrics


def project_relationships(records, indexes):
    """Project complete tuples into selected field combinations."""

    return [
        tuple(record[index] for index in indexes)
        for record in records
    ]


def build_action_index(expected):
    """Index expected owner and deadline pairs by action."""

    index = defaultdict(set)

    for action, owner, due_date in expected:
        index[action].add(
            (owner, due_date)
        )

    return index


def diagnose_assignments(expected, predicted):
    """Identify assignment errors without guessing associations."""

    expected_index = build_action_index(expected)

    incorrect_owners = []

    incorrect_deadlines = []

    inconsistent_combinations = []

    unknown_actions = []

    ambiguous_actions = []

    for action, owner, due_date in predicted:

        record = {
            "action": action,
            "owner": owner,
            "due_date": due_date,
        }

        candidates = expected_index.get(action)

        if not candidates:

            unknown_actions.append(record)

            continue

        if (owner, due_date) in candidates:
            continue

        valid_owners = {
            candidate[0]
            for candidate in candidates
        }

        valid_deadlines = {
            candidate[1]
            for candidate in candidates
        }

        owner_correct = owner in valid_owners

        deadline_correct = due_date in valid_deadlines

        if not owner_correct:

            incorrect_owners.append({
                **record,
                "expected_owners": sorted(valid_owners),
            })

        if not deadline_correct:

            incorrect_deadlines.append({
                **record,
                "expected_deadlines": sorted(valid_deadlines),
            })

        if owner_correct and deadline_correct:

            inconsistent_combinations.append(record)

        if len(candidates) > 1:

            ambiguous_actions.append(record)

    return {
        "incorrect_owner_assignment_count": len(
            incorrect_owners
        ),
        "incorrect_deadline_assignment_count": len(
            incorrect_deadlines
        ),
        "inconsistent_combination_count": len(
            inconsistent_combinations
        ),
        "unknown_action_count": len(
            unknown_actions
        ),
        "ambiguous_action_count": len(
            ambiguous_actions
        ),
        "incorrect_owner_assignments": incorrect_owners,
        "incorrect_deadline_assignments": incorrect_deadlines,
        "inconsistent_combinations": inconsistent_combinations,
        "unknown_actions": unknown_actions,
        "ambiguous_actions": ambiguous_actions,
    }


def evaluate_relationships(
    expected_relationships,
    predicted_relationships,
):
    """Evaluate complete assignments and component associations."""

    expected = normalize_relationships(
        expected_relationships
    )

    predicted = normalize_relationships(
        predicted_relationships
    )

    complete_metrics = compare_relationships(
        expected,
        predicted,
        RELATIONSHIP_FIELDS,
    )

    owner_metrics = compare_relationships(
        project_relationships(expected, (0, 1)),
        project_relationships(predicted, (0, 1)),
        ("action", "owner"),
    )

    deadline_metrics = compare_relationships(
        project_relationships(expected, (0, 2)),
        project_relationships(predicted, (0, 2)),
        ("action", "due_date"),
    )

    diagnostics = diagnose_assignments(
        expected,
        predicted,
    )

    return {
        "evaluation_version": "1.0",
        "matching_policy": "normalized_exact_multiset",
        "metric_format": "decimal_string_0_to_1",
        "complete_relationships": complete_metrics,
        "action_owner_relationships": owner_metrics,
        "action_deadline_relationships": deadline_metrics,
        "assignment_diagnostics": diagnostics,
        "human_review_required": True,
        "automatic_approval": False,
    }


def flatten_relationship_entities(relationships):
    """Convert complete relationships into individual entities."""

    return [
        {
            "type": field,
            "text": relationship[field],
        }
        for relationship in relationships
        for field in RELATIONSHIP_FIELDS
    ]


def run_offline_demo():
    """Verify relationship metrics with swapped synthetic owners."""

    from ground_truth_validator import load_and_validate

    ground_truth, validation = load_and_validate()

    expected = build_expected_relationships(
        ground_truth
    )

    predicted = deepcopy(expected)

    # Deliberately swap two owners.
    # All individual entities remain unchanged.

    predicted[0]["owner"], predicted[1]["owner"] = (
        predicted[1]["owner"],
        predicted[0]["owner"],
    )

    relationship_report = evaluate_relationships(
        expected,
        predicted,
    )

    entity_report = evaluate_entities(
        build_expected_entities(ground_truth),
        flatten_relationship_entities(predicted),
    )

    complete = relationship_report[
        "complete_relationships"
    ]

    owner_pairs = relationship_report[
        "action_owner_relationships"
    ]

    deadline_pairs = relationship_report[
        "action_deadline_relationships"
    ]

    diagnostics = relationship_report[
        "assignment_diagnostics"
    ]

    required = {
        "true_positives": 1,
        "false_positives": 2,
        "false_negatives": 2,
        "precision": "0.3333",
        "recall": "0.3333",
        "f1": "0.3333",
    }

    for key, expected_value in required.items():

        if complete[key] != expected_value:
            raise RelationshipEvaluationError(
                f"Controlled relationship mismatch: {key}"
            )

    if entity_report["overall"]["f1"] != "1.0000":
        raise RelationshipEvaluationError(
            "Controlled entity F1 mismatch"
        )

    if owner_pairs["f1"] != "0.3333":
        raise RelationshipEvaluationError(
            "Controlled owner relationship F1 mismatch"
        )

    if deadline_pairs["f1"] != "1.0000":
        raise RelationshipEvaluationError(
            "Controlled deadline relationship F1 mismatch"
        )

    if diagnostics["incorrect_owner_assignment_count"] != 2:
        raise RelationshipEvaluationError(
            "Controlled incorrect owner count mismatch"
        )

    if diagnostics["incorrect_deadline_assignment_count"] != 0:
        raise RelationshipEvaluationError(
            "Controlled incorrect deadline count mismatch"
        )

    report = {
        "measurement_mode": "offline_controlled_fixture",
        "live_ai_measurement": False,
        "meeting_id": validation["meeting_id"],
        "transcript_sha256": validation[
            "transcript_sha256"
        ],
        "ground_truth_sha256": validation[
            "ground_truth_sha256"
        ],
        "entity_metrics": entity_report["overall"],
        "relationship_evaluation": relationship_report,
    }

    print(
        json.dumps(
            report,
            indent=2,
            allow_nan=False,
        )
    )


if __name__ == "__main__":
    run_offline_demo()
