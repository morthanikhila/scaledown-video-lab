"""Deterministic summary coverage evaluation for synthetic meetings."""

from collections import Counter
from copy import deepcopy
import json

from entity_evaluator import calculate_metrics


CATEGORIES = (
    "decisions",
    "actions",
    "risks",
    "open_questions",
)


class SummaryEvaluationError(ValueError):
    """Raised when summary evaluation inputs are invalid."""


def normalize_statement(text):
    """Normalize case and whitespace without changing meaning."""

    if not isinstance(text, str) or not text.strip():
        raise SummaryEvaluationError(
            "Statement must be a non-empty string"
        )

    return " ".join(text.split()).casefold()


def build_expected_summary(ground_truth):
    """Build structured reference statements from validated annotations."""

    return {
        "decisions": [
            record["decision"]
            for record in ground_truth["decisions"]
        ],
        "actions": [
            (
                f'{record["action"]} | '
                f'{record["owner"]} | '
                f'{record["due_date"]}'
            )
            for record in ground_truth["actions"]
        ],
        "risks": [
            record["risk"]
            for record in ground_truth["risks"]
        ],
        "open_questions": [
            record["question"]
            for record in ground_truth["open_questions"]
        ],
    }


def validate_summary(summary):
    """Validate the structured summary evaluation contract."""

    if not isinstance(summary, dict):
        raise SummaryEvaluationError(
            "Summary must be an object"
        )

    missing = set(CATEGORIES) - set(summary)

    unexpected = set(summary) - set(CATEGORIES)

    if missing:
        raise SummaryEvaluationError(
            f"Missing summary categories: {sorted(missing)}"
        )

    if unexpected:
        raise SummaryEvaluationError(
            f"Unexpected summary categories: "
            f"{sorted(unexpected, key=str)}"
        )

    normalized = {}

    for category in CATEGORIES:

        statements = summary[category]

        if not isinstance(statements, list):
            raise SummaryEvaluationError(
                f"{category}: expected a list"
            )

        normalized[category] = [
            normalize_statement(statement)
            for statement in statements
        ]

    return normalized


def serialize_counts(counter):
    """Serialize statement occurrences deterministically."""

    return [
        {
            "statement": statement,
            "count": count,
        }
        for statement, count in sorted(counter.items())
    ]


def compare_statements(expected, predicted):
    """Compare normalized statements using multiset matching."""

    expected_counter = Counter(expected)

    predicted_counter = Counter(predicted)

    matched = expected_counter & predicted_counter

    missing = expected_counter - predicted_counter

    unexpected = predicted_counter - expected_counter

    metrics = calculate_metrics(
        sum(matched.values()),
        sum(unexpected.values()),
        sum(missing.values()),
    )

    return {
        **metrics,
        "matched_statements": serialize_counts(matched),
        "missing_reference_statements": serialize_counts(
            missing
        ),
        "unexpected_statements": serialize_counts(
            unexpected
        ),
    }


def evaluate_summary(expected_summary, predicted_summary):
    """Measure exact summary coverage without semantic assumptions."""

    expected = validate_summary(expected_summary)

    predicted = validate_summary(predicted_summary)

    per_category = {}

    total_tp = 0
    total_fp = 0
    total_fn = 0

    review_candidates = []

    for category in CATEGORIES:

        result = compare_statements(
            expected[category],
            predicted[category],
        )

        per_category[category] = result

        total_tp += result["true_positives"]

        total_fp += result["false_positives"]

        total_fn += result["false_negatives"]

        for record in result["unexpected_statements"]:

            review_candidates.append({
                "category": category,
                **record,
                "review_status": "pending",
                "reason": "unexpected_exact_match_statement",
                "possible_interpretations": [
                    "semantic_paraphrase",
                    "unsupported_claim",
                    "contradiction",
                    "duplicate_occurrence",
                    "other_mismatch",
                ],
            })

        for record in result["missing_reference_statements"]:

            review_candidates.append({
                "category": category,
                **record,
                "review_status": "pending",
                "reason": "missing_exact_match_reference",
                "possible_interpretations": [
                    "omitted_fact",
                    "semantic_paraphrase",
                    "other_mismatch",
                ],
            })

    overall = calculate_metrics(
        total_tp,
        total_fp,
        total_fn,
    )

    return {
        "evaluation_version": "1.0",
        "matching_policy": "category_aware_exact_multiset",
        "metric_format": "decimal_string_0_to_1",
        "overall_exact_match": overall,
        "per_category": per_category,
        "review_candidates": review_candidates,
        "semantic_evaluation": {
            "status": "not_measured",
            "human_verified_factual_accuracy": None,
            "confirmed_hallucination_count": None,
            "confirmed_contradiction_count": None,
            "confirmed_semantic_coverage": None,
        },
        "human_review_required": True,
        "automatic_approval": False,
    }


def run_offline_demo():
    """Verify summary coverage using controlled synthetic changes."""

    from ground_truth_validator import load_and_validate

    ground_truth, validation = load_and_validate()

    expected = build_expected_summary(
        ground_truth
    )

    predicted = deepcopy(expected)

    # Controlled omission of one approved decision.

    predicted["decisions"].pop()

    # Controlled unsupported fictional risk.

    predicted["risks"][0] = (
        "A fictional database outage has occurred"
    )

    # Controlled potentially equivalent paraphrase.

    predicted["open_questions"][0] = (
        "What API response latency is acceptable?"
    )

    report = evaluate_summary(
        expected,
        predicted,
    )

    overall = report["overall_exact_match"]

    required = {
        "expected_count": 10,
        "predicted_count": 9,
        "true_positives": 7,
        "false_positives": 2,
        "false_negatives": 3,
        "precision": "0.7778",
        "recall": "0.7000",
        "f1": "0.7368",
    }

    for key, value in required.items():

        if overall[key] != value:
            raise SummaryEvaluationError(
                f"Controlled summary mismatch: {key}"
            )

    expected_category_recall = {
        "decisions": "0.6667",
        "actions": "1.0000",
        "risks": "0.5000",
        "open_questions": "0.5000",
    }

    for category, value in expected_category_recall.items():

        actual = report["per_category"][category]["recall"]

        if actual != value:
            raise SummaryEvaluationError(
                f"Category recall mismatch: {category}"
            )

    if len(report["review_candidates"]) != 5:
        raise SummaryEvaluationError(
            "Controlled review candidate count mismatch"
        )

    if report["semantic_evaluation"][
        "confirmed_hallucination_count"
    ] is not None:
        raise SummaryEvaluationError(
            "Unsupported hallucination measurement"
        )

    if report["human_review_required"] is not True:
        raise SummaryEvaluationError(
            "Mandatory review control failed"
        )

    if report["automatic_approval"] is not False:
        raise SummaryEvaluationError(
            "Automatic approval control failed"
        )

    perfect_report = evaluate_summary(
        expected,
        deepcopy(expected),
    )

    if perfect_report["overall_exact_match"]["f1"] != "1.0000":
        raise SummaryEvaluationError(
            "Perfect fixture verification failed"
        )

    if perfect_report["human_review_required"] is not True:
        raise SummaryEvaluationError(
            "Perfect fixture bypassed human review"
        )

    output = {
        "measurement_mode": "offline_controlled_fixture",
        "live_ai_measurement": False,
        "meeting_id": validation["meeting_id"],
        "transcript_sha256": validation["transcript_sha256"],
        "ground_truth_sha256": validation["ground_truth_sha256"],
        "summary_evaluation": report,
    }

    serialized = json.dumps(
        output,
        indent=2,
        allow_nan=False,
    )

    if json.loads(serialized) != output:
        raise SummaryEvaluationError(
            "JSON round-trip verification failed"
        )

    print(serialized)


if __name__ == "__main__":
    run_offline_demo()
