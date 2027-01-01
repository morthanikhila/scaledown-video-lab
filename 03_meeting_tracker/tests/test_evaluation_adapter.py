"""Offline regression tests for meeting evaluation adapters."""

import copy
import json
import sys
import unittest

from pathlib import Path
from unittest.mock import Mock


PROJECT = Path(__file__).resolve().parents[1]

if str(PROJECT) not in sys.path:
    sys.path.insert(0, str(PROJECT))


from evaluation_adapter import (
    EvaluationAdapterError,
    adapt_entities,
    adapt_relationships,
    adapt_summary,
    adapt_predictions,
)

from entity_evaluator import evaluate_entities
from relationship_evaluator import evaluate_relationships
from summary_evaluator import evaluate_summary

# Reuse the existing verified pipeline test interfaces.
from test_meeting_pipeline import (
    summarize_meeting,
    extract_meeting,
    build_association_candidates,
    TRANSCRIPT,
    fixture_entities,
    response,
)


def validated_response(**fields):
    """Construct a controlled validated response."""

    return {
        "structural_validation_passed": True,
        "finish_reason": "stop",
        "human_review_required": True,
        "approval_status": "pending_review",
        **fields,
    }


def entity(entity_type, text):

    return {
        "type": entity_type,
        "text": text,
    }


def candidate(**fields):

    return {
        "action": "Review fictional report",
        "owner": "Ava",
        "due_date": "2027-01-04",
        "association_verified": False,
        "human_review_required": True,
        "approval_status": "pending_review",
        "review_reasons": [],
        **fields,
    }


def association_report(*candidates):

    return {
        "automatic_approvals": 0,
        "candidates": list(candidates),
    }


def structured_summary():

    return {
        "decisions": [
            "Approve fictional pilot"
        ],
        "actions": [
            "Review fictional report | Ava | 2027-01-04"
        ],
        "risks": [],
        "open_questions": [],
    }


class TestEvaluationAdapter(unittest.TestCase):

    def setUp(self):

        self.extraction = validated_response(
            entities=[
                entity("action", "Review fictional report"),
                entity("owner", "Ava"),
                entity("due_date", "2027-01-04"),
            ]
        )

        self.associations = association_report(
            candidate()
        )

        self.summary = validated_response(
            summary="A fictional pilot was approved."
        )

    # ------------------------------------------
    # Entity adaptation: 7 tests
    # ------------------------------------------

    def test_01_valid_entities_preserved(self):

        result = adapt_entities(self.extraction)

        self.assertEqual(
            result["predictions"],
            self.extraction["entities"],
        )

        self.assertEqual(
            result["prediction_count"], 3
        )

        self.assertEqual(
            result["measurement_status"],
            "eligible",
        )

    def test_02_duplicate_entities_preserved(self):

        self.extraction["entities"].append(
            entity("owner", "Ava")
        )

        result = adapt_entities(self.extraction)

        self.assertEqual(
            result["prediction_count"], 4
        )

        self.assertEqual(
            result["predictions"].count(
                entity("owner", "Ava")
            ),
            2,
        )

    def test_03_empty_entity_list_eligible(self):

        self.extraction["entities"] = []

        result = adapt_entities(self.extraction)

        self.assertEqual(
            result["prediction_count"], 0
        )

        self.assertEqual(
            result["measurement_status"],
            "eligible",
        )

    def test_04_unknown_entity_type_preserved(self):

        self.extraction["entities"].append(
            entity("unexpected_type", "Fictional value")
        )

        result = adapt_entities(self.extraction)

        self.assertEqual(
            result["unknown_entity_types"],
            ["unexpected_type"],
        )

        self.assertEqual(
            result["prediction_count"], 4
        )

    def test_05_non_list_entities_rejected(self):

        self.extraction["entities"] = {}

        with self.assertRaises(EvaluationAdapterError):

            adapt_entities(self.extraction)

    def test_06_invalid_entity_text_rejected(self):

        for value in (None, "", " ", 123, True):

            with self.subTest(value=value):

                extraction = validated_response(
                    entities=[entity("owner", value)]
                )

                with self.assertRaises(
                    EvaluationAdapterError
                ):
                    adapt_entities(extraction)

    def test_07_extra_entity_metadata_not_scored(self):

        self.extraction["entities"][0]["metadata"] = (
            "Fictional metadata"
        )

        result = adapt_entities(self.extraction)

        self.assertEqual(
            set(result["predictions"][0]),
            {"type", "text"},
        )

    # ------------------------------------------
    # Relationship adaptation: 8 tests
    # ------------------------------------------

    def test_08_complete_candidate_preserved(self):

        result = adapt_relationships(
            self.associations
        )

        self.assertEqual(
            result["predictions"],
            [{
                "action": "Review fictional report",
                "owner": "Ava",
                "due_date": "2027-01-04",
            }],
        )

        self.assertEqual(
            result["complete_candidate_count"], 1
        )

    def test_09_missing_owner_retained(self):

        report = association_report(
            candidate(
                owner=None,
                review_reasons=["owner_missing"],
            )
        )

        result = adapt_relationships(report)

        self.assertEqual(
            result["unresolved_candidate_count"], 1
        )

        self.assertEqual(
            result["predictions"], []
        )

        unresolved = result["unresolved_candidates"][0]

        self.assertEqual(
            unresolved["missing_fields"],
            ["owner"],
        )

        self.assertIsNone(unresolved["owner"])

    def test_10_missing_deadline_retained(self):

        report = association_report(
            candidate(due_date=None)
        )

        result = adapt_relationships(report)

        self.assertEqual(
            result["unresolved_candidates"][0][
                "missing_fields"
            ],
            ["due_date"],
        )

    def test_11_mixed_candidate_counts(self):

        report = association_report(
            candidate(),
            candidate(owner=None, due_date=None),
        )

        result = adapt_relationships(report)

        self.assertEqual(
            result["total_candidate_count"], 2
        )

        self.assertEqual(
            result["complete_candidate_count"], 1
        )

        self.assertEqual(
            result["unresolved_candidate_count"], 1
        )

        self.assertFalse(
            result["partial_candidates_scored"]
        )

    def test_12_empty_candidate_list_eligible(self):

        result = adapt_relationships(
            association_report()
        )

        self.assertEqual(
            result["measurement_status"],
            "eligible",
        )

        self.assertEqual(
            result["total_candidate_count"], 0
        )

    def test_13_automatic_approval_rejected(self):

        for value in (1, True, False, "0", None):

            with self.subTest(value=value):

                report = copy.deepcopy(
                    self.associations
                )

                report["automatic_approvals"] = value

                with self.assertRaises(
                    EvaluationAdapterError
                ):
                    adapt_relationships(report)

    def test_14_verified_candidate_rejected(self):

        report = association_report(
            candidate(association_verified=True)
        )

        with self.assertRaises(EvaluationAdapterError):

            adapt_relationships(report)

    def test_15_invalid_candidate_fields_rejected(self):

        invalid_cases = [
            candidate(owner=""),
            candidate(due_date=123),
            candidate(review_reasons="ambiguous"),
            candidate(review_reasons=[123]),
        ]

        for row in invalid_cases:

            with self.subTest(row=row):

                with self.assertRaises(
                    EvaluationAdapterError
                ):
                    adapt_relationships(
                        association_report(row)
                    )

    # ------------------------------------------
    # Summary adaptation: 8 tests
    # ------------------------------------------

    def test_16_natural_language_summary_preserved(self):

        result = adapt_summary(self.summary)

        self.assertEqual(
            result["summary_text"],
            self.summary["summary"],
        )

        self.assertEqual(
            result["measurement_status"],
            "unavailable",
        )

        self.assertIsNone(result["predictions"])

    def test_17_structured_summary_eligible(self):

        expected = structured_summary()

        result = adapt_summary(
            validated_response(
                summary=json.dumps(expected)
            )
        )

        self.assertEqual(
            result["measurement_status"],
            "eligible",
        )

        self.assertEqual(
            result["predictions"], expected
        )

    def test_18_malformed_summary_json_unavailable(self):

        result = adapt_summary(
            validated_response(
                summary='{"decisions": ['
            )
        )

        self.assertEqual(
            result["reason"],
            "invalid_structured_summary_contract",
        )

        self.assertIsNone(result["predictions"])

    def test_19_duplicate_summary_keys_rejected(self):

        result = adapt_summary(
            validated_response(
                summary='{"decisions": [], "decisions": []}'
            )
        )

        self.assertEqual(
            result["measurement_status"],
            "unavailable",
        )

        self.assertIsNone(result["predictions"])

    def test_20_nonfinite_summary_constants_rejected(self):

        for value in ("NaN", "Infinity", "-Infinity"):

            with self.subTest(value=value):

                result = adapt_summary(
                    validated_response(
                        summary=(
                            '{"decisions": ['
                            + value
                            + '], "actions": [], '
                            '"risks": [], "open_questions": []}'
                        )
                    )
                )

                self.assertEqual(
                    result["measurement_status"],
                    "unavailable",
                )

                self.assertIsNone(
                    result["predictions"]
                )

    def test_21_missing_summary_category_unavailable(self):

        summary = structured_summary()

        del summary["risks"]

        result = adapt_summary(
            validated_response(
                summary=json.dumps(summary)
            )
        )

        self.assertEqual(
            result["measurement_status"],
            "unavailable",
        )

    def test_22_extra_summary_category_unavailable(self):

        summary = structured_summary()

        summary["recommendations"] = []

        result = adapt_summary(
            validated_response(
                summary=json.dumps(summary)
            )
        )

        self.assertEqual(
            result["measurement_status"],
            "unavailable",
        )

    def test_23_invalid_summary_text_rejected(self):

        for value in (None, "", " ", 123, []):

            with self.subTest(value=value):

                with self.assertRaises(
                    EvaluationAdapterError
                ):
                    adapt_summary(
                        validated_response(
                            summary=value
                        )
                    )

    # ------------------------------------------
    # Safety and data integrity: 4 tests
    # ------------------------------------------

    def test_24_missing_review_boundary_rejected(self):

        for field, value in (
            ("human_review_required", False),
            ("approval_status", "approved"),
            ("structural_validation_passed", False),
            ("finish_reason", "length"),
        ):

            with self.subTest(field=field):

                extraction = copy.deepcopy(
                    self.extraction
                )

                extraction[field] = value

                with self.assertRaises(
                    EvaluationAdapterError
                ):
                    adapt_entities(extraction)

                summary = copy.deepcopy(
                    self.summary
                )

                summary[field] = value

                with self.assertRaises(
                    EvaluationAdapterError
                ):
                    adapt_summary(summary)

    def test_25_candidate_review_boundary_enforced(self):

        for row in (
            candidate(human_review_required=False),
            candidate(approval_status="approved"),
        ):

            with self.subTest(row=row):

                with self.assertRaises(
                    EvaluationAdapterError
                ):
                    adapt_relationships(
                        association_report(row)
                    )

    def test_26_inputs_remain_unchanged(self):

        original = copy.deepcopy((
            self.extraction,
            self.associations,
            self.summary,
        ))

        adapt_predictions(
            self.extraction,
            self.associations,
            self.summary,
        )

        self.assertEqual(
            original,
            (
                self.extraction,
                self.associations,
                self.summary,
            ),
        )

    def test_27_json_and_review_safety(self):

        result = adapt_predictions(
            self.extraction,
            self.associations,
            self.summary,
        )

        serialized = json.dumps(
            result,
            allow_nan=False,
        )

        self.assertEqual(
            json.loads(serialized), result
        )

        for section in (
            result,
            result["entities"],
            result["relationships"],
            result["summary"],
        ):

            self.assertIs(
                section["human_review_required"],
                True,
            )

            self.assertIs(
                section["automatic_approval"],
                False,
            )

        self.assertIsNone(
            result["summary"][
                "semantic_factual_accuracy"
            ]
        )

    # ------------------------------------------
    # Mocked pipeline integration: 3 tests
    # ------------------------------------------

    def test_28_extract_pipeline_to_entity_evaluator(self):

        entities = fixture_entities()

        transport = Mock(
            return_value=response({
                "entities": entities
            })
        )

        extracted = extract_meeting(
            TRANSCRIPT, transport
        )

        adapted = adapt_entities(extracted)

        expected = [
            {
                "type": item["type"],
                "text": item["text"],
            }
            for item in entities
        ]

        evaluation = evaluate_entities(
            expected,
            adapted["predictions"],
        )

        self.assertEqual(
            evaluation["overall"]["f1"],
            "1.0000",
        )

        transport.assert_called_once()

        self.assertEqual(
            transport.call_args.args[1][
                "messages"
            ][-1]["content"],
            TRANSCRIPT,
        )

    def test_29_association_pipeline_to_relationship_evaluator(self):

        transport = Mock(
            return_value=response({
                "entities": fixture_entities()
            })
        )

        extracted = extract_meeting(
            TRANSCRIPT, transport
        )

        associations = build_association_candidates(
            TRANSCRIPT, extracted
        )

        adapted = adapt_relationships(
            associations
        )

        self.assertEqual(
            adapted["total_candidate_count"], 3
        )

        self.assertEqual(
            adapted["complete_candidate_count"], 3
        )

        self.assertEqual(
            adapted["unresolved_candidate_count"], 0
        )

        expected = [
            {
                "action": row["action"],
                "owner": row["owner"],
                "due_date": row["due_date"],
            }
            for row in associations["candidates"]
        ]

        evaluation = evaluate_relationships(
            expected,
            adapted["predictions"],
        )

        self.assertEqual(
            evaluation["complete_relationships"]["f1"],
            "1.0000",
        )

        self.assertFalse(
            adapted["associations_verified"]
        )

        transport.assert_called_once()

    def test_30_summarize_pipeline_to_summary_evaluator(self):

        expected = structured_summary()

        transport = Mock(
            return_value=response({
                "summary": json.dumps(expected)
            })
        )

        summarized = summarize_meeting(
            TRANSCRIPT, transport
        )

        adapted = adapt_summary(
            summarized
        )

        self.assertEqual(
            adapted["measurement_status"],
            "eligible",
        )

        evaluation = evaluate_summary(
            expected,
            adapted["predictions"],
        )

        self.assertEqual(
            evaluation["overall_exact_match"]["f1"],
            "1.0000",
        )

        self.assertTrue(
            evaluation["human_review_required"]
        )

        transport.assert_called_once()

        self.assertEqual(
            transport.call_args.args[1][
                "messages"
            ][-1]["content"],
            TRANSCRIPT,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
