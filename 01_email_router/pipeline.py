import json
from time import perf_counter_ns
from decimal import Decimal

from router import route_email
from review_policy import apply_review_policy


def process_email(subject, body, high_stakes=None):
    start = perf_counter_ns()

    try:
        prediction = route_email(subject, body)

        decision = apply_review_policy(
            predicted_queue=prediction["predicted_queue"],
            confidence=prediction["confidence"],
            high_stakes=high_stakes
        )

        result = {
            **prediction,
            **decision,
            "high_stakes": high_stakes,
            "error_type": None
        }

    except Exception as error:
        result = {
            "predicted_queue": None,
            "confidence": None,
            "assigned_queue": "human_review",
            "reason": "processing_error",
            "high_stakes": high_stakes,
            "error_type": type(error).__name__
        }

    elapsed = Decimal(perf_counter_ns() - start) / Decimal("1000000")

    result["latency_ms"] = str(
        elapsed.quantize(Decimal("0.01"))
    )

    return result


if __name__ == "__main__":
    result = process_email(
        subject="Incorrect invoice",
        body="I was charged twice for my monthly subscription.",
        high_stakes=False
    )

    print(json.dumps(result, indent=2))

    assert result["error_type"] is None, "Processing failed"
    assert result["predicted_queue"] == "billing", "Unexpected prediction"
    assert result["assigned_queue"] == "billing", "Unexpected assignment"

    print("PASS: Integrated email routing pipeline")
