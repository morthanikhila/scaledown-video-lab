"""Controlled live evaluation of the synthetic meeting pipeline."""

import json
import sys
from datetime import datetime, timezone
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path
from time import perf_counter_ns

PROJECT = Path(__file__).resolve().parent
ROOT = PROJECT.parent

sys.path.insert(0, str(ROOT))

import sd_client

from meeting_summarizer import summarize_meeting



from ground_truth_validator import load_and_validate
from evaluation_adapter import (
    adapt_entities,
    adapt_relationships,
    adapt_summary,
)
from entity_evaluator import (
    build_expected_entities,
    evaluate_entities,
)
from relationship_evaluator import (
    build_expected_relationships,
    evaluate_relationships,
)
from summary_evaluator import (
    build_expected_summary,
    evaluate_summary,
)

import importlib
import ast


def resolve_pipeline_function(name):
    """Locate an existing pipeline function without guessing filenames."""

    matches = []

    for path in PROJECT.glob("*.py"):

        if path.resolve() == Path(__file__).resolve():
            continue

        tree = ast.parse(
            path.read_text(encoding="utf-8-sig")
        )

        if any(
            isinstance(node, ast.FunctionDef)
            and node.name == name
            for node in tree.body
        ):
            matches.append(path.stem)

    if len(matches) != 1:
        raise RuntimeError(
            f"Expected one implementation of {name}"
        )

    module = importlib.import_module(matches[0])

    return getattr(module, name)


extract_meeting = resolve_pipeline_function(
    "extract_meeting"
)

build_association_candidates = resolve_pipeline_function(
    "build_association_candidates"
)

RUNS = 3
PRECISION = Decimal("0.001")


def milliseconds(nanoseconds):

    return str(
        (Decimal(nanoseconds) / Decimal("1000000"))
        .quantize(PRECISION, rounding=ROUND_HALF_UP)
    )


def latency_statistics(samples):

    values = sorted(samples)
    count = len(values)

    if not count:
        return {
            "sample_count": 0,
            "median_ms": None,
            "p95_ms": None,
        }

    middle = count // 2

    if count % 2:
        median = Decimal(values[middle])
    else:
        median = (
            Decimal(values[middle - 1])
            + Decimal(values[middle])
        ) / Decimal(2)

    rank = (95 * count + 99) // 100

    return {
        "sample_count": count,
        "median_ms": milliseconds(median),
        "p95_ms": milliseconds(values[rank - 1]),
        "percentile_method": "nearest_rank",
    }


def run():

    ground_truth, validation = load_and_validate()

    transcript = (
        PROJECT / "data" / "03_meeting.txt"
    ).read_text(encoding="utf-8-sig")

    if validation["synthetic"] is not True:
        raise RuntimeError("Synthetic data required")

    if not callable(sd_client._post):
        raise RuntimeError("Shared transport unavailable")

    expected_entities = build_expected_entities(
        ground_truth
    )

    expected_relationships = build_expected_relationships(
        ground_truth
    )

    expected_summary = build_expected_summary(
        ground_truth
    )

    records = []

    timings = {
        "extract": [],
        "summarize": [],
    }

    attempts = 0

    for number in range(1, RUNS + 1):

        for model in ("extract", "summarize"):

            print(
                f"Run {number}/{RUNS}: {model}",
                flush=True,
            )

            record = {
                "run": number,
                "model": model,
                "status": "failed",
                "transport_latency_ms": None,
                "end_to_end_latency_ms": None,
                "metrics": None,
                "human_review_required": True,
                "automatic_approval": False,
            }

            transport_samples = []
            transport_completed = []

            def timed_transport(endpoint, payload):

                nonlocal attempts

                if attempts >= RUNS * 2:
                    raise RuntimeError(
                        "Transport invocation limit reached"
                    )

                if payload["messages"][-1]["content"] != transcript:
                    raise RuntimeError(
                        "Original transcript integrity failure"
                    )

                attempts += 1

                start = perf_counter_ns()

                try:
                    response = sd_client._post(
                        endpoint, payload
                    )

                    transport_completed.append(True)

                    return response

                finally:
                    transport_samples.append(
                        perf_counter_ns() - start
                    )

            start = perf_counter_ns()
            stage = "pipeline"

            try:

                if model == "extract":

                    extracted = extract_meeting(
                        transcript, timed_transport
                    )

                    stage = "evaluation"

                    entities = adapt_entities(
                        extracted
                    )

                    associations = build_association_candidates(
                        transcript, extracted
                    )

                    relationships = adapt_relationships(
                        associations
                    )

                    entity_metrics = evaluate_entities(
                        expected_entities,
                        entities["predictions"],
                    )

                    relationship_metrics = evaluate_relationships(
                        expected_relationships,
                        relationships["predictions"],
                    )

                    record["metrics"] = {
                        "raw_entity_metrics": entity_metrics["overall"],
                        "entity_metrics_by_type": entity_metrics["per_type"],
                        "source_assisted_relationship_metrics": (
                            relationship_metrics
                        ),
                        "complete_candidates": (
                            relationships["complete_candidate_count"]
                        ),
                        "unresolved_candidates": (
                            relationships["unresolved_candidate_count"]
                        ),
                        "unresolved_details": (
                            relationships["unresolved_candidates"]
                        ),
                    }

                else:

                    summarized = summarize_meeting(
                        transcript, timed_transport
                    )

                    stage = "evaluation"

                    adapted = adapt_summary(
                        summarized
                    )

                    metrics = None

                    if adapted["measurement_status"] == "eligible":

                        metrics = evaluate_summary(
                            expected_summary,
                            adapted["predictions"],
                        )

                    record["metrics"] = {
                        "structured_measurement_status": (
                            adapted["measurement_status"]
                        ),
                        "reason": adapted["reason"],
                        "structured_metrics": metrics,
                        "summary_text": adapted["summary_text"],
                        "semantic_factual_accuracy": None,
                        "confirmed_hallucinations": None,
                    }

                record["status"] = "completed"

            except Exception as exc:

                record["error_type"] = type(exc).__name__
                record["failure_stage"] = stage

            finally:

                elapsed = perf_counter_ns() - start

                record["end_to_end_latency_ms"] = (
                    milliseconds(elapsed)
                )

                if transport_samples:

                    duration = sum(transport_samples)

                    record["transport_latency_ms"] = (
                        milliseconds(duration)
                    )

                    if transport_completed:
                        timings[model].append(duration)

                records.append(record)

                print(
                    "Status:", record["status"],
                    "| Transport ms:",
                    record["transport_latency_ms"],
                    "| End-to-end ms:",
                    record["end_to_end_latency_ms"],
                    flush=True,
                )

                if record["status"] == "failed":
                    print(
                        "Failure:",
                        record["error_type"],
                        "| Stage:",
                        record["failure_stage"],
                    )

    completed = sum(
        row["status"] == "completed"
        for row in records
    )

    report = {
        "report_version": "1.0",
        "measurement_mode": "controlled_live_evaluation",
        "timestamp_utc": datetime.now(
            timezone.utc
        ).isoformat(),
        "meeting_id": validation["meeting_id"],
        "synthetic": True,
        "unique_dataset_count": 1,
        "runs_per_model": RUNS,
        "transport_invocations": attempts,
        "completed_evaluations": completed,
        "failed_evaluations": len(records) - completed,
        "transcript_sha256": validation["transcript_sha256"],
        "ground_truth_sha256": validation["ground_truth_sha256"],
        "transport_latency": {
            model: latency_statistics(samples)
            for model, samples in timings.items()
        },
        "records": records,
        "human_review_required": True,
        "automatic_approvals": 0,
        "semantic_factual_accuracy": None,
        "production_benchmark": False,
    }

    output = ROOT / "output" / "03_meeting_tracker"
    output.mkdir(parents=True, exist_ok=True)

    path = output / "live_evaluation.json"

    serialized = json.dumps(
        report,
        indent=2,
        allow_nan=False,
    )

    if json.loads(serialized) != report:
        raise RuntimeError("JSON round-trip failed")

    path.write_text(
        serialized + "\n",
        encoding="utf-8",
    )

    print("\n=== LIVE EVALUATION RESULTS ===")

    for row in records:

        print(
            "Run:", row["run"],
            "| Model:", row["model"],
            "| Status:", row["status"],
        )

        metrics = row["metrics"]

        if metrics is None:
            continue

        if row["model"] == "extract":

            print(
                "Entity F1:",
                metrics["raw_entity_metrics"]["f1"],
            )

            print(
                "Relationship F1:",
                metrics[
                    "source_assisted_relationship_metrics"
                ]["complete_relationships"]["f1"],
            )

            print(
                "Unresolved candidates:",
                metrics["unresolved_candidates"],
            )

        else:

            print(
                "Structured summary:",
                metrics["structured_measurement_status"],
            )

            print(
                "Summary exact-match F1:",
                (
                    metrics["structured_metrics"][
                        "overall_exact_match"
                    ]["f1"]
                    if metrics["structured_metrics"]
                    is not None else None
                ),
            )

    print("\n=== LATENCY STATISTICS ===")

    print(json.dumps(
        report["transport_latency"],
        indent=2,
    ))

    print("\n========================================")
    print(" BLOCK 1 - LIVE EVALUATION COMPLETED")
    print("========================================")
    print("Transport invocations:", attempts)
    print("Completed evaluations:", completed)
    print("Failed evaluations:", len(records) - completed)
    print("Unique synthetic datasets: 1")
    print("JSON round-trip: PASS")
    print("Human review: REQUIRED")
    print("Automatic approvals: 0")
    print("Report:", path.relative_to(ROOT))
    print("Production benchmark: NO")
    print("========================================")


if __name__ == "__main__":
    run()
