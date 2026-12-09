import csv
from pathlib import Path
from decimal import Decimal

ROOT = Path(__file__).resolve().parents[1]
RESULTS_FILE = ROOT / "output" / "routing_results.csv"


def percentage(count, total):
    if total == 0:
        return "N/A"

    value = Decimal(count) / Decimal(total) * Decimal("100")
    return f"{value:.2f}%"


def calculate_metrics():
    with RESULTS_FILE.open("r", encoding="utf-8-sig", newline="") as file:
        rows = list(csv.DictReader(file))

    total = len(rows)

    if total == 0:
        raise ValueError("No routing results available.")

    correct = sum(
        row["predicted_queue"] == row["expected_queue"]
        for row in rows
    )

    reviews = sum(
        row["assigned_queue"] == "human_review"
        for row in rows
    )

    routed = total - reviews

    correct_routes = sum(
        row["assigned_queue"] == row["expected_queue"]
        for row in rows
    )

    errors = sum(
        bool(row["error_type"])
        for row in rows
    )

    latencies = [
        Decimal(row["latency_ms"])
        for row in rows
    ]

    average_latency = sum(latencies) / Decimal(total)

    return {
        "Total emails": total,
        "Correct predictions": correct,
        "Incorrect or missing predictions": total - correct,
        "Classification accuracy": percentage(correct, total),
        "Human review count": reviews,
        "Human review rate": percentage(reviews, total),
        "Department assignments": routed,
        "Routing coverage": percentage(routed, total),
        "Routing accuracy": percentage(correct_routes, routed),
        "Processing errors": errors,
        "Processing error rate": percentage(errors, total),
        "Average latency (ms)": f"{average_latency:.2f}",
        "Minimum latency (ms)": f"{min(latencies):.2f}",
        "Maximum latency (ms)": f"{max(latencies):.2f}"
    }


if __name__ == "__main__":
    metrics = calculate_metrics()

    print("\nAI EMAIL ROUTER - PERFORMANCE REPORT")
    print("=" * 50)

    for name, value in metrics.items():
        print(f"{name:<35}: {value}")

    print("=" * 50)
    print("PASS: Performance metrics calculated")
