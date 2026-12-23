
"""Streamlit presentation layer for Project 02: AI Invoice Audit."""

import json
from decimal import Decimal
from unittest import result

import streamlit as st

from integrated_audit import (
    run_integrated_audit,
    serialize_audit_result,
)

from run_audit_scenarios import build_scenarios


APP_TITLE = "AI Invoice Audit"
APP_SUBTITLE = (
    "Intelligent Invoice & Purchase Order Reconciliation"
)


def configure_page() -> None:
    """Configure the Streamlit application page."""

    st.set_page_config(
        page_title=APP_TITLE,
        page_icon="📋",
        layout="wide",
        initial_sidebar_state="expanded",
    )


def render_sidebar() -> None:
    """Display execution configuration and safety boundaries."""

    with st.sidebar:

        st.header("Configuration")

        st.radio(
            "Execution mode",
            options=["Offline synthetic demo"],
            key="execution_mode",
            help=(
                "Uses fictional documents and simulated "
                "extraction responses."
            ),
        )

        st.divider()

        st.subheader("Environment")

        st.write("Dataset: Synthetic")
        st.write("API requests: Disabled")
        st.write("Demo currency: USD")

        st.divider()

        st.subheader("Engineering controls")

        st.write("• Deterministic financial reconciliation")
        st.write("• Decimal-based financial calculations")
        st.write("• Source evidence preservation")
        st.write("• Mandatory human review")
        st.write("• No automatic payment authorization")

        st.info(
            "Live extraction is not enabled in this "
            "application checkpoint."
        )


def render_header() -> None:
    """Display application branding and business context."""

    st.title(APP_TITLE)

    st.subheader(APP_SUBTITLE)

    st.caption(
        "ScaleDown AI | Build Cast | Project 02"
    )

    st.markdown(
        """
        Validate extracted invoice information, reconcile
        financial values against purchase orders, and present
        actionable exceptions for human investigation.
        """
    )

    st.warning(
        "Synthetic demonstration only. "
        "This application does not authorize or execute payments."
    )


def render_control_summary() -> None:
    """Display configured application safety controls."""

    st.subheader("Application Controls")

    columns = st.columns(4)

    columns[0].metric(
        label="Execution Mode",
        value="Offline",
    )

    columns[1].metric(
        label="Human Review",
        value="Mandatory",
    )

    columns[2].metric(
        label="Payment Authorization",
        value="Disabled",
    )

    columns[3].metric(
        label="Financial Precision",
        value="Decimal",
    )

    st.caption(
        "Configured design controls. "
        "No audit result has been generated."
    )



def render_source_documents(scenario: dict) -> None:
    """Display original synthetic invoice and PO documents."""

    st.subheader("Source Documents")

    invoice_column, po_column = st.columns(2)

    with invoice_column:

        st.markdown("#### Invoice")

        st.caption("Original synthetic invoice source")

        st.code(
            scenario["invoice_source"],
            language="text",
        )

    with po_column:

        st.markdown("#### Purchase Order")

        st.caption("Original synthetic purchase order source")

        st.code(
            scenario["po_source"],
            language="text",
        )


def render_input_evidence(scenario: dict) -> None:
    """Display simulated extraction responses and invoice history."""

    st.subheader("Input Evidence")

    invoice_tab, po_tab, history_tab = st.tabs([
        "Invoice Extraction JSON",
        "PO Extraction JSON",
        "Invoice History",
    ])

    with invoice_tab:

        st.caption(
            "Simulated extraction response. "
            "No live API request was executed."
        )

        st.json(scenario["invoice_response"])

    with po_tab:

        st.caption(
            "Simulated extraction response. "
            "No live API request was executed."
        )

        st.json(scenario["po_response"])

    with history_tab:

        history = scenario["history"]

        if history is None:

            st.warning(
                "Invoice history is unavailable. "
                "Duplicate verification cannot be completed."
            )

        elif not history:

            st.info(
                "Invoice history is available "
                "but contains no previous records."
            )

        else:

            st.caption("Synthetic historical invoice records")

            st.json(history)


def clear_audit_result() -> None:
    """Remove previously stored audit results."""

    st.session_state.pop("audit_result", None)
    st.session_state.pop("audit_scenario_id", None)


def execute_audit(scenario: dict) -> dict:
    """Execute the existing offline audit backend."""

    result = run_integrated_audit(
        scenario["invoice_response"],
        scenario["po_response"],
        scenario["invoice_source"],
        scenario["po_source"],
        scenario["history"],
    )

    if result.get("human_review_required") is not True:
        raise RuntimeError(
            "Safety invariant violated: "
            "human review must be required."
        )

    if result.get("payment_authorized") is not False:
        raise RuntimeError(
            "Safety invariant violated: "
            "payment authorization must remain disabled."
        )

    if result.get("status") not in {
        "AUDIT_MATCH",
        "AUDIT_EXCEPTION",
        "EXTRACTION_BLOCKED",
    }:
        raise ValueError(
            "Unexpected backend audit status."
        )

    # Verify that the backend result can be serialized.
    serialize_audit_result(result)

    return result


def format_money(value, currency=None) -> str:
    """Format Decimal monetary values without float conversion."""

    if value is None:
        return "N/A"

    if not isinstance(value, Decimal):
        raise TypeError(
            "Financial values must use Decimal."
        )

    if not value.is_finite():
        raise ValueError(
            "Non-finite financial value."
        )

    amount = f"{value:,.2f}"

    if currency:
        return f"{currency} {amount}"

    return amount


def format_quantity(value) -> str:
    """Display normalized quantity without float conversion."""

    if value is None:
        return "N/A"

    if not isinstance(value, Decimal):
        raise TypeError(
            "Quantity must use Decimal."
        )

    return format(value, "f")


def render_financial_reconciliation(result: dict) -> None:
    """Display actual backend financial reconciliation values."""

    st.divider()

    st.subheader("Financial Reconciliation")

    audit = result.get("audit_result")

    if (
        result.get("reconciliation_executed") is not True
        or audit is None
    ):

        st.warning(
            "Financial reconciliation was not executed. "
            "Financial metrics are unavailable."
        )

        return

    normalized = audit.get("normalized_values", {})

    invoice = normalized.get("invoice", {})
    po = normalized.get("po", {})

    calculated = audit.get("calculated_totals", {})

    invoice_currency = invoice.get("currency")
    po_currency = po.get("currency")

    invoice_total = invoice.get("total")
    po_total = po.get("total")

    calculated_invoice = calculated.get("invoice")
    calculated_po = calculated.get("po")

    first, second = st.columns(2)

    first.metric(
        "Invoice Stated Total",
        format_money(
            invoice_total,
            invoice_currency,
        ),
    )

    second.metric(
        "PO Stated Total",
        format_money(
            po_total,
            po_currency,
        ),
    )

    third, fourth = st.columns(2)

    third.metric(
        "Calculated Invoice Total",
        format_money(
            calculated_invoice,
            invoice_currency,
        ),
    )

    fourth.metric(
        "Calculated PO Total",
        format_money(
            calculated_po,
            po_currency,
        ),
    )

    st.markdown("#### Financial Field Comparison")

    comparison_rows = [
        {
            "Financial Field": "Quantity",
            "Invoice": format_quantity(
                invoice.get("quantity")
            ),
            "Purchase Order": format_quantity(
                po.get("quantity")
            ),
        },
        {
            "Financial Field": "Unit Price",
            "Invoice": format_money(
                invoice.get("unit_price"),
                invoice_currency,
            ),
            "Purchase Order": format_money(
                po.get("unit_price"),
                po_currency,
            ),
        },
        {
            "Financial Field": "Stated Total",
            "Invoice": format_money(
                invoice_total,
                invoice_currency,
            ),
            "Purchase Order": format_money(
                po_total,
                po_currency,
            ),
        },
        {
            "Financial Field": "Calculated Total",
            "Invoice": format_money(
                calculated_invoice,
                invoice_currency,
            ),
            "Purchase Order": format_money(
                calculated_po,
                po_currency,
            ),
        },
        {
            "Financial Field": "Currency",
            "Invoice": invoice_currency or "N/A",
            "Purchase Order": po_currency or "N/A",
        },
    ]

    st.table(comparison_rows)

    st.markdown("#### Financial Discrepancies")

    financial_codes = {
        "INVOICE_ARITHMETIC_MISMATCH",
        "PO_TOTAL_MISMATCH",
    }

    financial_exceptions = [
        item
        for item in audit.get("exceptions", [])
        if item.get("code") in financial_codes
    ]

    if financial_exceptions:

        for item in financial_exceptions:

            code = item["code"]

            currency = None

            if code == "INVOICE_ARITHMETIC_MISMATCH":
                currency = invoice_currency

            elif (
                code == "PO_TOTAL_MISMATCH"
                and invoice_currency == po_currency
            ):
                currency = invoice_currency

            st.error(
                f"{code}: "
                f"{format_money(item.get('difference'), currency)}"
            )

            st.caption(
                f"Actual: "
                f"{format_money(item.get('actual'), invoice_currency)}"
                f" | Expected: "
                f"{format_money(item.get('expected'), currency)}"
            )

        st.caption(
            "Exception differences represent independent "
            "audit controls and must not be added together."
        )

    else:

        st.info(
            "Neither invoice arithmetic mismatch nor "
            "PO total mismatch was reported."
        )

    if invoice_currency != po_currency:

        st.warning(
            "Invoice and purchase order currencies differ. "
            "Amounts must not be interpreted as directly "
            "comparable monetary values."
        )

    st.caption(
        "Financial values originate from the deterministic "
        "audit backend. No additional financial arithmetic "
        "is performed by this dashboard."
    )


def render_exception_management(result: dict) -> None:
    """Present actual audit exceptions and review evidence."""

    st.divider()

    st.subheader("Exception Management")

    review_reasons = result["review_reasons"]

    audit = result.get("audit_result")

    st.markdown("#### Review Reasons")

    if review_reasons:

        st.json(
            json.loads(
                serialize_audit_result(
                    {"review_reasons": review_reasons}
                )
            )["review_reasons"],
            expanded=True,
        )

    else:

        st.info(
            "No review reasons were reported by "
            "the backend. Human review remains mandatory."
        )

    st.markdown("#### Audit Exceptions")

    if audit is None:

        st.warning(
            "Financial and business audit exceptions "
            "are unavailable because reconciliation "
            "was not completed."
        )

    else:

        exceptions = audit.get("exceptions", [])

        st.metric(
            "Audit Exceptions",
            len(exceptions),
        )

        if exceptions:

            for index, item in enumerate(
                exceptions,
                start=1,
            ):

                code = item.get(
                    "code",
                    "UNSPECIFIED_EXCEPTION",
                )

                st.error(
                    f"Exception {index}: {code}"
                )

                with st.expander(
                    f"Evidence {index}: {code}"
                ):

                    st.json(
                        json.loads(
                            serialize_audit_result(item)
                        ),
                        expanded=True,
                    )

        else:

            st.info(
                "No exceptions were reported in "
                "the backend audit exception list."
            )

    with st.expander("Extraction Validation Evidence"):

        st.json(
            json.loads(
                serialize_audit_result(
                    {
                        "extraction_validation":
                            result["extraction_validation"]
                    }
                )
            )["extraction_validation"],
            expanded=False,
        )

    with st.expander("Source Verification Evidence"):

        st.json(
            json.loads(
                serialize_audit_result(
                    {
                        "source_evidence":
                            result["source_evidence"]
                    }
                )
            )["source_evidence"],
            expanded=False,
        )

    st.caption(
        "Review reasons and exceptions originate "
        "from actual backend execution. "
        "Exception counts are not monetary exposure."
    )


def render_business_controls(result: dict) -> None:
    """Display actual supplier and duplicate audit evidence."""

    st.divider()

    st.subheader("Business Controls")

    audit = result.get("audit_result")

    if (
        result.get("reconciliation_executed") is not True
        or audit is None
    ):

        st.warning(
            "Business controls are unavailable because "
            "reconciliation was not completed."
        )

        return

    controls = audit.get("business_controls")

    if not isinstance(controls, dict):

        st.warning(
            "Business control evidence is unavailable."
        )

        return

    st.markdown("#### Supplier Verification")

    suppliers = controls.get(
        "normalized_suppliers",
        {},
    )

    invoice_supplier = suppliers.get("invoice")
    po_supplier = suppliers.get("po")

    invoice_column, po_column = st.columns(2)

    invoice_column.metric(
        "Normalized Invoice Supplier",
        invoice_supplier or "N/A",
    )

    po_column.metric(
        "Normalized PO Supplier",
        po_supplier or "N/A",
    )

    st.caption(
        "Supplier values are normalized by the backend. "
        "Matching normalized names do not independently "
        "establish supplier authenticity."
    )

    st.markdown("#### Invoice Identity")

    invoice_key = controls.get("invoice_key")

    if invoice_key is None:

        st.warning(
            "Normalized invoice identity is unavailable."
        )

    else:

        st.json(
            json.loads(
                serialize_audit_result(
                    {"invoice_key": invoice_key}
                )
            )["invoice_key"]
        )

    st.markdown("#### Duplicate Invoice Verification")

    history_valid = controls.get("history_valid")

    duplicate_status = controls.get("duplicate_status")

    duplicate_matches = controls.get("duplicate_matches")

    if history_valid is True:
        history_display = "Yes"

    elif history_valid is False:
        history_display = "No"

    else:
        history_display = "N/A"

    history_column, matches_column = st.columns(2)

    history_column.metric(
        "Invoice History Valid",
        history_display,
    )

    if (
        history_valid is True
        and isinstance(duplicate_matches, list)
    ):

        matches_column.metric(
            "Duplicate Matches",
            len(duplicate_matches),
        )

    else:

        matches_column.metric(
            "Duplicate Matches",
            "N/A",
        )

    st.write(
        f"Duplicate verification status: "
        f"{duplicate_status or 'N/A'}"
    )

    if history_valid is not True:

        st.warning(
            "Invoice history is unavailable or invalid. "
            "Duplicate verification cannot provide "
            "a reliable clearance."
        )

    elif duplicate_matches:

        st.error(
            "Matching historical invoice records were "
            "reported. Human investigation is required."
        )

    elif (
        duplicate_status == "NO_MATCH_IN_HISTORY"
        and isinstance(duplicate_matches, list)
    ):

        st.info(
            "No matching invoice was found in the "
            "supplied synthetic history."
        )

    else:

        st.warning(
            "Duplicate verification did not establish "
            "a confirmed no-match result."
        )

    with st.expander("Duplicate Match Evidence"):

        st.json(
            json.loads(
                serialize_audit_result(
                    {
                        "duplicate_matches":
                            duplicate_matches
                    }
                )
            )["duplicate_matches"],
            expanded=False,
        )

    with st.expander("Complete Business Control Evidence"):

        st.json(
            json.loads(
                serialize_audit_result(controls)
            ),
            expanded=False,
        )

    st.caption(
        "Business control evidence originates from the "
        "deterministic backend. No payment authorization "
        "is granted by these checks."
    )



def render_human_review_guidance(result: dict) -> None:
    """Present controlled, status-specific reviewer guidance."""

    st.divider()

    st.subheader("Human Review Guidance")

    status = result["status"]

    if (
        result.get("human_review_required") is not True
        or result.get("payment_authorized") is not False
    ):

        st.error(
            "Safety invariant violation. "
            "Review guidance cannot be presented."
        )

        return

    st.warning(
        "Mandatory human review is required "
        "for every audit outcome."
    )

    if status == "AUDIT_MATCH":

        st.info(
            "Implemented audit checks matched. "
            "This is not payment approval."
        )

        actions = [
            "Verify the original invoice and purchase order.",
            "Confirm supplier identity and invoice reference.",
            "Review the supplied historical invoice evidence.",
            "Follow the organization's authorized approval process.",
        ]

    elif status == "AUDIT_EXCEPTION":

        st.error(
            "One or more audit exceptions "
            "require human investigation."
        )

        actions = [
            "Inspect all reported exception codes and review reasons.",
            "Compare actual values against expected values.",
            "Investigate supplier, purchase order and duplicate risks.",
            "Resolve discrepancies through an authorized review process.",
        ]

    elif status == "EXTRACTION_BLOCKED":

        st.warning(
            "Financial reconciliation could not be completed. "
            "Extraction issues require remediation."
        )

        actions = [
            "Inspect extraction validation and source evidence.",
            "Verify missing, conflicting or low-confidence fields.",
            "Obtain corrected and validated document information.",
            "Repeat the audit only after extraction issues are resolved.",
        ]

    else:

        st.error(
            "Unknown audit status. "
            "Escalate for technical investigation."
        )

        return

    st.markdown("#### Recommended Reviewer Actions")

    for index, action in enumerate(actions, start=1):

        st.markdown(f"{index}. {action}")

    st.markdown("#### Authorization Boundary")

    st.write("Human review policy: Mandatory")

    st.write("Payment authorization: Disabled")

    st.caption(
        "These instructions are advisory. "
        "This application does not record completed reviews, "
        "approve invoices, resolve exceptions or execute payments."
    )


def build_audit_export(
    scenario: dict,
    result: dict,
) -> str:
    """Build a validated, Decimal-safe audit JSON report."""

    if result.get("human_review_required") is not True:

        raise ValueError(
            "Export blocked: human review must be required."
        )

    if result.get("payment_authorized") is not False:

        raise ValueError(
            "Export blocked: payment authorization "
            "must remain disabled."
        )

    if result.get("status") not in {
        "AUDIT_MATCH",
        "AUDIT_EXCEPTION",
        "EXTRACTION_BLOCKED",
    }:

        raise ValueError(
            "Export blocked: unknown audit status."
        )

    report = {
        "metadata": {
            "schema_version": "1.0",
            "project": "02_invoice_audit",
            "scenario_id": scenario["id"],
            "scenario_name": scenario["name"],
            "data_classification": "SYNTHETIC",
            "execution_mode": "OFFLINE",
        },
        "audit_result": result,
    }

    serialized = serialize_audit_result(report)

    parsed = json.loads(serialized)

    if (
        parsed["audit_result"]["human_review_required"]
        is not True
    ):

        raise ValueError(
            "Export validation failed: human review."
        )

    if (
        parsed["audit_result"]["payment_authorized"]
        is not False
    ):

        raise ValueError(
            "Export validation failed: payment authorization."
        )

    return serialized


def render_audit_export(
    scenario: dict,
    result: dict,
) -> None:
    """Provide downloadable evidence for the current audit."""

    st.divider()

    st.subheader("Audit Evidence Export")

    scenario_id = scenario["id"]

    if (
        st.session_state.get("audit_scenario_id")
        != scenario_id
    ):

        st.warning(
            "Export unavailable: audit evidence does not "
            "belong to the selected scenario."
        )

        return

    try:

        payload = build_audit_export(
            scenario,
            result,
        )

    except (TypeError, ValueError, KeyError) as exc:

        st.error(
            "Audit export could not be generated."
        )

        st.caption(
            f"Diagnostic error type: {type(exc).__name__}"
        )

        return

    filename = f"invoice_audit_{scenario_id}.json"

    st.write(f"Export file: {filename}")

    st.caption(
        "Includes the complete executed audit result, "
        "synthetic scenario metadata and safety controls."
    )

    st.download_button(
        label="Download Audit JSON",
        data=payload.encode("utf-8"),
        file_name=filename,
        mime="application/json",
        key=f"download_audit_{scenario_id}",
    )

    st.caption(
        "This report is synthetic audit evidence. "
        "It is not an invoice approval, payment instruction "
        "or completed human-review record."
    )


def render_audit_result(result: dict) -> None:
    """Display actual backend audit outcomes."""

    st.subheader("Audit Results")

    status = result["status"]

    st.write(f"Audit execution status: {status}")

    if status == "AUDIT_MATCH":

        st.success(
            "Audit checks matched. "
            "Human review remains mandatory."
        )

    elif status == "AUDIT_EXCEPTION":

        st.error(
            "Audit exceptions detected. "
            "Human investigation is required."
        )

    elif status == "EXTRACTION_BLOCKED":

        st.warning(
            "Extraction validation blocked further "
            "financial reconciliation."
        )

    review_column, payment_column = st.columns(2)

    review_column.metric(
        "Human Review Required",
        "Yes" if result["human_review_required"] else "No",
    )

    payment_column.metric(
        "Payment Authorized",
        "Yes" if result["payment_authorized"] else "No",
    )

    render_financial_reconciliation(result)
    render_exception_management(result)
    render_business_controls(result)
    render_human_review_guidance(result)

    with st.expander("Actual Backend Audit Result"):

        st.caption(
            "Executed backend result, not predefined "
            "synthetic test expectations."
        )

        st.json(
            json.loads(
                serialize_audit_result(result)
            ),
            expanded=False,
        )


def render_audit_execution(scenario: dict) -> None:
    """Manage explicit execution and scenario-specific state."""

    st.divider()

    st.subheader("Audit Execution")

    scenario_id = scenario["id"]

    if (
        st.session_state.get("audit_scenario_id")
        != scenario_id
    ):
        clear_audit_result()

    if st.button(
        "Run Audit",
        key="run_audit",
        type="primary",
    ):

        clear_audit_result()

        try:

            with st.spinner("Executing offline audit..."):

                result = execute_audit(scenario)

            st.session_state["audit_result"] = result

            st.session_state["audit_scenario_id"] = (
                scenario_id
            )

        except Exception as exc:

            clear_audit_result()

            st.error(
                "Audit execution failed. "
                "No result has been retained."
            )

            st.caption(
                f"Diagnostic error type: "
                f"{type(exc).__name__}"
            )

            return

    result = st.session_state.get("audit_result")

    if result is None:

        st.info(
            "Click Run Audit to execute the selected "
            "synthetic scenario."
        )

        st.write("Audit execution status: Not started")

        return

    render_audit_result(result)
    render_audit_export(scenario, result)

def render_workspace() -> None:
    """Display the selected synthetic audit scenario."""

    st.divider()

    st.header("Invoice Audit Workspace")

    scenarios = {
        scenario["id"]: scenario
        for scenario in build_scenarios()
    }

    if not scenarios:

        st.error("No synthetic scenarios are available.")

        return

    selected_id = st.selectbox(
        "Choose synthetic scenario",
        options=list(scenarios),
        format_func=lambda scenario_id: (
            f"{scenario_id} - "
            f"{scenarios[scenario_id]['name']}"
        ),
        key="selected_scenario_id",on_change=clear_audit_result,
    )

    scenario = scenarios[selected_id]

    st.caption(
        f"Selected scenario: {scenario['id']} | "
        f"{scenario['name']}"
    )

    render_source_documents(scenario)

    render_input_evidence(scenario)

    with st.expander("Synthetic Test Expectations"):

        st.caption(
            "Predefined fixture expectations. "
            "These are not executed audit results."
        )

        st.write(
            "Expected status:",
            scenario["expected_status"],
        )

        st.json(
            sorted(scenario["expected_reasons"])
        )

    render_audit_execution(scenario)



def render_footer() -> None:
    """Display application scope and limitations."""

    st.divider()

    st.caption(
        "Project 02 — AI Invoice Audit | "
        "Synthetic data only | "
        "Human review required | "
        "No payment execution"
    )


def main() -> None:
    """Render the application foundation."""

    configure_page()

    render_sidebar()
    render_header()
    render_control_summary()
    render_workspace()
    render_footer()


if __name__ == "__main__":
    main()
