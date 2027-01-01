"""Persistent offline tests for synthetic meeting summary evaluation."""

import copy
import json
import sys
import unittest
from pathlib import Path


PROJECT_DIR = Path(__file__).resolve().parents[1]

if str(PROJECT_DIR) not in sys.path:
    sys.path.insert(0, str(PROJECT_DIR))


from ground_truth_validator import load_and_validate

from summary_evaluator import (
    CATEGORIES,
    SummaryEvaluationError,
    build_expected_summary,
    evaluate_summary,
)


class TestSummaryEvaluator(unittest.TestCase):
    """Verify deterministic summary coverage and review controls."""

    @classmethod
    def setUpClass(cls):

        cls.ground_truth, cls.validation = (
            load_and_validate()
        )

        cls.original = build_expected_summary(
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

        return evaluate_summary(
            self.expected,
            self.predicted,
        )

    def assert_metrics(
        self,
        report,
        tp,
        fp,
        fn,
        f1,
    ):

        metrics = report["overall_exact_match"]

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
    # Exact-match metric correctness: 8 tests
    # ------------------------------------------

    def test_01_perfect_summary(self):

        report = self.evaluate()

        self.assert_metrics(
            report, 10, 0, 0, "1.0000"
        )

        metrics = report["overall_exact_match"]

        self.assertEqual(
            metrics["precision"], "1.0000"
        )

        self.assertEqual(
            metrics["recall"], "1.0000"
        )

    def test_02_missing_reference_statement(self):

        self.predicted["decisions"].pop()

        report = self.evaluate()

        self.assert_metrics(
            report, 9, 0, 1, "0.9474"
        )

        self.assertEqual(
            report["overall_exact_match"]["recall"],
            "0.9000",
        )

    def test_03_unexpected_statement(self):

        self.predicted["risks"].append(
            "Fictional database outage"
        )

        report = self.evaluate()

        self.assert_metrics(
            report, 10, 1, 0, "0.9524"
        )

    def test_04_duplicate_statement(self):

        self.predicted["decisions"].append(
            self.predicted["decisions"][0]
        )

        report = self.evaluate()

        self.assert_metrics(
            report, 10, 1, 0, "0.9524"
        )

        unexpected = report["per_category"][
            "decisions"
        ]["unexpected_statements"]

        self.assertEqual(len(unexpected), 1)

        self.assertEqual(
            unexpected[0]["count"], 1
        )

    def test_05_empty_predictions(self):

        self.predicted = {
            category: []
            for category in CATEGORIES
        }

        report = self.evaluate()

        self.assert_metrics(
            report, 0, 0, 10, "0.0000"
        )

        self.assertIsNone(
            report["overall_exact_match"]["precision"]
        )

    def test_06_empty_reference(self):

        self.expected = {
            category: []
            for category in CATEGORIES
        }

        report = self.evaluate()

        self.assert_metrics(
            report, 0, 10, 0, "0.0000"
        )

        self.assertIsNone(
            report["overall_exact_match"]["recall"]
        )

    def test_07_both_empty(self):

        self.expected = {
            category: []
            for category in CATEGORIES
        }

        self.predicted = copy.deepcopy(
            self.expected
        )

        report = self.evaluate()

        self.assert_metrics(
            report, 0, 0, 0, None
        )

        self.assertIsNone(
            report["overall_exact_match"]["precision"]
        )

        self.assertIsNone(
            report["overall_exact_match"]["recall"]
        )

    def test_08_order_independent_matching(self):

        for category in CATEGORIES:

            self.predicted[category].reverse()

        report = self.evaluate()

        self.assert_metrics(
            report, 10, 0, 0, "1.0000"
        )

    # ------------------------------------------
    # Category-aware evaluation: 5 tests
    # ------------------------------------------

    def test_09_reference_category_counts(self):

        counts = {
            category: len(statements)
            for category, statements
            in self.expected.items()
        }

        self.assertEqual(
            counts,
            {
                "decisions": 3,
                "actions": 3,
                "risks": 2,
                "open_questions": 2,
            },
        )

    def test_10_fact_in_wrong_category(self):

        statement = self.predicted["decisions"].pop()

        self.predicted["risks"].append(
            statement
        )

        report = self.evaluate()

        self.assert_metrics(
            report, 9, 1, 1, "0.9000"
        )

        self.assertEqual(
            report["per_category"]["decisions"][
                "false_negatives"
            ],
            1,
        )

        self.assertEqual(
            report["per_category"]["risks"][
                "false_positives"
            ],
            1,
        )

    def test_11_missing_decision_coverage(self):

        self.predicted["decisions"].pop()

        report = self.evaluate()

        self.assertEqual(
            report["per_category"]["decisions"]["recall"],
            "0.6667",
        )

        self.assertEqual(
            report["per_category"]["actions"]["recall"],
            "1.0000",
        )

    def test_12_wrong_action_owner(self):

        self.predicted["actions"][0] = (
            self.predicted["actions"][0].replace(
                " | Ava | ",
                " | Ben | ",
            )
        )

        report = self.evaluate()

        self.assert_metrics(
            report, 9, 1, 1, "0.9000"
        )

        self.assertEqual(
            report["per_category"]["actions"][
                "true_positives"
            ],
            2,
        )

    def test_13_micro_averaged_metrics(self):

        self.predicted["decisions"].pop()

        self.predicted["risks"][0] = (
            "A fictional database outage has occurred"
        )

        self.predicted["open_questions"][0] = (
            "What API response latency is acceptable?"
        )

        report = self.evaluate()

        self.assert_metrics(
            report, 7, 2, 3, "0.7368"
        )

        overall = report["overall_exact_match"]

        self.assertEqual(
            overall["precision"], "0.7778"
        )

        self.assertEqual(
            overall["recall"], "0.7000"
        )

        expected_recall = {
            "decisions": "0.6667",
            "actions": "1.0000",
            "risks": "0.5000",
            "open_questions": "0.5000",
        }

        for category, value in expected_recall.items():

            with self.subTest(category=category):

                self.assertEqual(
                    report["per_category"][category][
                        "recall"
                    ],
                    value,
                )

    # ------------------------------------------
    # Semantic limitations and review: 6 tests
    # ------------------------------------------

    def test_14_paraphrase_requires_review(self):

        self.predicted["open_questions"][0] = (
            "What API response latency is acceptable?"
        )

        report = self.evaluate()

        self.assert_metrics(
            report, 9, 1, 1, "0.9000"
        )

        candidates = report["review_candidates"]

        self.assertEqual(len(candidates), 2)

        for candidate in candidates:

            self.assertEqual(
                candidate["review_status"],
                "pending",
            )

            self.assertIn(
                "semantic_paraphrase",
                candidate["possible_interpretations"],
            )

    def test_15_unsupported_claim_not_confirmed_hallucination(self):

        self.predicted["risks"].append(
            "A fictional production outage occurred"
        )

        report = self.evaluate()

        self.assertIsNone(
            report["semantic_evaluation"][
                "confirmed_hallucination_count"
            ]
        )

        self.assertIn(
            "unsupported_claim",
            report["review_candidates"][0][
                "possible_interpretations"
            ],
        )

    def test_16_contradiction_requires_review(self):

        self.predicted["decisions"][2] = (
            "Reject a phased deployment approach."
        )

        report = self.evaluate()

        self.assert_metrics(
            report, 9, 1, 1, "0.9000"
        )

        self.assertIsNone(
            report["semantic_evaluation"][
                "confirmed_contradiction_count"
            ]
        )

        unexpected = [
            candidate
            for candidate in report["review_candidates"]
            if candidate["reason"]
            == "unexpected_exact_match_statement"
        ]

        self.assertEqual(len(unexpected), 1)

        self.assertIn(
            "contradiction",
            unexpected[0]["possible_interpretations"],
        )

    def test_17_missing_fact_review_reason(self):

        self.predicted["decisions"].pop()

        report = self.evaluate()

        candidates = report["review_candidates"]

        self.assertEqual(len(candidates), 1)

        self.assertEqual(
            candidates[0]["reason"],
            "missing_exact_match_reference",
        )

        self.assertIn(
            "omitted_fact",
            candidates[0]["possible_interpretations"],
        )

    def test_18_duplicate_occurrence_review_reason(self):

        self.predicted["risks"].append(
            self.predicted["risks"][0]
        )

        report = self.evaluate()

        candidates = report["review_candidates"]

        self.assertEqual(len(candidates), 1)

        self.assertIn(
            "duplicate_occurrence",
            candidates[0]["possible_interpretations"],
        )

    def test_19_review_candidate_count(self):

        self.predicted["decisions"].pop()

        self.predicted["risks"][0] = (
            "Fictional database outage"
        )

        self.predicted["open_questions"][0] = (
            "What API response latency is acceptable?"
        )

        report = self.evaluate()

        candidates = report["review_candidates"]

        self.assertEqual(len(candidates), 5)

        reasons = [
            candidate["reason"]
            for candidate in candidates
        ]

        self.assertEqual(
            reasons.count(
                "unexpected_exact_match_statement"
            ),
            2,
        )

        self.assertEqual(
            reasons.count(
                "missing_exact_match_reference"
            ),
            3,
        )

    # ------------------------------------------
    # Input validation and normalization: 7 tests
    # ------------------------------------------

    def test_20_non_object_summary_rejected(self):

        with self.assertRaisesRegex(
            SummaryEvaluationError,
            "Summary must be an object",
        ):
            evaluate_summary(
                self.expected,
                [],
            )

    def test_21_missing_category_rejected(self):

        del self.predicted["risks"]

        with self.assertRaisesRegex(
            SummaryEvaluationError,
            "Missing summary categories",
        ):
            self.evaluate()

    def test_22_unexpected_category_rejected(self):

        self.predicted["recommendations"] = []

        with self.assertRaisesRegex(
            SummaryEvaluationError,
            "Unexpected summary categories",
        ):
            self.evaluate()

    def test_23_non_list_category_rejected(self):

        self.predicted["decisions"] = (
            "Invalid category value"
        )

        with self.assertRaisesRegex(
            SummaryEvaluationError,
            "expected a list",
        ):
            self.evaluate()

    def test_24_invalid_statement_values_rejected(self):

        for value in (
            None,
            "",
            " ",
            123,
            True,
            {},
            [],
        ):

            with self.subTest(value=value):

                invalid = copy.deepcopy(
                    self.predicted
                )

                invalid["risks"][0] = value

                with self.assertRaisesRegex(
                    SummaryEvaluationError,
                    "Statement must be a non-empty string",
                ):
                    evaluate_summary(
                        self.expected,
                        invalid,
                    )

    def test_25_case_and_whitespace_normalization(self):

        original = self.predicted["decisions"][0]

        self.predicted["decisions"][0] = (
            "  "
            + "   ".join(original.upper().split())
            + "  "
        )

        report = self.evaluate()

        self.assert_metrics(
            report, 10, 0, 0, "1.0000"
        )

    def test_26_punctuation_difference_not_ignored(self):

        self.predicted["decisions"][0] = (
            self.predicted["decisions"][0].rstrip(".")
        )

        report = self.evaluate()

        self.assert_metrics(
            report, 9, 1, 1, "0.9000"
        )

    # ------------------------------------------
    # Integration and safety controls: 4 tests
    # ------------------------------------------

    def test_27_complete_action_reference(self):

        self.assertEqual(
            self.expected["actions"][0],
            (
                "Prepare the pilot test plan"
                " | Ava | 2027-01-04"
            ),
        )

        self.assertEqual(
            sum(
                len(statements)
                for statements
                in self.expected.values()
            ),
            10,
        )

    def test_28_input_immutability(self):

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

    def test_29_json_round_trip(self):

        report = self.evaluate()

        serialized = json.dumps(
            report,
            allow_nan=False,
        )

        parsed = json.loads(serialized)

        self.assertEqual(parsed, report)

        self.assertEqual(
            parsed["metric_format"],
            "decimal_string_0_to_1",
        )

    def test_30_perfect_score_does_not_bypass_review(self):

        report = self.evaluate()

        self.assertEqual(
            report["overall_exact_match"]["f1"],
            "1.0000",
        )

        self.assertEqual(
            report["review_candidates"],
            [],
        )

        self.assertIs(
            report["human_review_required"],
            True,
        )

        self.assertIs(
            report["automatic_approval"],
            False,
        )

        semantic = report["semantic_evaluation"]

        self.assertEqual(
            semantic["status"],
            "not_measured",
        )

        for field in (
            "human_verified_factual_accuracy",
            "confirmed_hallucination_count",
            "confirmed_contradiction_count",
            "confirmed_semantic_coverage",
        ):

            with self.subTest(field=field):

                self.assertIsNone(
                    semantic[field]
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
