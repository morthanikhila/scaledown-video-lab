"""Persistent offline regression tests for Project 03.

All responses and meeting examples are fictional.
These tests do not contact the ScaleDown API.
"""

import json
import sys
import unittest

from hashlib import sha256
from pathlib import Path
from unittest.mock import Mock

sys.dont_write_bytecode = True

PROJECT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT))

from response_validator import (
    ResponseValidationError,
    validate_summary_response,
)

from meeting_summarizer import (
    build_summary_request,
    summarize_meeting,
)

from meeting_extractor import (
    build_extract_request,
    validate_extract_response,
    extract_meeting,
)

from source_evidence import (
    find_source_matches,
    evaluate_confidence,
    validate_entity_evidence,
    validate_extraction_evidence,
)

from association_validator import (
    build_association_candidates,
)


TRANSCRIPT = (
    "Ava: I will submit the test plan by Friday.\n"
    "Ben: I will review the checklist by Monday.\n"
    "Maya: I will update the risk register by Tuesday."
)


def envelope(content, reason="stop"):
    return {
        "choices": [
            {
                "finish_reason": reason,
                "message": {"content": content},
            }
        ]
    }


def response(data, reason="stop"):
    return envelope(json.dumps(data), reason)


def entity(kind, text, confidence="0.95"):
    return {
        "type": kind,
        "text": text,
        "confidence": confidence,
    }


def fixture_entities():
    return [
        entity("owner", "Maya"),
        entity("due_date", "Monday"),
        entity("action", "submit the test plan"),
        entity("owner", "Ben"),
        entity("due_date", "Tuesday"),
        entity("action", "review the checklist"),
        entity("owner", "Ava"),
        entity("due_date", "Friday"),
        entity("action", "update the risk register"),
    ]


def extraction(transcript, entities):
    return {
        "source_sha256": sha256(
            transcript.encode("utf-8")
        ).hexdigest(),
        "structural_validation_passed": True,
        "entities": entities,
    }


def associations(transcript, entities):
    return build_association_candidates(
        transcript,
        extraction(transcript, entities),
    )


class TestResponseValidation(unittest.TestCase):

    def test_valid_summary(self):
        result = validate_summary_response(
            response({"summary": "Fictional recap"})
        )
        self.assertTrue(
            result["structural_validation_passed"]
        )

    def test_invalid_outer_response(self):
        with self.assertRaises(ResponseValidationError):
            validate_summary_response([])

    def test_missing_choices(self):
        with self.assertRaises(ResponseValidationError):
            validate_summary_response({})

    def test_multiple_choices(self):
        raw = response({"summary": "Example"})
        raw["choices"] *= 2
        with self.assertRaises(ResponseValidationError):
            validate_summary_response(raw)

    def test_truncated_completion(self):
        with self.assertRaises(ResponseValidationError):
            validate_summary_response(
                response({"summary": "Partial"}, "length")
            )

    def test_missing_completion_status(self):
        raw = response({"summary": "Example"})
        del raw["choices"][0]["finish_reason"]
        with self.assertRaises(ResponseValidationError):
            validate_summary_response(raw)

    def test_invalid_json(self):
        with self.assertRaises(ResponseValidationError):
            validate_summary_response(envelope("{broken"))

    def test_duplicate_json_keys(self):
        with self.assertRaises(ResponseValidationError):
            validate_summary_response(
                envelope('{"summary":"A","summary":"B"}')
            )

    def test_nonstandard_json_constant(self):
        with self.assertRaises(ResponseValidationError):
            validate_summary_response(
                envelope('{"summary":"A","score":NaN}')
            )

    def test_invalid_summary_values(self):
        for value in (None, "", " ", 123, []):
            with self.subTest(value=value):
                with self.assertRaises(
                    ResponseValidationError
                ):
                    validate_summary_response(
                        response({"summary": value})
                    )


class TestSummarizeIntegration(unittest.TestCase):

    def test_original_transcript_preserved(self):
        payload = build_summary_request(TRANSCRIPT)
        self.assertEqual(payload["model"], "summarize")
        self.assertEqual(
            payload["messages"][-1]["content"],
            TRANSCRIPT,
        )

    def test_four_headings_requested(self):
        instructions = build_summary_request(
            TRANSCRIPT
        )["messages"][0]["content"]

        for heading in (
            "Decisions",
            "Action Items",
            "Risks",
            "Open Questions",
        ):
            self.assertIn(heading, instructions)

    def test_invalid_transcript_no_transport_call(self):
        for value in ("", " ", None, 123):
            with self.subTest(value=value):
                transport = Mock()
                with self.assertRaises(
                    (TypeError, ValueError)
                ):
                    summarize_meeting(value, transport)
                transport.assert_not_called()

    def test_summary_requires_review(self):
        transport = Mock(
            return_value=response({"summary": "Example"})
        )
        result = summarize_meeting(
            TRANSCRIPT, transport
        )
        self.assertTrue(result["human_review_required"])
        self.assertFalse(
            result["factual_accuracy_verified"]
        )
        self.assertEqual(
            result["approval_status"], "pending_review"
        )
        transport.assert_called_once()

    def test_transport_failure_propagates(self):
        transport = Mock(side_effect=TimeoutError)
        with self.assertRaises(TimeoutError):
            summarize_meeting(TRANSCRIPT, transport)


class TestExtractIntegration(unittest.TestCase):

    def test_extract_request_schema(self):
        payload = build_extract_request(TRANSCRIPT)
        properties = payload["response_format"][
            "json_schema"
        ]["schema"]["properties"]

        self.assertEqual(payload["model"], "extract")
        self.assertEqual(
            set(properties),
            {"action", "owner", "due_date"},
        )

    def test_multiple_entities_preserved(self):
        entities = fixture_entities()
        result = validate_extract_response(
            response({"entities": entities})
        )
        self.assertEqual(result["entities"], entities)
        self.assertEqual(
            result["entity_counts"],
            {"action": 3, "owner": 3, "due_date": 3},
        )

    def test_repeated_entities_preserved(self):
        owner = entity("owner", "Ava")
        result = validate_extract_response(
            response({"entities": [owner, owner]})
        )
        self.assertEqual(
            result["entity_counts"]["owner"], 2
        )

    def test_missing_fields_not_invented(self):
        result = validate_extract_response(
            response({
                "entities": [
                    entity("action", "Submit report")
                ]
            })
        )
        self.assertEqual(
            set(result["missing_entity_types"]),
            {"owner", "due_date"},
        )

    def test_invalid_entities_rejected(self):
        for invalid in (
            None,
            {},
            [None],
            [{"type": "unknown", "text": "Example"}],
            [{"type": "owner", "text": ""}],
            [{"type": "owner", "text": 123}],
        ):
            with self.subTest(invalid=invalid):
                with self.assertRaises(
                    ResponseValidationError
                ):
                    validate_extract_response(
                        response({"entities": invalid})
                    )

    def test_empty_extraction_requires_review(self):
        result = validate_extract_response(
            response({"entities": []})
        )
        self.assertTrue(result["human_review_required"])
        self.assertEqual(len(result["entities"]), 0)


class TestSourceEvidence(unittest.TestCase):

    def test_exact_offsets(self):
        matches = find_source_matches(
            TRANSCRIPT, "Friday"
        )
        self.assertEqual(len(matches), 1)
        match = matches[0]
        self.assertEqual(
            TRANSCRIPT[match["start"]:match["end"]],
            "Friday",
        )

    def test_repeated_occurrences(self):
        self.assertEqual(
            len(find_source_matches("Ava met Ava", "Ava")),
            2,
        )

    def test_case_sensitive_matching(self):
        self.assertEqual(
            find_source_matches(TRANSCRIPT, "ava"), []
        )

    def test_unsupported_high_confidence(self):
        result = validate_entity_evidence(
            TRANSCRIPT,
            entity("owner", "David", "0.99"),
        )
        self.assertEqual(
            result["evidence_status"], "unsupported"
        )
        self.assertTrue(result["human_review_required"])

    def test_confidence_threshold(self):
        cases = [
            ("0.79", "low"),
            ("0.80", "meets_threshold"),
            ("1.00", "meets_threshold"),
            (None, "missing"),
        ]

        for value, expected in cases:
            with self.subTest(value=value):
                self.assertEqual(
                    evaluate_confidence(value), expected
                )

    def test_invalid_confidence(self):
        for value in (
            True, "NaN", "Infinity", "-1", "1.01", "abc"
        ):
            with self.subTest(value=value):
                self.assertEqual(
                    evaluate_confidence(value), "invalid"
                )

    def test_source_fingerprint_mismatch(self):
        with self.assertRaises(ValueError):
            validate_extraction_evidence(
                TRANSCRIPT + " Changed.",
                extraction(
                    TRANSCRIPT, fixture_entities()
                ),
            )


class TestAssociationValidation(unittest.TestCase):

    def test_shuffled_entity_associations(self):
        report = associations(
            TRANSCRIPT, fixture_entities()
        )
        actual = {
            (
                row["action"],
                row["owner"],
                row["due_date"],
            )
            for row in report["candidates"]
        }
        expected = {
            ("submit the test plan", "Ava", "Friday"),
            ("review the checklist", "Ben", "Monday"),
            ("update the risk register", "Maya", "Tuesday"),
        }
        self.assertEqual(actual, expected)

    def test_missing_owner_and_deadline(self):
        row = associations(
            "Submit report.",
            [entity("action", "Submit report")],
        )["candidates"][0]

        self.assertIsNone(row["owner"])
        self.assertIsNone(row["due_date"])

    def test_ambiguous_owners(self):
        row = associations(
            "Ava and Ben: Submit report by Friday.",
            [
                entity("action", "Submit report"),
                entity("owner", "Ava"),
                entity("owner", "Ben"),
                entity("due_date", "Friday"),
            ],
        )["candidates"][0]

        self.assertIsNone(row["owner"])
        self.assertIn(
            "owner_ambiguous", row["review_reasons"]
        )

    def test_ambiguous_deadlines(self):
        row = associations(
            "Ava: Submit report Friday or Monday.",
            [
                entity("action", "Submit report"),
                entity("owner", "Ava"),
                entity("due_date", "Friday"),
                entity("due_date", "Monday"),
            ],
        )["candidates"][0]

        self.assertIsNone(row["due_date"])

    def test_repeated_action_location(self):
        row = associations(
            "Ava: Submit report.\nBen: Submit report.",
            [
                entity("action", "Submit report"),
                entity("owner", "Ava"),
                entity("owner", "Ben"),
            ],
        )["candidates"][0]

        self.assertIn(
            "ambiguous_action_location",
            row["review_reasons"],
        )

    def test_cross_line_owner_not_assigned(self):
        row = associations(
            "Ava: Pilot approved.\nSubmit report.",
            [
                entity("action", "Submit report"),
                entity("owner", "Ava"),
            ],
        )["candidates"][0]

        self.assertIsNone(row["owner"])

    def test_negation_not_verified(self):
        row = associations(
            "Ava will not submit report by Friday.",
            [
                entity("action", "submit report"),
                entity("owner", "Ava"),
                entity("due_date", "Friday"),
            ],
        )["candidates"][0]

        self.assertFalse(row["association_verified"])
        self.assertTrue(row["human_review_required"])

    def test_no_automatic_approval(self):
        report = associations(
            TRANSCRIPT, fixture_entities()
        )
        self.assertEqual(
            report["automatic_approvals"], 0
        )
        self.assertTrue(
            all(
                row["approval_status"] == "pending_review"
                for row in report["candidates"]
            )
        )


class TestEndToEndIntegration(unittest.TestCase):

    def test_same_original_transcript_for_both_models(self):
        summary_transport = Mock(
            return_value=response({"summary": "Example"})
        )
        extract_transport = Mock(
            return_value=response({
                "entities": fixture_entities()
            })
        )

        summary = summarize_meeting(
            TRANSCRIPT, summary_transport
        )
        extracted = extract_meeting(
            TRANSCRIPT, extract_transport
        )

        self.assertEqual(
            summary["source_sha256"],
            extracted["source_sha256"],
        )

        for transport in (
            summary_transport, extract_transport
        ):
            payload = transport.call_args.args[1]
            self.assertEqual(
                payload["messages"][-1]["content"],
                TRANSCRIPT,
            )

    def test_extraction_to_association_pipeline(self):
        extracted = extract_meeting(
            TRANSCRIPT,
            Mock(return_value=response({
                "entities": fixture_entities()
            })),
        )

        report = build_association_candidates(
            TRANSCRIPT, extracted
        )

        self.assertEqual(report["candidate_count"], 3)
        self.assertEqual(
            report["same_line_candidate_count"], 3
        )
        self.assertFalse(report["associations_verified"])

    def test_json_serializable_pipeline_output(self):
        report = associations(
            TRANSCRIPT, fixture_entities()
        )

        serialized = json.dumps(
            report, allow_nan=False
        )

        self.assertEqual(
            json.loads(serialized), report
        )

    def test_project_dataset_request_integrity(self):
        transcript = (
            PROJECT / "data" / "03_meeting.txt"
        ).read_text(encoding="utf-8-sig")

        self.assertTrue(transcript.strip())

        summary_payload = build_summary_request(
            transcript
        )
        extract_payload = build_extract_request(
            transcript
        )

        self.assertEqual(
            summary_payload["messages"][-1]["content"],
            transcript,
        )
        self.assertEqual(
            extract_payload["messages"][-1]["content"],
            transcript,
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
