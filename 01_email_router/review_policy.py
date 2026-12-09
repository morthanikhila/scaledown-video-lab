from decimal import Decimal, InvalidOperation
from labels import CONFIDENCE_THRESHOLD, LABELS

THRESHOLD = Decimal(str(CONFIDENCE_THRESHOLD))
VALID_QUEUES = {item["name"] for item in LABELS}


def apply_review_policy(predicted_queue, confidence, high_stakes):
    try:
        score = Decimal(str(confidence))
    except (InvalidOperation, ValueError, TypeError):
        return {
            "assigned_queue": "human_review",
            "reason": "invalid_confidence"
        }

    if not score.is_finite() or not Decimal("0") <= score <= Decimal("1"):
        return {
            "assigned_queue": "human_review",
            "reason": "invalid_confidence"
        }

    if predicted_queue not in VALID_QUEUES:
        return {
            "assigned_queue": "human_review",
            "reason": "invalid_queue"
        }

    if high_stakes is not False:
        return {
            "assigned_queue": "human_review",
            "reason": "high_stakes_or_unknown_risk"
        }

    if score < THRESHOLD:
        return {
            "assigned_queue": "human_review",
            "reason": "low_confidence"
        }

    return {
        "assigned_queue": predicted_queue,
        "reason": "confidence_threshold_met"
    }


if __name__ == "__main__":
    cases = [
        ("High confidence", "billing", "0.9959802668574159", False, "billing"),
        ("Low confidence", "technical", "0.65", False, "human_review"),
        ("Boundary score", "sales", "0.80", False, "sales"),
        ("High stakes", "billing", "0.99", True, "human_review"),
        ("Invalid score", "general", "1.25", False, "human_review"),
        ("Missing score", "billing", None, False, "human_review"),
        ("Unknown risk", "billing", "0.99", None, "human_review"),
        ("Invalid queue", "unknown", "0.99", False, "human_review"),
        ("Non-finite score", "billing", "NaN", False, "human_review")
    ]

    for name, queue, score, risk, expected in cases:
        result = apply_review_policy(queue, score, risk)

        assert result["assigned_queue"] == expected, (
            f"FAIL: {name} - {result}"
        )

        print(f"PASS: {name} -> {result['assigned_queue']}")

    print(f"PASS: All {len(cases)} review policy tests")
