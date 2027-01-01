"""Adapt validated meeting predictions for independent evaluation."""

from copy import deepcopy
import json

from entity_evaluator import (
    ENTITY_TYPES,
    entity_counter,
    EntityEvaluationError,
)

from relationship_evaluator import (
    RELATIONSHIP_FIELDS,
    normalize_relationships,
    RelationshipEvaluationError,
)

from summary_evaluator import (
    validate_summary,
    SummaryEvaluationError,
)


class EvaluationAdapterError(ValueError):
    """Raised when a prediction violates the adapter contract."""


def require_object(value, label):
    """Require a dictionary at an integration boundary."""

    if not isinstance(value, dict):
        raise EvaluationAdapterError(
            f"{label} must be an object"
        )


def require_review_boundary(response):
    """Prevent evaluation from bypassing mandatory review."""

    require_object(response, "Response")

    if response.get("human_review_required") is not True:
        raise EvaluationAdapterError(
            "Mandatory human review flag missing"
        )

    if response.get("approval_status") != "pending_review":
        raise EvaluationAdapterError(
            "Unexpected approval status"
        )


def require_validated_response(response):
    """Require successful structural validation."""

    require_review_boundary(response)

    if response.get("structural_validation_passed") is not True:
        raise EvaluationAdapterError(
            "Structural validation required"
        )

    if response.get("finish_reason") != "stop":
        raise EvaluationAdapterError(
            "Successful completion required"
        )


def adapt_entities(extraction):
    """Preserve raw entity predictions without reference correction."""

    require_validated_response(extraction)

    entities = extraction.get("entities")

    if not isinstance(entities, list):
        raise EvaluationAdapterError(
            "Extracted entities must be a list"
        )

    try:
        entity_counter(entities)

    except EntityEvaluationError as exc:

        raise EvaluationAdapterError(
            "Invalid extracted entity structure"
        ) from exc

    predictions = [
        {
            "type": entity["type"],
            "text": entity["text"],
        }
        for entity in entities
    ]

    unknown_types = sorted({
        entity["type"].strip().casefold()
        for entity in predictions
        if entity["type"].strip().casefold()
        not in ENTITY_TYPES
    })

    return {
        "measurement_status": "eligible",
        "measurement_scope": "raw_model_entities",
        "predictions": predictions,
        "prediction_count": len(predictions),
        "unknown_entity_types": unknown_types,
        "human_review_required": True,
        "automatic_approval": False,
    }


def adapt_relationships(association_report):
    """Separate complete candidates from unresolved assignments."""

    require_object(
        association_report,
        "Association report",
    )

    approvals = association_report.get(
        "automatic_approvals"
    )

    if type(approvals) is not int or approvals != 0:
        raise EvaluationAdapterError(
            "Zero automatic approvals required"
        )

    candidates = association_report.get(
        "candidates"
    )

    if not isinstance(candidates, list):
        raise EvaluationAdapterError(
            "Association candidates must be a list"
        )

    complete = []

    unresolved = []

    for index, candidate in enumerate(candidates):

        require_review_boundary(candidate)

        if candidate.get("association_verified") is not False:
            raise EvaluationAdapterError(
                f"Candidate {index}: unexpected verification state"
            )

        relationship = {
            field: candidate.get(field)
            for field in RELATIONSHIP_FIELDS
        }

        missing_fields = [
            field
            for field, value in relationship.items()
            if value is None
        ]

        for field, value in relationship.items():

            if value is not None and (
                not isinstance(value, str)
                or not value.strip()
            ):
                raise EvaluationAdapterError(
                    f"Candidate {index}: invalid {field}"
                )

        reasons = candidate.get(
            "review_reasons",
            [],
        )

        if not isinstance(reasons, list) or any(
            not isinstance(reason, str)
            for reason in reasons
        ):
            raise EvaluationAdapterError(
                f"Candidate {index}: invalid review reasons"
            )

        if missing_fields:

            unresolved.append({
                "candidate_index": index,
                **relationship,
                "missing_fields": missing_fields,
                "review_reasons": deepcopy(reasons),
                "human_review_required": True,
            })

            continue

        try:

            normalize_relationships(
                [relationship]
            )

        except RelationshipEvaluationError as exc:

            raise EvaluationAdapterError(
                f"Candidate {index}: invalid relationship"
            ) from exc

        complete.append(relationship)

    return {
        "measurement_status": "eligible",
        "measurement_scope": (
            "source_assisted_complete_candidates"
        ),
        "predictions": complete,
        "total_candidate_count": len(candidates),
        "complete_candidate_count": len(complete),
        "unresolved_candidate_count": len(unresolved),
        "unresolved_candidates": unresolved,
        "partial_candidates_scored": False,
        "associations_verified": False,
        "human_review_required": True,
        "automatic_approval": False,
    }


def reject_duplicate_keys(pairs):
    """Reject ambiguous structured summary JSON."""

    result = {}

    for key, value in pairs:

        if key in result:
            raise EvaluationAdapterError(
                "Duplicate structured summary key"
            )

        result[key] = value

    return result


def reject_nonfinite(value):
    """Reject nonstandard JSON numeric constants."""

    raise EvaluationAdapterError(
        "Non-finite structured summary constant"
    )


def adapt_summary(summary_response):
    """Evaluate structured summaries only when the contract permits."""

    require_validated_response(
        summary_response
    )

    text = summary_response.get("summary")

    if not isinstance(text, str) or not text.strip():
        raise EvaluationAdapterError(
            "Summary must be a non-empty string"
        )

    result = {
        "measurement_status": "unavailable",
        "measurement_scope": (
            "structured_summary_exact_match"
        ),
        "reason": None,
        "predictions": None,
        "summary_text": text,
        "human_review_required": True,
        "automatic_approval": False,
        "semantic_factual_accuracy": None,
    }

    stripped = text.strip()

    if not stripped.startswith("{"):

        result["reason"] = (
            "unstructured_summary_requires_review"
        )

        return result

    try:

        parsed = json.loads(
            stripped,
            object_pairs_hook=reject_duplicate_keys,
            parse_constant=reject_nonfinite,
        )

        validate_summary(parsed)

    except (
        json.JSONDecodeError,
        SummaryEvaluationError,
        EvaluationAdapterError,
    ):

        result["reason"] = (
            "invalid_structured_summary_contract"
        )

        return result

    result["measurement_status"] = "eligible"

    result["predictions"] = deepcopy(parsed)

    return result


def adapt_predictions(
    extraction,
    association_report,
    summary_response,
):
    """Prepare prediction data without accessing ground truth."""

    return {
        "adapter_version": "1.0",
        "entities": adapt_entities(extraction),
        "relationships": adapt_relationships(
            association_report
        ),
        "summary": adapt_summary(
            summary_response
        ),
        "human_review_required": True,
        "automatic_approval": False,
    }


def run_offline_demo():
    """Verify adapter behavior using fictional controlled fixtures."""

    extraction = {
        "entities": [
            {
                "type": "action",
                "text": "Review fictional test report",
            },
            {
                "type": "owner",
                "text": "Ava",
            },
            {
                "type": "due_date",
                "text": "2027-01-04",
            },
            {
                "type": "action",
                "text": "Update fictional checklist",
            },
        ],
        "structural_validation_passed": True,
        "finish_reason": "stop",
        "human_review_required": True,
        "approval_status": "pending_review",
    }

    association_report = {
        "automatic_approvals": 0,
        "candidates": [
            {
                "action": "Review fictional test report",
                "owner": "Ava",
                "due_date": "2027-01-04",
                "association_verified": False,
                "human_review_required": True,
                "approval_status": "pending_review",
                "review_reasons": [],
            },
            {
                "action": "Update fictional checklist",
                "owner": None,
                "due_date": None,
                "association_verified": False,
                "human_review_required": True,
                "approval_status": "pending_review",
                "review_reasons": [
                    "owner_missing",
                    "deadline_missing",
                ],
            },
        ],
    }

    summary_response = {
        "summary": (
            "Ava will review the fictional test report. "
            "The checklist assignment remains unresolved."
        ),
        "structural_validation_passed": True,
        "finish_reason": "stop",
        "human_review_required": True,
        "approval_status": "pending_review",
    }

    originals = deepcopy((
        extraction,
        association_report,
        summary_response,
    ))

    report = adapt_predictions(
        extraction,
        association_report,
        summary_response,
    )

    checks = {
        "entity_count": (
            report["entities"]["prediction_count"] == 4
        ),
        "complete_relationship_count": (
            report["relationships"][
                "complete_candidate_count"
            ] == 1
        ),
        "unresolved_relationship_count": (
            report["relationships"][
                "unresolved_candidate_count"
            ] == 1
        ),
        "unstructured_summary_unavailable": (
            report["summary"]["measurement_status"]
            == "unavailable"
        ),
        "unstructured_summary_preserved": (
            report["summary"]["summary_text"]
            == summary_response["summary"]
        ),
        "mandatory_review": (
            report["human_review_required"] is True
        ),
        "automatic_approval_disabled": (
            report["automatic_approval"] is False
        ),
        "input_immutability": (
            originals == (
                extraction,
                association_report,
                summary_response,
            )
        ),
    }

    structured_response = deepcopy(
        summary_response
    )

    structured_response["summary"] = json.dumps({
        "decisions": [],
        "actions": [
            "Review fictional test report | Ava | 2027-01-04"
        ],
        "risks": [],
        "open_questions": [],
    })

    structured = adapt_summary(
        structured_response
    )

    checks["structured_summary_eligible"] = (
        structured["measurement_status"]
        == "eligible"
    )

    malformed_response = deepcopy(
        summary_response
    )

    malformed_response["summary"] = (
        '{"decisions": [], "decisions": []}'
    )

    malformed = adapt_summary(
        malformed_response
    )

    checks["duplicate_summary_keys_rejected"] = (
        malformed["measurement_status"]
        == "unavailable"
        and malformed["predictions"] is None
    )

    checks["json_round_trip"] = (
        json.loads(
            json.dumps(report, allow_nan=False)
        ) == report
    )

    for name, passed in checks.items():

        if not passed:
            raise EvaluationAdapterError(
                f"Controlled adapter check failed: {name}"
            )

        print(f"PASS: {name}")

    print(f"Controlled adapter checks: {len(checks)}")

    print(json.dumps({
        "measurement_mode": "offline_controlled_fixture",
        "live_ai_measurement": False,
        "adapter_report": report,
    }, indent=2, allow_nan=False))


if __name__ == "__main__":
    run_offline_demo()
