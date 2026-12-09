from pathlib import Path

import pandas as pd
import streamlit as st

from metrics import calculate_metrics

ROOT = Path(__file__).resolve().parents[1]
RESULTS_FILE = ROOT / "output" / "routing_results.csv"

st.set_page_config(
    page_title="AI Email Router",
    page_icon="📧",
    layout="wide"
)

st.title("AI Email Router")
st.caption("Powered by ScaleDown AI | Synthetic baseline evaluation")

st.info(
    "Demonstration using fictional emails only. "
    "No real emails are sent or forwarded."
)

if not RESULTS_FILE.exists():
    st.error("Routing results not found. Run batch_runner.py first.")
    st.stop()

df = pd.read_csv(
    RESULTS_FILE,
    dtype=str,
    keep_default_na=False
)

metrics = calculate_metrics()

st.subheader("Performance overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric("Total emails", metrics["Total emails"])
col2.metric("AI accuracy", metrics["Classification accuracy"])
col3.metric("Human review", metrics["Human review rate"])
col4.metric("Avg. latency", metrics["Average latency (ms)"] + " ms")

col5, col6, col7, col8 = st.columns(4)

col5.metric("Routing accuracy", metrics["Routing accuracy"])
col6.metric("Routing coverage", metrics["Routing coverage"])
col7.metric("Processing errors", metrics["Processing errors"])
col8.metric("Department assignments", metrics["Department assignments"])

st.divider()

st.subheader("Department assignments")

queue_counts = df["assigned_queue"].value_counts()

st.bar_chart(queue_counts)

st.divider()

st.subheader("Routing results")

selected_queue = st.selectbox(
    "Filter by assigned queue",
    ["All", "billing", "technical", "sales", "general", "human_review"]
)

if selected_queue == "All":
    filtered = df
else:
    filtered = df[df["assigned_queue"] == selected_queue]

st.caption(f"Displaying {len(filtered)} of {len(df)} emails")

st.dataframe(
    filtered,
    hide_index=True,
    use_container_width=True
)

st.subheader("Human-review queue")

review_rows = df[df["assigned_queue"] == "human_review"]

if review_rows.empty:
    st.success("No emails require human review in this baseline dataset.")
else:
    st.warning(f"{len(review_rows)} emails require human review.")
    st.dataframe(review_rows, hide_index=True)

st.download_button(
    label="Download routing results",
    data=RESULTS_FILE.read_bytes(),
    file_name="routing_results.csv",
    mime="text/csv"
)

st.divider()

st.caption(
    "Evaluation scope: 20 synthetic baseline emails. "
    "Results do not establish production accuracy or readiness."
)

# Interactive live classification

from decimal import Decimal
from pipeline import process_email

st.divider()
st.header("Live email classification")

st.caption(
    "Use fictional emails only. "
    "Do not enter personal or confidential information."
)

with st.form("live_classification_form"):

    subject = st.text_input(
        "Email subject",
        value="Login failure"
    )

    body = st.text_area(
        "Email body",
        value="I cannot sign in even after resetting my password.",
        height=120
    )

    risk = st.selectbox(
        "Risk assessment",
        ["Unknown risk", "Normal risk", "High stakes"]
    )

    submitted = st.form_submit_button("Classify email")

if submitted:

    if not subject.strip() and not body.strip():
        st.warning("Please enter an email subject or body.")

    else:
        risk_mapping = {
            "Unknown risk": None,
            "Normal risk": False,
            "High stakes": True
        }

        with st.spinner("Processing email with ScaleDown AI..."):

            result = process_email(
                subject=subject,
                body=body,
                high_stakes=risk_mapping[risk]
            )

        st.session_state["live_result"] = result

    if not subject.strip() and not body.strip():
        st.session_state.pop("live_result", None)

if "live_result" in st.session_state:

    result = st.session_state["live_result"]

    st.subheader("Classification result")

    c1, c2, c3, c4 = st.columns(4)

    c1.metric(
        "Predicted queue",
        result["predicted_queue"] or "Unavailable"
    )

    c2.metric(
        "Assigned queue",
        result["assigned_queue"]
    )

    confidence = result["confidence"]

    confidence_display = (
        f"{Decimal(confidence) * Decimal('100'):.2f}%"
        if confidence is not None
        else "N/A"
    )

    c3.metric("Confidence", confidence_display)

    c4.metric(
        "Latency",
        result["latency_ms"] + " ms"
    )

    if result["assigned_queue"] == "human_review":

        st.warning(
            "Human review required: " + result["reason"]
        )

    else:
        st.success(
            "Eligible for assignment to: "
            + result["assigned_queue"]
        )

    with st.expander("Inspect structured pipeline response"):
        st.json(result)

    st.caption(
        "Live demonstration results are separate from "
        "the baseline performance metrics above."
    )

