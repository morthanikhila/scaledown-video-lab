import sys
import json
from pathlib import Path
from decimal import Decimal

# Locate the project root.
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from sd_client import classify
from labels import LABELS


def route_email(subject, body):
    if not subject.strip() and not body.strip():
        raise ValueError("Email content cannot be empty.")

    text = f"Subject: {subject}\nBody: {body}"

    response = classify(text, LABELS)

    if not isinstance(response, dict):
        raise ValueError("Invalid API response format.")

    predicted_queue = response.get("top_label")
    scores = response.get("scores")

    valid_labels = {item["name"] for item in LABELS}

    if predicted_queue not in valid_labels:
        raise ValueError("Unexpected classification label.")

    if not isinstance(scores, dict) or predicted_queue not in scores:
        raise ValueError("Missing classification score.")

    confidence = Decimal(str(scores[predicted_queue]))

    if not confidence.is_finite() or not Decimal("0") <= confidence <= Decimal("1"):
        raise ValueError("Invalid confidence score.")

    return {
        "predicted_queue": predicted_queue,
        "confidence": str(confidence)
    }


if __name__ == "__main__":
    result = route_email(
        subject="Incorrect invoice",
        body="I was charged twice for my monthly subscription."
    )

    print(json.dumps(result, indent=2))

