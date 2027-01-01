"""Persistent offline tests for meeting ground-truth validation."""

import copy
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))


from ground_truth_validator import (
    GROUND_TRUTH_PATH,
    TRANSCRIPT_PATH,
    GroundTruthValidationError,
    load_and_validate,
    reject_duplicate_keys,
    validate_ground_truth,
)


class TestGroundTruthValidator(unittest.TestCase):
    """Validate reference data without modifying original evidence."""

    @classmethod
    def setUpClass(cls):
        cls.original, cls.report = load_and_validate()

        cls.transcript = TRANSCRIPT_PATH.read_text(
            encoding="utf-8-sig"
        )

    def setUp(self):
        self.gold = copy.deepcopy(self.original)

    def assert_invalid(self, message, transcript=None):
        """Require rejection for the expected validation reason."""
        if transcript is None:
            transcript = self.transcript

        with self.assertRaisesRegex(
            GroundTruthValidationError,
            message,
        ):
            validate_ground_truth(
                self.gold,
                transcript,
            )

    # ------------------------------------------
    # Valid reference and integrity: 5 tests
    # ------------------------------------------

    def test_01_valid_ground_truth(self):
        result = validate_ground_truth(
            self.gold,
            self.transcript,
        )

        self.assertEqual(
            result["validation_status"], "PASS"
        )

    def test_02_expected_category_counts(self):
        self.assertEqual(
            self.report["category_counts"],
            {
                "decisions": 3,
                "actions": 3,
                "risks": 2,
                "open_questions": 2,
            },
        )

    def test_03_expected_evidence_counts(self):
        self.assertEqual(
            self.report["total_reference_records"], 10
        )

        self.assertEqual(
            self.report[
                "source_evidence_records_verified"
            ],
            10,
        )

        self.assertEqual(
            self.report["speaker_turns"], 10
        )

    def test_04_expected_relationship_counts(self):
        self.assertEqual(
            self.report[
                "action_relationships_verified"
            ],
            3,
        )

        self.assertEqual(
            self.report["unique_action_owners"], 3
        )

        self.assertEqual(
            self.report["unique_action_deadlines"], 3
        )

    def test_05_original_file_fingerprints(self):
        self.assertEqual(
            self.report["transcript_sha256"],
            hashlib.sha256(
                TRANSCRIPT_PATH.read_bytes()
            ).hexdigest(),
        )

        self.assertEqual(
            self.report["ground_truth_sha256"],
            hashlib.sha256(
                GROUND_TRUTH_PATH.read_bytes()
            ).hexdigest(),
        )

    # ------------------------------------------
    # Metadata and safety controls: 5 tests
    # ------------------------------------------

    def test_06_unsupported_schema_version(self):
        self.gold["schema_version"] = "9.9"

        self.assert_invalid(
            "Unsupported ground-truth schema version"
        )

    def test_07_non_synthetic_data_rejected(self):
        self.gold["synthetic"] = False

        self.assert_invalid(
            "Synthetic data declaration is mandatory"
        )

    def test_08_disabled_human_review_rejected(self):
        self.gold["human_review_required"] = False

        self.assert_invalid(
            "Mandatory human review"
        )

    def test_09_inconsistent_meeting_id(self):
        self.gold["meeting_id"] = "MTG-INVALID"

        self.assert_invalid(
            "Missing or inconsistent source header"
        )

    def test_10_invalid_meeting_date(self):
        self.gold["meeting_date"] = "2026-02-30"

        self.assert_invalid(
            "invalid calendar date"
        )

    # ------------------------------------------
    # Schema and identifier validation: 7 tests
    # ------------------------------------------

    def test_11_non_object_ground_truth(self):
        self.gold = []

        self.assert_invalid(
            "Ground truth must be a JSON object"
        )

    def test_12_missing_category(self):
        del self.gold["decisions"]

        self.assert_invalid(
            "decisions: expected a list"
        )

    def test_13_invalid_category_type(self):
        self.gold["actions"] = {}

        self.assert_invalid(
            "actions: expected a list"
        )

    def test_14_unexpected_category_count(self):
        self.gold["actions"].pop()

        self.assert_invalid(
            "actions: unexpected reference count"
        )

    def test_15_invalid_record_type(self):
        self.gold["risks"][0] = "invalid record"

        self.assert_invalid(
            "risks: record must be an object"
        )

    def test_16_invalid_identifier(self):
        self.gold["actions"][0]["action_id"] = "BAD-001"

        self.assert_invalid(
            "Invalid record identifier"
        )

    def test_17_duplicate_identifier(self):
        self.gold["actions"][1]["action_id"] = (
            self.gold["actions"][0]["action_id"]
        )

        self.assert_invalid(
            "Duplicate record identifier"
        )

    # ------------------------------------------
    # Source evidence validation: 5 tests
    # ------------------------------------------

    def test_18_missing_source_text(self):
        del self.gold["decisions"][0]["source_text"]

        self.assert_invalid(
            "invalid or missing source_text"
        )

    def test_19_invalid_timestamp_format(self):
        self.gold["decisions"][0][
            "source_timestamp"
        ] = "00:99"

        self.assert_invalid(
            "invalid timestamp"
        )

    def test_20_nonexistent_timestamp(self):
        self.gold["decisions"][0][
            "source_timestamp"
        ] = "00:07"

        self.assert_invalid(
            "timestamp not found in source"
        )

    def test_21_fabricated_source_evidence(self):
        self.gold["risks"][0]["source_text"] = (
            "A production outage was confirmed."
        )

        self.assert_invalid(
            "source evidence mismatch"
        )

    def test_22_duplicate_source_timestamp(self):
        modified_transcript = (
            self.transcript
            + "\n[00:24] Daniel: Duplicate source turn."
        )

        self.assert_invalid(
            "Duplicate source timestamp",
            transcript=modified_transcript,
        )

    # ------------------------------------------
    # Action relationship validation: 5 tests
    # ------------------------------------------

    def test_23_incorrect_action_owner(self):
        self.gold["actions"][0]["owner"] = "Ben"

        self.assert_invalid(
            "owner/source speaker mismatch"
        )

    def test_24_incorrect_action_deadline(self):
        self.gold["actions"][0]["due_date"] = (
            "2027-01-05"
        )

        self.assert_invalid(
            "action relationship mismatch"
        )

    def test_25_incorrect_action_phrase(self):
        self.gold["actions"][0]["action"] = (
            "Deploy directly to production"
        )

        self.assert_invalid(
            "action relationship mismatch"
        )

    def test_26_invalid_action_calendar_date(self):
        self.gold["actions"][0]["due_date"] = (
            "2027-02-30"
        )

        self.assert_invalid(
            "invalid calendar date"
        )

    def test_27_missing_action_owner(self):
        del self.gold["actions"][0]["owner"]

        self.assert_invalid(
            "invalid or missing owner"
        )

    # ------------------------------------------
    # JSON parser robustness: 3 tests
    # ------------------------------------------

    def test_28_duplicate_json_keys_rejected(self):
        invalid_json = (
            '{"owner":"Ava","owner":"Ben"}'
        )

        with self.assertRaisesRegex(
            GroundTruthValidationError,
            "Duplicate JSON key",
        ):
            json.loads(
                invalid_json,
                object_pairs_hook=reject_duplicate_keys,
            )

    def test_29_malformed_json_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "invalid.json"

            path.write_text(
                '{"actions": [}',
                encoding="utf-8",
            )

            with self.assertRaises(
                json.JSONDecodeError
            ):
                load_and_validate(
                    transcript_path=TRANSCRIPT_PATH,
                    ground_truth_path=path,
                )

    def test_30_valid_json_round_trip(self):
        serialized = json.dumps(
            self.gold,
            allow_nan=False,
        )

        parsed = json.loads(
            serialized,
            object_pairs_hook=reject_duplicate_keys,
        )

        self.assertEqual(parsed, self.gold)

        result = validate_ground_truth(
            parsed,
            self.transcript,
        )

        self.assertEqual(
            result["validation_status"], "PASS"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
