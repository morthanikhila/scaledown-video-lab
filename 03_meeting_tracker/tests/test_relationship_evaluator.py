"""Persistent offline tests for meeting relationship evaluation."""

import copy
import json
import sys
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))


from ground_truth_validator import load_and_validate

from entity_evaluator import (
    build_expected_entities,
    evaluate_entities,
)

from relationship_evaluator import (
    RelationshipEvaluationError,
    build_expected_relationships,
    evaluate_relationships,
    flatten_relationship_entities,
)


def relationship(action, owner, due_date):
    """Create a controlled synthetic relationship fixture."""

    return {
        "action": action,
        "owner": owner,
        "due_date": due_date,
    }


class TestRelationshipEvaluator(unittest.TestCase):
    """Verify relationship matching and assignment diagnostics."""

    @classmethod
    def setUpClass(cls):

        cls.ground_truth, cls.validation = (
            load_and_validate()
        )

        cls.original = build_expected_relationships(
            cls.ground_truth
        )

    def setUp(self):

        self.expected = copy.deepcopy(
            self.original
        )

        self.predicted = copy.deepcopy(
            self.original
        )

    def evaluate(self):

        return evaluate_relationships(
            self.expected,
            self.predicted,
        )

    def assert_complete(
        self,
        report,
        tp,
        fp,
        fn,
        f1,
    ):

        metrics = report["complete_relationships"]

        self.assertEqual(
            metrics["true_positives"], tp
        )

        self.assertEqual(
            metrics["false_positives"], fp
        )

        self.assertEqual(
            metrics["false_negatives"], fn
        )

        self.assertEqual(
            metrics["expected_count"], tp + fn
        )

        self.assertEqual(
            metrics["predicted_count"], tp + fp
        )

        self.assertEqual(
            metrics["f1"], f1
        )

    # ------------------------------------------
    # Complete relationship matching: 8 tests
    # ------------------------------------------

    def test_01_perfect_relationships(self):

        report = self.evaluate()

        self.assert_complete(
            report, 3, 0, 0, "1.0000"
        )

        self.assertEqual(
            report["complete_relationships"]["precision"],
            "1.0000",
        )

        self.assertEqual(
            report["complete_relationships"]["recall"],
            "1.0000",
        )

    def test_02_missing_relationship(self):

        self.predicted.pop()

        report = self.evaluate()

        self.assert_complete(
            report, 2, 0, 1, "0.8000"
        )

        missing = report[
            "complete_relationships"
        ]["missing_relationships"]

        self.assertEqual(len(missing), 1)

        self.assertEqual(
            missing[0]["owner"],
            "maya",
        )

    def test_03_unexpected_relationship(self):

        self.predicted.append(
            relationship(
                "Publish fictional production report",
                "Daniel",
                "2027-01-07",
            )
        )

        report = self.evaluate()

        self.assert_complete(
            report, 3, 1, 0, "0.8571"
        )

    def test_04_excess_duplicate_relationship(self):

        self.predicted.append(
            copy.deepcopy(self.predicted[0])
        )

        report = self.evaluate()

        self.assert_complete(
            report, 3, 1, 0, "0.8571"
        )

        unexpected = report[
            "complete_relationships"
        ]["unexpected_relationships"]

        self.assertEqual(
            unexpected[0]["count"], 1
        )

    def test_05_empty_predictions(self):

        self.predicted = []

        report = self.evaluate()

        self.assert_complete(
            report, 0, 0, 3, "0.0000"
        )

        self.assertIsNone(
            report["complete_relationships"]["precision"]
        )

    def test_06_empty_reference(self):

        self.expected = []

        report = self.evaluate()

        self.assert_complete(
            report, 0, 3, 0, "0.0000"
        )

        self.assertIsNone(
            report["complete_relationships"]["recall"]
        )

    def test_07_both_empty(self):

        self.expected = []
        self.predicted = []

        report = self.evaluate()

        self.assert_complete(
            report, 0, 0, 0, None
        )

        self.assertIsNone(
            report["complete_relationships"]["precision"]
        )

        self.assertIsNone(
            report["complete_relationships"]["recall"]
        )

    def test_08_order_independent_matching(self):

        self.predicted.reverse()

        report = self.evaluate()

        self.assert_complete(
            report, 3, 0, 0, "1.0000"
        )

    # ------------------------------------------
    # Assignment diagnostics: 7 tests
    # ------------------------------------------

    def test_09_swapped_owners(self):

        self.predicted[0]["owner"] = "Ben"
        self.predicted[1]["owner"] = "Ava"

        report = self.evaluate()

        self.assert_complete(
            report, 1, 2, 2, "0.3333"
        )

        self.assertEqual(
            report["action_owner_relationships"]["f1"],
            "0.3333",
        )

        self.assertEqual(
            report["action_deadline_relationships"]["f1"],
            "1.0000",
        )

        self.assertEqual(
            report["assignment_diagnostics"][
                "incorrect_owner_assignment_count"
            ],
            2,
        )

    def test_10_swapped_deadlines(self):

        self.predicted[0]["due_date"] = "2027-01-05"
        self.predicted[1]["due_date"] = "2027-01-04"

        report = self.evaluate()

        self.assert_complete(
            report, 1, 2, 2, "0.3333"
        )

        self.assertEqual(
            report["action_owner_relationships"]["f1"],
            "1.0000",
        )

        self.assertEqual(
            report["action_deadline_relationships"]["f1"],
            "0.3333",
        )

        self.assertEqual(
            report["assignment_diagnostics"][
                "incorrect_deadline_assignment_count"
            ],
            2,
        )

    def test_11_all_owners_rotated(self):

        for record, owner in zip(
            self.predicted,
            ("Ben", "Maya", "Ava"),
        ):
            record["owner"] = owner

        report = self.evaluate()

        self.assert_complete(
            report, 0, 3, 3, "0.0000"
        )

        self.assertEqual(
            report["assignment_diagnostics"][
                "incorrect_owner_assignment_count"
            ],
            3,
        )

    def test_12_owner_and_deadline_both_wrong(self):

        self.predicted[0]["owner"] = "Daniel"

        self.predicted[0]["due_date"] = (
            "2027-01-09"
        )

        report = self.evaluate()

        self.assert_complete(
            report, 2, 1, 1, "0.6667"
        )

        diagnostics = report["assignment_diagnostics"]

        self.assertEqual(
            diagnostics["incorrect_owner_assignment_count"],
            1,
        )

        self.assertEqual(
            diagnostics["incorrect_deadline_assignment_count"],
            1,
        )

    def test_13_unknown_action(self):

        self.predicted[0]["action"] = (
            "Launch fictional production service"
        )

        report = self.evaluate()

        self.assert_complete(
            report, 2, 1, 1, "0.6667"
        )

        diagnostics = report["assignment_diagnostics"]

        self.assertEqual(
            diagnostics["unknown_action_count"], 1
        )

        self.assertEqual(
            diagnostics["incorrect_owner_assignment_count"],
            0,
        )

        self.assertEqual(
            diagnostics["incorrect_deadline_assignment_count"],
            0,
        )

    def test_14_incorrect_owner_diagnostic_details(self):

        self.predicted[0]["owner"] = "Daniel"

        report = self.evaluate()

        details = report["assignment_diagnostics"][
            "incorrect_owner_assignments"
        ]

        self.assertEqual(len(details), 1)

        self.assertEqual(
            details[0]["owner"], "daniel"
        )

        self.assertEqual(
            details[0]["expected_owners"],
            ["ava"],
        )

    def test_15_incorrect_deadline_diagnostic_details(self):

        self.predicted[0]["due_date"] = (
            "2027-01-09"
        )

        report = self.evaluate()

        details = report["assignment_diagnostics"][
            "incorrect_deadline_assignments"
        ]

        self.assertEqual(len(details), 1)

        self.assertEqual(
            details[0]["expected_deadlines"],
            ["2027-01-04"],
        )

    # ------------------------------------------
    # Ambiguity and repeated actions: 5 tests
    # ------------------------------------------

    def test_16_repeated_action_valid_assignments(self):

        self.expected = [
            relationship(
                "Review test results",
                "Ava",
                "2027-01-04",
            ),
            relationship(
                "Review test results",
                "Ben",
                "2027-01-05",
            ),
        ]

        self.predicted = copy.deepcopy(
            self.expected
        )

        report = self.evaluate()

        self.assert_complete(
            report, 2, 0, 0, "1.0000"
        )

        self.assertEqual(
            report["assignment_diagnostics"][
                "ambiguous_action_count"
            ],
            0,
        )

    def test_17_inconsistent_valid_components(self):

        self.expected = [
            relationship(
                "Review test results",
                "Ava",
                "2027-01-04",
            ),
            relationship(
                "Review test results",
                "Ben",
                "2027-01-05",
            ),
        ]

        self.predicted = [
            relationship(
                "Review test results",
                "Ava",
                "2027-01-05",
            )
        ]

        report = self.evaluate()

        self.assert_complete(
            report, 0, 1, 2, "0.0000"
        )

        diagnostics = report["assignment_diagnostics"]

        self.assertEqual(
            diagnostics["inconsistent_combination_count"],
            1,
        )

        self.assertEqual(
            diagnostics["ambiguous_action_count"],
            1,
        )

        self.assertEqual(
            diagnostics["incorrect_owner_assignment_count"],
            0,
        )

        self.assertEqual(
            diagnostics["incorrect_deadline_assignment_count"],
            0,
        )

    def test_18_ambiguous_action_wrong_owner(self):

        self.expected = [
            relationship(
                "Review test results",
                "Ava",
                "2027-01-04",
            ),
            relationship(
                "Review test results",
                "Ben",
                "2027-01-05",
            ),
        ]

        self.predicted = [
            relationship(
                "Review test results",
                "Daniel",
                "2027-01-04",
            )
        ]

        report = self.evaluate()

        diagnostics = report["assignment_diagnostics"]

        self.assertEqual(
            diagnostics["ambiguous_action_count"],
            1,
        )

        self.assertEqual(
            diagnostics["incorrect_owner_assignment_count"],
            1,
        )

        self.assertEqual(
            diagnostics["incorrect_owner_assignments"][0][
                "expected_owners"
            ],
            ["ava", "ben"],
        )

    def test_19_repeated_reference_occurrence(self):

        record = relationship(
            "Review test results",
            "Ava",
            "2027-01-04",
        )

        self.expected = [
            copy.deepcopy(record),
            copy.deepcopy(record),
        ]

        self.predicted = [
            copy.deepcopy(record)
        ]

        report = self.evaluate()

        self.assert_complete(
            report, 1, 0, 1, "0.6667"
        )

    def test_20_duplicate_valid_assignment_diagnostics(self):

        self.predicted.append(
            copy.deepcopy(self.predicted[0])
        )

        report = self.evaluate()

        self.assert_complete(
            report, 3, 1, 0, "0.8571"
        )

        diagnostics = report["assignment_diagnostics"]

        self.assertEqual(
            diagnostics["incorrect_owner_assignment_count"],
            0,
        )

        self.assertEqual(
            diagnostics["incorrect_deadline_assignment_count"],
            0,
        )

    # ------------------------------------------
    # Normalization and invalid inputs: 6 tests
    # ------------------------------------------

    def test_21_case_and_whitespace_normalization(self):

        self.predicted[0]["action"] = (
            "  PREPARE   THE PILOT TEST PLAN  "
        )

        self.predicted[0]["owner"] = " AVA "

        self.predicted[0]["due_date"] = (
            " 2027-01-04 "
        )

        report = self.evaluate()

        self.assert_complete(
            report, 3, 0, 0, "1.0000"
        )

    def test_22_invalid_calendar_date_unmatched(self):

        self.predicted[0]["due_date"] = (
            "2027-02-30"
        )

        report = self.evaluate()

        self.assert_complete(
            report, 2, 1, 1, "0.6667"
        )

        self.assertEqual(
            report["assignment_diagnostics"][
                "incorrect_deadline_assignment_count"
            ],
            1,
        )

    def test_23_non_list_input_rejected(self):

        with self.assertRaisesRegex(
            RelationshipEvaluationError,
            "Relationships must be supplied as a list",
        ):
            evaluate_relationships(
                self.expected,
                {},
            )

    def test_24_non_object_record_rejected(self):

        with self.assertRaisesRegex(
            RelationshipEvaluationError,
            "expected an object",
        ):
            evaluate_relationships(
                self.expected,
                ["invalid record"],
            )

    def test_25_missing_relationship_fields_rejected(self):

        for field in (
            "action",
            "owner",
            "due_date",
        ):

            with self.subTest(field=field):

                invalid = copy.deepcopy(
                    self.predicted
                )

                del invalid[0][field]

                with self.assertRaisesRegex(
                    RelationshipEvaluationError,
                    "Entity text must be a non-empty string",
                ):
                    evaluate_relationships(
                        self.expected,
                        invalid,
                    )

    def test_26_invalid_field_values_rejected(self):

        for value in (None, "", " ", 123, True):

            with self.subTest(value=value):

                invalid = copy.deepcopy(
                    self.predicted
                )

                invalid[0]["owner"] = value

                with self.assertRaisesRegex(
                    RelationshipEvaluationError,
                    "Entity text must be a non-empty string",
                ):
                    evaluate_relationships(
                        self.expected,
                        invalid,
                    )

    # ------------------------------------------
    # Integration and safety: 4 tests
    # ------------------------------------------

    def test_27_expected_relationship_reference(self):

        self.assertEqual(
            len(self.expected), 3
        )

        self.assertEqual(
            self.expected[0],
            relationship(
                "Prepare the pilot test plan",
                "Ava",
                "2027-01-04",
            ),
        )

        self.assertEqual(
            len(
                flatten_relationship_entities(
                    self.expected
                )
            ),
            9,
        )

    def test_28_perfect_entities_wrong_relationships(self):

        self.predicted[0]["owner"] = "Ben"
        self.predicted[1]["owner"] = "Ava"

        entity_report = evaluate_entities(
            build_expected_entities(
                self.ground_truth
            ),
            flatten_relationship_entities(
                self.predicted
            ),
        )

        relationship_report = self.evaluate()

        self.assertEqual(
            entity_report["overall"]["f1"],
            "1.0000",
        )

        self.assert_complete(
            relationship_report,
            1, 2, 2, "0.3333",
        )

    def test_29_input_immutability(self):

        expected_before = copy.deepcopy(
            self.expected
        )

        predicted_before = copy.deepcopy(
            self.predicted
        )

        self.evaluate()

        self.assertEqual(
            self.expected,
            expected_before,
        )

        self.assertEqual(
            self.predicted,
            predicted_before,
        )

    def test_30_json_and_mandatory_review(self):

        report = self.evaluate()

        serialized = json.dumps(
            report,
            allow_nan=False,
        )

        parsed = json.loads(serialized)

        self.assertEqual(parsed, report)

        self.assertIs(
            parsed["human_review_required"],
            True,
        )

        self.assertIs(
            parsed["automatic_approval"],
            False,
        )

        self.assertEqual(
            parsed["complete_relationships"]["f1"],
            "1.0000",
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)
