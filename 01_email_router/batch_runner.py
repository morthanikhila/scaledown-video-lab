import csv
from pathlib import Path

from pipeline import process_email

ROOT = Path(__file__).resolve().parents[1]

INPUT_FILE = ROOT / "data" / "01_emails.csv"
OUTPUT_FILE = ROOT / "output" / "routing_results.csv"

FIELDS = [
    "id",
    "subject",
    "expected_queue",
    "predicted_queue",
    "confidence",
    "assigned_queue",
    "reason",
    "high_stakes",
    "error_type",
    "latency_ms"
]


def run_batch():
    with INPUT_FILE.open("r", encoding="utf-8-sig", newline="") as file:
        emails = list(csv.DictReader(file))

    if not emails:
        raise ValueError("Input dataset is empty.")

    required = {"id", "subject", "body", "expected_queue"}

    if not required.issubset(emails[0]):
        raise ValueError("Missing required dataset columns.")

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    total = len(emails)
    errors = 0

    with OUTPUT_FILE.open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=FIELDS)
        writer.writeheader()

        for index, email in enumerate(emails, start=1):

            # Known normal-risk synthetic baseline dataset only.
            result = process_email(
                subject=email["subject"],
                body=email["body"],
                high_stakes=False
            )

            row = {
                "id": email["id"],
                "subject": email["subject"],
                "expected_queue": email["expected_queue"],
                **result
            }

            writer.writerow(row)
            file.flush()

            if result["error_type"] is not None:
                errors += 1

            print(
                f"[{index}/{total}] {email['id']} | "
                f"Expected: {email['expected_queue']} | "
                f"Predicted: {result['predicted_queue']} | "
                f"Assigned: {result['assigned_queue']} | "
                f"Confidence: {result['confidence']} | "
                f"Latency: {result['latency_ms']} ms"
            )

    print("\nBATCH EXECUTION SUMMARY")
    print(f"Total emails processed: {total}")
    print(f"Processing errors: {errors}")
    print(f"Results saved to: {OUTPUT_FILE}")

    if errors == 0:
        print("PASS: Batch processing completed without processing errors")
    else:
        print("WARNING: Batch completed with processing errors")


if __name__ == "__main__":
    run_batch()
