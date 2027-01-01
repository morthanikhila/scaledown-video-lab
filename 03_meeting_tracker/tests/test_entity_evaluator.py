"""Persistent offline regression tests for entity evaluation."""

import copy
import json
import sys
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))


from entity_evaluator import (
    EntityEvaluationError,
    build_expected_entities,
    calculate_metrics,
    evaluate_entities,
    normalize_entity,
    safe_ratio,
)

from ground_truth_validator import load_and_validate


def entity(entity_type, text):
    """Create a controlled typed entity fixture."""
    return {
        "type": entity_type,
        "text": text,
    }


class TestEntityEvaluator(unittest.TestCase):
    """Verify deterministic metrics and extraction matching."""

    @classmethod
    def setUpClass(cls):
        cls.ground_truth, cls.validation = (
            load_and_validate()
        )

        cls.expected = build_expected_entities(
            cls.ground_truth
        )

    def setUp(self):
        self.owners = [
            entity("owner", "Ava"),
            entity("owner", "Ben"),
            entity("owner", "Maya"),
        ]

    def assert_metrics(
        self,
        result,
        tp,
        fp,
        fn,
        precision,
        recall,
        f1,
    ):
        """Verify exact counts and serialized Decimal metrics."""

        expected = {
            "true_positives": tp,
            "false_positives": fp,
            "false_negatives": fn,
            "expected_count": tp + fn,
            "predicted_count": tp + fp,
            "precision": precision,
            "recall": recall,
            "f1": f1,
        }

        for key, value in expected.items():
            with self.subTest(metric=key):
                self.assertEqual(
                    result[key],
                    value,
                )

    # ------------------------------------------
    # Metric calculations: 8 tests
    # ------------------------------------------

    def test_01_perfect_metrics(self):
        result = calculate_metrics(3, 0, 0)

        self.assert_metrics(
            result, 3, 0, 0,
            "1.0000", "1.0000", "1.0000",
        )

    def test_02_missing_entity_metrics(self):
        result = calculate_metrics(2, 0, 1)

        self.assert_metrics(
            result, 2, 0, 1,
            "1.0000", "0.6667", "0.8000",
        )

    def test_03_unexpected_entity_metrics(self):
        result = calculate_metrics(3, 1, 0)

        self.assert_metrics(
            result, 3, 1, 0,
            "0.7500", "1.0000", "0.8571",
        )

    def test_04_incorrect_substitution_metrics(self):
        result = calculate_metrics(2, 1, 1)

        self.assert_metrics(
            result, 2, 1, 1,
            "0.6667", "0.6667", "0.6667",
        )

    def test_05_empty_prediction_metrics(self):
        result = calculate_metrics(0, 0, 3)

        self.assert_metrics(
            result, 0, 0, 3,
            None, "0.0000", "0.0000",
        )

    def test_06_empty_reference_metrics(self):
        result = calculate_metrics(0, 3, 0)

        self.assert_metrics(
            result, 0, 3, 0,
            "0.0000", None, "0.0000",
        )

    def test_07_both_empty_metrics(self):
        result = calculate_metrics(0, 0, 0)

        self.assert_metrics(
            result, 0, 0, 0,
            None, None, None,
        )

    def test_08_decimal_rounding_policy(self):
        self.assertEqual(
            safe_ratio(2, 3),
            "0.6667",
        )

        self.assertEqual(
            safe_ratio(1, 3),
            "0.3333",
        )

        self.assertEqual(
            safe_ratio(1, 32),
            "0.0313",
        )

        self.assertIsNone(
            safe_ratio(0, 0)
        )

    # ------------------------------------------
    # Entity matching and duplicates: 8 tests
    # ------------------------------------------

    def test_09_perfect_atlas_predictions(self):
        result = evaluate_entities(
            self.expected,
            copy.deepcopy(self.expected),
        )

        self.assert_metrics(
            result["overall"], 9, 0, 0,
            "1.0000", "1.0000", "1.0000",
        )

    def test_10_missing_owner(self):
        result = evaluate_entities(
            self.owners,
            self.owners[:2],
        )

        self.assert_metrics(
            result["overall"], 2, 0, 1,
            "1.0000", "0.6667", "0.8000",
        )

        self.assertEqual(
            result["overall"]["missing_entities"],
            [{
                "type": "owner",
                "normalized_text": "maya",
                "count": 1,
            }],
        )

    def test_11_unexpected_owner(self):
        predicted = self.owners + [
            entity("owner", "Daniel")
        ]

        result = evaluate_entities(
            self.owners,
            predicted,
        )

        self.assert_metrics(
            result["overall"], 3, 1, 0,
            "0.7500", "1.0000", "0.8571",
        )

    def test_12_wrong_owner_substitution(self):
        predicted = self.owners[:2] + [
            entity("owner", "Daniel")
        ]

        result = evaluate_entities(
            self.owners,
            predicted,
        )

        self.assert_metrics(
            result["overall"], 2, 1, 1,
            "0.6667", "0.6667", "0.6667",
        )

    def test_13_excess_duplicate_predictions(self):
        expected = [
            entity("owner", "Ava")
        ]

        predicted = expected * 3

        result = evaluate_entities(
            expected,
            predicted,
        )

        self.assert_metrics(
            result["overall"], 1, 2, 0,
            "0.3333", "1.0000", "0.5000",
        )

        self.assertEqual(
            result["overall"]["unexpected_entities"][0][
                "count"
            ],
            2,
        )

    def test_14_legitimate_repeated_reference(self):
        expected = [
            entity("owner", "Ava"),
            entity("owner", "Ava"),
        ]

        predicted = [
            entity("owner", "Ava")
        ]

        result = evaluate_entities(
            expected,
            predicted,
        )

        self.assert_metrics(
            result["overall"], 1, 0, 1,
            "1.0000", "0.5000", "0.6667",
        )

    def test_15_wrong_entity_category(self):
        expected = [
            entity("owner", "Ava")
        ]

        predicted = [
            entity("action", "Ava")
        ]

        result = evaluate_entities(
            expected,
            predicted,
        )

        self.assert_metrics(
            result["overall"], 0, 1, 1,
            "0.0000", "0.0000", "0.0000",
        )

    def test_16_unknown_predicted_entity_type(self):
        predicted = self.owners + [
            entity("location", "Fictional Office")
        ]

        result = evaluate_entities(
            self.owners,
            predicted,
        )

        self.assertEqual(
            result["unknown_predicted_types"],
            ["location"],
        )

        self.assertEqual(
            result["per_type"]["location"][
                "false_positives"
            ],
            1,
        )

        self.assertEqual(
            result["overall"]["false_positives"],
            1,
        )

    # ------------------------------------------
    # Normalization and dates: 5 tests
    # ------------------------------------------

    def test_17_case_normalization(self):
        result = evaluate_entities(
            [entity("owner", "Ava")],
            [entity("OWNER", "AVA")],
        )

        self.assertEqual(
            result["overall"]["f1"],
            "1.0000",
        )

    def test_18_whitespace_normalization(self):
        result = evaluate_entities(
            [
                entity(
                    "action",
                    "Prepare the pilot test plan",
                )
            ],
            [
                entity(
                    " action ",
                    "  Prepare   the pilot test plan  ",
                )
            ],
        )

        self.assertEqual(
            result["overall"]["f1"],
            "1.0000",
        )

    def test_19_valid_iso_date(self):
        self.assertEqual(
            normalize_entity(
                "due_date",
                " 2027-01-04 ",
            ),
            "2027-01-04",
        )

    def test_20_invalid_date_is_unmatched(self):
        result = evaluate_entities(
            [entity("due_date", "2027-01-04")],
            [entity("due_date", "2027-02-30")],
        )

        self.assert_metrics(
            result["overall"], 0, 1, 1,
            "0.0000", "0.0000", "0.0000",
        )

    def test_21_paraphrase_not_auto_matched(self):
        result = evaluate_entities(
            [
                entity(
                    "action",
                    "Prepare the pilot test plan",
                )
            ],
            [
                entity(
                    "action",
                    "Create the pilot testing plan",
                )
            ],
        )

        self.assertEqual(
            result["overall"]["true_positives"],
            0,
        )

        self.assertTrue(
            result["human_review_required"]
        )

    # ------------------------------------------
    # Invalid input rejection: 5 tests
    # ------------------------------------------

    def test_22_non_list_entities_rejected(self):
        with self.assertRaisesRegex(
            EntityEvaluationError,
            "Entities must be supplied as a list",
        ):
            evaluate_entities(
                self.owners,
                {},
            )

    def test_23_non_object_entity_rejected(self):
        with self.assertRaisesRegex(
            EntityEvaluationError,
            "Each entity must be an object",
        ):
            evaluate_entities(
                self.owners,
                ["Ava"],
            )

    def test_24_invalid_entity_type_rejected(self):
        for invalid_type in (None, "", " ", 123):
            with self.subTest(value=invalid_type):

                with self.assertRaisesRegex(
                    EntityEvaluationError,
                    "Entity type must be a non-empty string",
                ):
                    evaluate_entities(
                        self.owners,
                        [entity(invalid_type, "Ava")],
                    )

    def test_25_invalid_entity_text_rejected(self):
        for invalid_text in (None, "", " ", 123):
            with self.subTest(value=invalid_text):

                with self.assertRaisesRegex(
                    EntityEvaluationError,
                    "Entity text must be a non-empty string",
                ):
                    evaluate_entities(
                        self.owners,
                        [entity("owner", invalid_text)],
                    )

    def test_26_invalid_metric_counts_rejected(self):
        for invalid_count in (-1, True, "1", None):
            with self.subTest(value=invalid_count):

                with self.assertRaisesRegex(
                    EntityEvaluationError,
                    "Metric counts must be non-negative integers",
                ):
                    calculate_metrics(
                        invalid_count,
                        0,
                        0,
                    )

    # ------------------------------------------
    # Integration and safety controls: 4 tests
    # ------------------------------------------

    def test_27_expected_entity_reference_counts(self):
        self.assertEqual(
            len(self.expected),
            9,
        )

        for entity_type in (
            "action",
            "owner",
            "due_date",
        ):
            with self.subTest(
                entity_type=entity_type
            ):
                self.assertEqual(
                    sum(
                        item["type"] == entity_type
                        for item in self.expected
                    ),
                    3,
                )

    def test_28_controlled_atlas_fixture(self):
        predicted = [
            dict(item)
            for item in self.expected
            if not (
                item["type"] == "owner"
                and item["text"] == "Maya"
            )
        ]

        predicted.append(
            entity("owner", "Daniel")
        )

        result = evaluate_entities(
            self.expected,
            predicted,
        )

        self.assert_metrics(
            result["overall"], 8, 1, 1,
            "0.8889", "0.8889", "0.8889",
        )

        self.assertEqual(
            result["per_type"]["owner"]["f1"],
            "0.6667",
        )

        self.assertEqual(
            result["per_type"]["action"]["f1"],
            "1.0000",
        )

        self.assertEqual(
            result["per_type"]["due_date"]["f1"],
            "1.0000",
        )

    def test_29_input_immutability(self):
        expected = copy.deepcopy(self.expected)

        predicted = copy.deepcopy(self.expected)

        expected_before = copy.deepcopy(expected)

        predicted_before = copy.deepcopy(predicted)

        evaluate_entities(
            expected,
            predicted,
        )

        self.assertEqual(
            expected,
            expected_before,
        )

        self.assertEqual(
            predicted,
            predicted_before,
        )

    def test_30_json_and_mandatory_review(self):
        result = evaluate_entities(
            self.expected,
            copy.deepcopy(self.expected),
        )

        serialized = json.dumps(
            result,
            allow_nan=False,
        )

        parsed = json.loads(serialized)

        self.assertEqual(parsed, result)

        self.assertIs(
            parsed["human_review_required"],
            True,
        )

        self.assertIs(
            parsed["automatic_approval"],
            False,
        )

        self.assertIsInstance(
            parsed["overall"]["f1"],
            str,
        )

        with self.assertRaisesRegex(
            EntityEvaluationError,
            "Ground truth contains unsupported entity types",
        ):
            evaluate_entities(
                [entity("location", "Fictional Office")],
                [],
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
