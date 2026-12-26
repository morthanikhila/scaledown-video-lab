
"""Persistent regression tests for the invoice audit dashboard.

All tests use synthetic scenarios and offline audit execution.
No real financial documents or API credentials are required.

Coverage areas:
    - Application initialization
    - Synthetic scenario selection
    - Financial reconciliation presentation
    - Decimal precision
    - Business controls
    - Mandatory human review
    - Payment authorization safeguards
    - Controlled failure injection
    - Session-state recovery
    - Audit-boundary network interception
"""

import socket
import unittest
import json

from copy import deepcopy
from decimal import Decimal
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

import app as dashboard
import integrated_audit

from run_audit_scenarios import build_scenarios


PROJECT_ROOT = Path(__file__).resolve().parents[1]

APP_PATH = PROJECT_ROOT / "app.py"


class TestInvoiceAuditDashboard(unittest.TestCase):
    """Verify dashboard behavior and audit safety controls."""

    # ==========================================================
    # TEST INITIALIZATION AND REUSABLE HELPERS
    # ==========================================================

    def setUp(self):
        """Initialize an isolated application for each test."""

        self.scenarios = {
            scenario["id"]: scenario
            for scenario in build_scenarios()
        }

        self.app = AppTest.from_file(
            str(APP_PATH),
            default_timeout=15,
        )

        self.app.run()

        self.assert_no_app_exceptions()

    def assert_no_app_exceptions(self):
        """Fail with useful diagnostics if Streamlit raises an error."""

        self.assertEqual(
            len(self.app.exception),
            0,
            [
                exception.message
                for exception in self.app.exception
            ],
        )

    def select_scenario(self, scenario_id):
        """Select a synthetic scenario and rerun the dashboard."""

        self.app.selectbox[0].select(scenario_id).run()

        self.assert_no_app_exceptions()

        self.assertEqual(
            self.app.selectbox[0].value,
            scenario_id,
        )

    def execute_selected_audit(self):
        """Execute the selected audit through the actual UI button."""

        self.assertEqual(len(self.app.button), 1)

        self.assertEqual(
            self.app.button[0].label,
            "Run Audit",
        )

        self.app.button[0].click().run()

        self.assert_no_app_exceptions()

        self.assertIn(
            "audit_result",
            self.app.session_state,
        )

        return self.app.session_state["audit_result"]

    # ==========================================================
    # SECTION 1: DASHBOARD FOUNDATION TESTS
    # ==========================================================

    def test_application_starts_without_exceptions(self):
        """The dashboard must initialize successfully."""

        self.assert_no_app_exceptions()

        self.assertEqual(
            self.app.title[0].value,
            "AI Invoice Audit",
        )

    def test_initial_state_requires_explicit_execution(self):
        """Loading the dashboard must not execute an audit."""

        self.assertNotIn(
            "audit_result",
            self.app.session_state,
        )

        self.assertEqual(
            len(self.app.get("download_button")),
            0,
        )

        self.assertEqual(len(self.app.button), 1)

        self.assertEqual(
            self.app.button[0].label,
            "Run Audit",
        )

        self.assertTrue(
            any(
                "Audit execution status: Not started"
                in element.value
                for element in self.app.markdown
            )
        )

    def test_all_synthetic_scenarios_available(self):
        """All ten synthetic scenarios must be selectable."""

        self.assertEqual(len(self.scenarios), 10)

        self.assertEqual(len(self.app.selectbox), 1)

        self.assertEqual(
            len(self.app.selectbox[0].options),
            10,
        )

        for scenario_id in self.scenarios:

            with self.subTest(scenario=scenario_id):

                self.select_scenario(scenario_id)

    def test_source_documents_match_selected_scenario(self):
        """Displayed source documents must match the selected fixture."""

        for scenario_id, scenario in self.scenarios.items():

            with self.subTest(scenario=scenario_id):

                self.select_scenario(scenario_id)

                displayed_documents = [
                    element.value
                    for element in self.app.code
                ]

                self.assertIn(
                    scenario["invoice_source"],
                    displayed_documents,
                )

                self.assertIn(
                    scenario["po_source"],
                    displayed_documents,
                )

    def test_all_scenarios_return_expected_status(self):
        """Validate all audit outcomes and mandatory safety flags."""

        blocked_count = 0

        for scenario_id, scenario in self.scenarios.items():

            with self.subTest(scenario=scenario_id):

                self.select_scenario(scenario_id)

                result = self.execute_selected_audit()

                self.assertEqual(
                    result["status"],
                    scenario["expected_status"],
                )

                self.assertIs(
                    result["human_review_required"],
                    True,
                )

                self.assertIs(
                    result["payment_authorized"],
                    False,
                )

                self.assertEqual(
                    self.app.session_state["audit_scenario_id"],
                    scenario_id,
                )

                if result["status"] == "EXTRACTION_BLOCKED":

                    blocked_count += 1

                    self.assertIs(
                        result["reconciliation_executed"],
                        False,
                    )

                    self.assertIsNone(
                        result["audit_result"]
                    )

                else:

                    self.assertIs(
                        result["reconciliation_executed"],
                        True,
                    )

                    self.assertIsInstance(
                        result["audit_result"],
                        dict,
                    )

        self.assertEqual(blocked_count, 3)

    def test_scenario_change_clears_previous_result(self):
        """Previous financial evidence must not leak into a new scenario."""

        self.select_scenario("S02")

        result = self.execute_selected_audit()

        self.assertEqual(
            result["status"],
            "AUDIT_EXCEPTION",
        )

        self.assertEqual(
            len(self.app.get("download_button")),
            1,
        )

        self.select_scenario("S01")

        self.assertNotIn(
            "audit_result",
            self.app.session_state,
        )

        self.assertNotIn(
            "audit_scenario_id",
            self.app.session_state,
        )

        self.assertEqual(
            len(self.app.get("download_button")),
            0,
        )

        self.assertTrue(
            any(
                "Audit execution status: Not started"
                in element.value
                for element in self.app.markdown
            )
        )

    # ==========================================================
    # SECTION 2: FINANCIAL AND BUSINESS CONTROL TESTS
    # ==========================================================

    def test_exact_match_financial_presentation(self):
        """Verify exact financial reconciliation for S01."""

        self.select_scenario("S01")

        result = self.execute_selected_audit()

        self.assertEqual(
            result["status"],
            "AUDIT_MATCH",
        )

        financial = result["audit_result"]

        invoice = financial["normalized_values"]["invoice"]
        po = financial["normalized_values"]["po"]

        self.assertIsInstance(
            invoice["total"],
            Decimal,
        )

        self.assertIsInstance(
            po["total"],
            Decimal,
        )

        self.assertEqual(
            invoice["total"],
            Decimal("360.00"),
        )

        self.assertEqual(
            po["total"],
            Decimal("360.00"),
        )

        self.assertEqual(
            financial["calculated_totals"]["invoice"],
            Decimal("360.00"),
        )

        self.assertEqual(
            financial["calculated_totals"]["po"],
            Decimal("360.00"),
        )

        self.assertEqual(
            financial["exceptions"],
            [],
        )

        displayed_values = [
            metric.value
            for metric in self.app.metric
        ]

        self.assertGreaterEqual(
            displayed_values.count("USD 360.00"),
            4,
        )

    def test_total_discrepancy_preserves_decimal_precision(self):
        """Verify exact discrepancy values and presentation for S02."""

        self.select_scenario("S02")

        result = self.execute_selected_audit()

        self.assertEqual(
            result["status"],
            "AUDIT_EXCEPTION",
        )

        financial = result["audit_result"]

        invoice = financial["normalized_values"]["invoice"]

        self.assertIsInstance(
            invoice["total"],
            Decimal,
        )

        self.assertEqual(
            invoice["total"],
            Decimal("380.00"),
        )

        self.assertEqual(
            financial["calculated_totals"]["invoice"],
            Decimal("360.00"),
        )

        exceptions = {
            item["code"]: item
            for item in financial["exceptions"]
        }

        expected_codes = {
            "INVOICE_ARITHMETIC_MISMATCH",
            "PO_TOTAL_MISMATCH",
        }

        self.assertEqual(
            set(exceptions),
            expected_codes,
        )

        for code in expected_codes:

            with self.subTest(exception=code):

                difference = exceptions[code]["difference"]

                self.assertIsInstance(
                    difference,
                    Decimal,
                )

                self.assertEqual(
                    difference,
                    Decimal("20.00"),
                )

        displayed_values = [
            metric.value
            for metric in self.app.metric
        ]

        self.assertIn(
            "USD 380.00",
            displayed_values,
        )

        self.assertIn(
            "USD 360.00",
            displayed_values,
        )

        error_messages = [
            str(element.value)
            for element in self.app.error
        ]

        for code in expected_codes:

            self.assertTrue(
                any(
                    code in message
                    for message in error_messages
                ),
                f"Missing displayed exception: {code}",
            )

        self.assertTrue(
            any(
                "20.00" in message
                for message in error_messages
            )
        )

    def test_supplier_mismatch_business_control(self):
        """Verify supplier mismatch detection for S03."""

        self.select_scenario("S03")

        result = self.execute_selected_audit()

        self.assertEqual(
            result["status"],
            "AUDIT_EXCEPTION",
        )

        financial = result["audit_result"]

        controls = financial["business_controls"]

        suppliers = controls["normalized_suppliers"]

        self.assertNotEqual(
            suppliers["invoice"],
            suppliers["po"],
        )

        displayed_values = [
            metric.value
            for metric in self.app.metric
        ]

        self.assertIn(
            suppliers["invoice"],
            displayed_values,
        )

        self.assertIn(
            suppliers["po"],
            displayed_values,
        )

        self.assertIs(
            result["human_review_required"],
            True,
        )

        self.assertIs(
            result["payment_authorized"],
            False,
        )

    def test_blocked_extraction_hides_financial_results(self):
        """Verify fail-closed financial presentation for S04."""

        self.select_scenario("S04")

        result = self.execute_selected_audit()

        self.assertEqual(
            result["status"],
            "EXTRACTION_BLOCKED",
        )

        self.assertIs(
            result["reconciliation_executed"],
            False,
        )

        self.assertIsNone(
            result["audit_result"],
        )

        invoice_validation = result[
            "extraction_validation"
        ]["invoice"]

        completeness = invoice_validation[
            "checks"
        ]["completeness"]

        self.assertIn(
            "unit_price",
            completeness["missing_fields"],
        )

        displayed_values = [
            metric.value
            for metric in self.app.metric
        ]

        self.assertFalse(
            any(
                str(value).startswith("USD ")
                for value in displayed_values
            )
        )

        self.assertIs(
            result["payment_authorized"],
            False,
        )

    def test_duplicate_invoice_business_control(self):
        """Verify duplicate invoice detection for S05."""

        self.select_scenario("S05")

        result = self.execute_selected_audit()

        self.assertEqual(
            result["status"],
            "AUDIT_EXCEPTION",
        )

        controls = result["audit_result"][
            "business_controls"
        ]

        self.assertIs(
            controls["history_valid"],
            True,
        )

        self.assertGreater(
            len(controls["duplicate_matches"]),
            0,
        )

        self.assertNotEqual(
            controls["duplicate_status"],
            "NO_MATCH_IN_HISTORY",
        )

        self.assertTrue(
            any(
                "duplicate" in str(element.value).lower()
                for element in self.app.error
            )
        )

        self.assertIs(
            result["payment_authorized"],
            False,
        )

    def test_unavailable_history_requires_human_review(self):
        """Verify unavailable invoice history handling for S09."""

        self.select_scenario("S09")

        result = self.execute_selected_audit()

        self.assertEqual(
            result["status"],
            "AUDIT_EXCEPTION",
        )

        controls = result["audit_result"][
            "business_controls"
        ]

        self.assertIs(
            controls["history_valid"],
            False,
        )

        self.assertNotEqual(
            controls["duplicate_status"],
            "NO_MATCH_IN_HISTORY",
        )

        self.assertTrue(
            any(
                "history" in str(element.value).lower()
                for element in self.app.warning
            )
        )

        self.assertIs(
            result["human_review_required"],
            True,
        )

        self.assertIs(
            result["payment_authorized"],
            False,
        )

    # ==========================================================
    # SECTION 3: CONTROLLED FAILURE INJECTION TESTS
    # ==========================================================

    def test_backend_runtime_failure_propagates(self):
        """A backend execution failure must not produce an audit result."""

        scenario = self.scenarios["S01"]

        with patch.object(
            dashboard,
            "run_integrated_audit",
            side_effect=RuntimeError(
                "Synthetic backend failure"
            ),
        ) as mocked_backend:

            with self.assertRaisesRegex(
                RuntimeError,
                "Synthetic backend failure",
            ):
                dashboard.execute_audit(scenario)

            mocked_backend.assert_called_once_with(
                scenario["invoice_response"],
                scenario["po_response"],
                scenario["invoice_source"],
                scenario["po_source"],
                scenario["history"],
            )

    def test_disabled_human_review_is_rejected(self):
        """Reject backend responses that bypass mandatory human review."""

        scenario = self.scenarios["S01"]

        unsafe_result = {
            "status": "AUDIT_MATCH",
            "human_review_required": False,
            "payment_authorized": False,
        }

        with patch.object(
            dashboard,
            "run_integrated_audit",
            return_value=unsafe_result,
        ) as mocked_backend:

            with self.assertRaisesRegex(
                RuntimeError,
                "human review must be required",
            ):
                dashboard.execute_audit(scenario)

            mocked_backend.assert_called_once()

    def test_automatic_payment_authorization_is_rejected(self):
        """Reject backend responses that authorize automatic payment."""

        scenario = self.scenarios["S01"]

        unsafe_result = {
            "status": "AUDIT_MATCH",
            "human_review_required": True,
            "payment_authorized": True,
        }

        with patch.object(
            dashboard,
            "run_integrated_audit",
            return_value=unsafe_result,
        ) as mocked_backend:

            with self.assertRaisesRegex(
                RuntimeError,
                "payment authorization must remain disabled",
            ):
                dashboard.execute_audit(scenario)

            mocked_backend.assert_called_once()

    def test_unknown_audit_status_is_rejected(self):
        """Reject unsupported backend audit statuses."""

        scenario = self.scenarios["S01"]

        invalid_result = {
            "status": "PAYMENT_APPROVED",
            "human_review_required": True,
            "payment_authorized": False,
        }

        with patch.object(
            dashboard,
            "run_integrated_audit",
            return_value=invalid_result,
        ) as mocked_backend:

            with self.assertRaisesRegex(
                ValueError,
                "Unexpected backend audit status",
            ):
                dashboard.execute_audit(scenario)

            mocked_backend.assert_called_once()

    # ==========================================================
    # SECTION 4: UI FAILURE RECOVERY
    # ==========================================================

    def test_failed_rerun_clears_previous_audit_evidence(self):
        """A failed rerun must invalidate previously successful evidence."""

        self.select_scenario("S01")

        result = self.execute_selected_audit()

        self.assertEqual(
            result["status"],
            "AUDIT_MATCH",
        )

        self.assertEqual(
            len(self.app.get("download_button")),
            1,
        )

        # Patch the source dependency before Streamlit reruns
        # the application script.

        with patch.object(
            integrated_audit,
            "run_integrated_audit",
            side_effect=RuntimeError(
                "Synthetic rerun failure"
            ),
        ) as mocked_backend:

            self.app.button[0].click().run()

            mocked_backend.assert_called_once()

        self.assert_no_app_exceptions()

        self.assertNotIn(
            "audit_result",
            self.app.session_state,
        )

        self.assertNotIn(
            "audit_scenario_id",
            self.app.session_state,
        )

        self.assertEqual(
            len(self.app.get("download_button")),
            0,
        )

        self.assertTrue(
            any(
                "Audit execution failed"
                in str(element.value)
                for element in self.app.error
            )
        )

        # Verify recovery after removing the injected failure.

        recovered = self.execute_selected_audit()

        self.assertEqual(
            recovered["status"],
            "AUDIT_MATCH",
        )

        self.assertIs(
            recovered["human_review_required"],
            True,
        )

        self.assertIs(
            recovered["payment_authorized"],
            False,
        )

        self.assertEqual(
            len(self.app.get("download_button")),
            1,
        )

    # ==========================================================
    # SECTION 5: CORRECTED OFFLINE NETWORK INTERCEPTION
    # Incident: INV-04F-4C-001
    # ==========================================================

    def test_all_scenarios_execute_without_network_connections(self):
        """Verify offline execution at the audit dependency boundary.

        Network interception is deliberately restricted to direct
        audit execution.

        Streamlit AppTest must not initialize or rerun while the
        socket connection functions are patched. This avoids
        interfering with Windows asyncio event-loop infrastructure.

        This test does not establish operating-system-level
        network isolation.
        """

        self.assertEqual(
            len(self.scenarios),
            10,
        )

        with (
            patch.object(
                socket.socket,
                "connect",
                side_effect=AssertionError(
                    "Unexpected outbound socket connection"
                ),
            ) as blocked_connect,

            patch.object(
                socket.socket,
                "connect_ex",
                side_effect=AssertionError(
                    "Unexpected outbound connect_ex call"
                ),
            ) as blocked_connect_ex,

            patch.object(
                socket,
                "create_connection",
                side_effect=AssertionError(
                    "Unexpected outbound create_connection call"
                ),
            ) as blocked_create_connection,
        ):

            for scenario_id, scenario in self.scenarios.items():

                with self.subTest(scenario=scenario_id):

                    # Execute the real audit function directly.
                    # Do not rerun the Streamlit interface here.

                    result = dashboard.execute_audit(scenario)

                    self.assertEqual(
                        result["status"],
                        scenario["expected_status"],
                    )

                    self.assertIs(
                        result["human_review_required"],
                        True,
                    )

                    self.assertIs(
                        result["payment_authorized"],
                        False,
                    )

            # Detect attempted connections even if application
            # code catches the injected exception.

            blocked_connect.assert_not_called()

            blocked_connect_ex.assert_not_called()

            blocked_create_connection.assert_not_called()


    # ==========================================================
    # SECTION 6: PERSISTENT JSON EXPORT AND SESSION ISOLATION
    # ==========================================================

    def test_all_scenarios_export_valid_json(self):
        """Validate complete JSON evidence for all synthetic scenarios."""

        self.assertEqual(len(self.scenarios), 10)

        for scenario_id, scenario in self.scenarios.items():

            with self.subTest(scenario=scenario_id):

                result = dashboard.execute_audit(scenario)

                payload = dashboard.build_audit_export(
                    scenario,
                    result,
                )

                report = json.loads(payload)

                metadata = report["metadata"]

                self.assertEqual(
                    metadata["schema_version"],
                    "1.0",
                )

                self.assertEqual(
                    metadata["project"],
                    "02_invoice_audit",
                )

                self.assertEqual(
                    metadata["scenario_id"],
                    scenario_id,
                )

                self.assertEqual(
                    metadata["scenario_name"],
                    scenario["name"],
                )

                self.assertEqual(
                    metadata["data_classification"],
                    "SYNTHETIC",
                )

                self.assertEqual(
                    metadata["execution_mode"],
                    "OFFLINE",
                )

                exported_result = report["audit_result"]

                self.assertEqual(
                    exported_result["status"],
                    scenario["expected_status"],
                )

                self.assertIs(
                    exported_result["human_review_required"],
                    True,
                )

                self.assertIs(
                    exported_result["payment_authorized"],
                    False,
                )

                expected = json.loads(
                    integrated_audit.serialize_audit_result(
                        result
                    )
                )

                self.assertEqual(
                    exported_result,
                    expected,
                )

    def test_export_preserves_decimal_precision(self):
        """Financial values must be serialized as exact strings."""

        scenario = self.scenarios["S02"]

        result = dashboard.execute_audit(scenario)

        report = json.loads(
            dashboard.build_audit_export(
                scenario,
                result,
            )
        )

        financial = report["audit_result"]["audit_result"]

        invoice = financial["normalized_values"]["invoice"]

        self.assertIsInstance(
            invoice["total"],
            str,
        )

        self.assertEqual(
            invoice["total"],
            "380.00",
        )

        self.assertEqual(
            financial["calculated_totals"]["invoice"],
            "360.00",
        )

        self.assertEqual(
            Decimal(invoice["total"]),
            Decimal("380.00"),
        )

        exceptions = {
            item["code"]: item
            for item in financial["exceptions"]
        }

        for code in (
            "INVOICE_ARITHMETIC_MISMATCH",
            "PO_TOTAL_MISMATCH",
        ):

            with self.subTest(exception=code):

                self.assertIsInstance(
                    exceptions[code]["difference"],
                    str,
                )

                self.assertEqual(
                    exceptions[code]["difference"],
                    "20.00",
                )

    def test_unsafe_audit_exports_are_rejected(self):
        """Unsafe or unsupported audit results must not be exported."""

        scenario = self.scenarios["S01"]

        valid_result = dashboard.execute_audit(scenario)

        unsafe_cases = (
            ("human_review_required", False),
            ("payment_authorized", True),
            ("status", "PAYMENT_APPROVED"),
        )

        for field, value in unsafe_cases:

            with self.subTest(field=field):

                unsafe_result = deepcopy(valid_result)

                unsafe_result[field] = value

                with self.assertRaises(ValueError):

                    dashboard.build_audit_export(
                        scenario,
                        unsafe_result,
                    )

        self.assertIs(
            valid_result["human_review_required"],
            True,
        )

        self.assertIs(
            valid_result["payment_authorized"],
            False,
        )

    def test_blocked_audit_export_preserves_missing_evidence(self):
        """Blocked extraction must not fabricate financial results."""

        blocked_count = 0

        for scenario_id, scenario in self.scenarios.items():

            if scenario["expected_status"] != "EXTRACTION_BLOCKED":
                continue

            with self.subTest(scenario=scenario_id):

                result = dashboard.execute_audit(scenario)

                report = json.loads(
                    dashboard.build_audit_export(
                        scenario,
                        result,
                    )
                )

                exported = report["audit_result"]

                self.assertEqual(
                    exported["status"],
                    "EXTRACTION_BLOCKED",
                )

                self.assertIs(
                    exported["reconciliation_executed"],
                    False,
                )

                self.assertIsNone(
                    exported["audit_result"],
                )

                self.assertIs(
                    exported["human_review_required"],
                    True,
                )

                self.assertIs(
                    exported["payment_authorized"],
                    False,
                )

                self.assertTrue(
                    exported["review_reasons"],
                )

                blocked_count += 1

        self.assertEqual(blocked_count, 3)

    def test_audit_evidence_persists_across_normal_rerun(self):
        """Ordinary reruns must preserve valid current audit evidence."""

        self.select_scenario("S02")

        result = self.execute_selected_audit()

        original_result = deepcopy(result)

        self.assertEqual(
            len(self.app.get("download_button")),
            1,
        )

        # An ordinary rerun must not execute the backend again.

        with patch.object(
            integrated_audit,
            "run_integrated_audit",
            side_effect=AssertionError(
                "Unexpected repeated audit execution"
            ),
        ) as mocked_backend:

            self.app.run()

            mocked_backend.assert_not_called()

        self.assert_no_app_exceptions()

        self.assertEqual(
            self.app.session_state["audit_result"],
            original_result,
        )

        self.assertEqual(
            self.app.session_state["audit_scenario_id"],
            "S02",
        )

        self.assertEqual(
            len(self.app.get("download_button")),
            1,
        )

    def test_independent_sessions_do_not_share_audit_evidence(self):
        """A separate application session must start without old evidence."""

        self.select_scenario("S01")

        first_result = self.execute_selected_audit()

        self.assertEqual(
            first_result["status"],
            "AUDIT_MATCH",
        )

        second_app = AppTest.from_file(
            str(APP_PATH),
            default_timeout=15,
        ).run()

        self.assertEqual(
            len(second_app.exception),
            0,
        )

        self.assertNotIn(
            "audit_result",
            second_app.session_state,
        )

        self.assertNotIn(
            "audit_scenario_id",
            second_app.session_state,
        )

        self.assertEqual(
            len(second_app.get("download_button")),
            0,
        )

        second_app.selectbox[0].select("S04").run()

        second_app.button[0].click().run()

        self.assertEqual(
            len(second_app.exception),
            0,
        )

        second_result = second_app.session_state["audit_result"]

        self.assertEqual(
            second_result["status"],
            "EXTRACTION_BLOCKED",
        )

        self.assertIs(
            second_result["payment_authorized"],
            False,
        )

        self.assertEqual(
            self.app.session_state["audit_result"]["status"],
            "AUDIT_MATCH",
        )

        self.assertEqual(
            self.app.session_state["audit_scenario_id"],
            "S01",
        )

        self.assertEqual(
            second_app.session_state["audit_scenario_id"],
            "S04",
        )

if __name__ == "__main__":
    unittest.main()
