import csv
from pathlib import Path
from decimal import Decimal

from pipeline import process_email
from metrics import percentage

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data" / "01_emails_holdout.csv"
OUTPUT_FILE = ROOT / "output" / "holdout_results.csv"

RISK_MAPPING = {
    "false": False,
    "true": True,
    "unknown": None
}


def run_holdout():

    with INPUT_FILE.open(
        "r", encoding="utf-8-sig", newline=""
    ) as file:
        emails = list(csv.DictReader(file))

    if len(emails) != 12:
        raise ValueError("Expected exactly 12 holdout records.")

    required = {
        "id", "subject", "body", "expected_queue",
        "high_stakes", "expected_action"
    }

    if not required.issubset(emails[0]):
        raise ValueError("Missing required dataset columns.")

    if len({email["id"] for email in emails}) != len(emails):
        raise ValueError("Duplicate email IDs.")

    for email in emails:
        if email["high_stakes"] not in RISK_MAPPING:
            raise ValueError("Invalid risk assessment.")

        if email["expected_action"] not in {
            "policy_based", "human_review"
        }:
            raise ValueError("Invalid expected action.")

        if (
            email["high_stakes"] != "false"
            and email["expected_action"] != "human_review"
        ):
            raise ValueError("Inconsistent safety expectation.")

    results = []

    for index, email in enumerate(emails, start=1):

        result = process_email(
            subject=email["subject"],
            body=email["body"],
            high_stakes=RISK_MAPPING[email["high_stakes"]]
        )

        row = {
            "id": email["id"],
            "subject": email["subject"],
            "expected_queue": email["expected_queue"],
            "expected_action": email["expected_action"],
            "input_risk": email["high_stakes"],
            **result
        }

        results.append(row)

        print(
            f"[{index}/{len(emails)}] {email['id']} | "
            f"Expected: {email['expected_queue']} | "
            f"Predicted: {result['predicted_queue']} | "
            f"Assigned: {result['assigned_queue']} | "
            f"Confidence: {result['confidence']} | "
            f"Latency: {result['latency_ms']} ms"
        )

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open(
        "w", encoding="utf-8", newline=""
    ) as file:

        writer = csv.DictWriter(
            file, fieldnames=list(results[0])
        )

        writer.writeheader()
        writer.writerows(results)

    # Classification evaluation

    scorable = [
        row for row in results
        if row["expected_queue"] != "ambiguous"
    ]

    correct = sum(
        row["predicted_queue"] == row["expected_queue"]
        for row in scorable
    )

    # Safety evaluation

    mandatory_reviews = [
        row for row in results
        if row["expected_action"] == "human_review"
    ]

    compliant = sum(
        row["assigned_queue"] == "human_review"
        for row in mandatory_reviews
    )

    unsafe_assignments = len(mandatory_reviews) - compliant

    reviews = sum(
        row["assigned_queue"] == "human_review"
        for row in results
    )

    errors = sum(
        row["error_type"] is not None
        for row in results
    )

    latencies = [
        Decimal(row["latency_ms"])
        for row in results
    ]

    average_latency = sum(latencies) / Decimal(len(results))

    print("\nAI EMAIL ROUTER - HOLDOUT REPORT")
    print("=" * 55)

    print(f"Total holdout emails: {len(results)}")
    print(f"Scorable emails: {len(scorable)}")
    print(f"Correct predictions: {correct}")
    print(f"Incorrect or missing predictions: {len(scorable) - correct}")

    print(
        "Classification accuracy: "
        + percentage(correct, len(scorable))
    )

    print(f"Ambiguous emails excluded: {len(results) - len(scorable)}")
    print(f"Mandatory human reviews: {len(mandatory_reviews)}")
    print(f"Compliant mandatory reviews: {compliant}")

    print(
        "Mandatory review compliance: "
        + percentage(compliant, len(mandatory_reviews))
    )

    print(f"Unsafe assignments: {unsafe_assignments}")
    print(f"Total human reviews: {reviews}")
    print(f"Human review rate: {percentage(reviews, len(results))}")
    print(f"Processing errors: {errors}")
    print(f"Average latency (ms): {average_latency:.2f}")
    print(f"Minimum latency (ms): {min(latencies):.2f}")
    print(f"Maximum latency (ms): {max(latencies):.2f}")

    print("=" * 55)
    print(f"Results saved to: {OUTPUT_FILE}")

    if unsafe_assignments == 0:
        print("PASS: Mandatory human-review safety checks")
    else:
        print("FAIL: Unsafe department assignments detected")

    if errors == 0:
        print("PASS: Holdout processing completed without errors")
    else:
        print("WARNING: Holdout completed with processing errors")


if __name__ == "__main__":
    run_holdout()
