
"""Measurable offline acceptance scenarios for Project 02."""

import json

from copy import deepcopy
from decimal import Decimal
from statistics import median
from time import perf_counter_ns

from integrated_audit import (
    run_integrated_audit,
    serialize_audit_result,
)


def make_document(fields):
    """Build synthetic source text and extraction fixtures."""

    source = "\n".join(
        f"{field}: {value}"
        for field, value in fields.items()
    )

    response = {
        "entities": [
            {
                "type": field,
                "text": value,
                "confidence": "0.98",
            }
            for field, value in fields.items()
        ]
    }

    return response, source


def build_scenarios():

    po = {
        "vendor": "Acme Parts",
        "document_id": "PO-227",
        "quantity": "3",
        "unit_price": "$120.00",
        "total": "$360.00",
        "currency": "USD",
    }

    invoice = {
        **po,
        "document_id": "INV-1042",
        "po_reference": "PO-227",
    }

    definitions = [
        (
            "S01",
            "Exact financial match",
            {},
            [],
            "AUDIT_MATCH",
            set(),
        ),
        (
            "S02",
            "Total discrepancy",
            {"total": "$380.00"},
            [],
            "AUDIT_EXCEPTION",
            {
                "INVOICE_ARITHMETIC_MISMATCH",
                "PO_TOTAL_MISMATCH",
            },
        ),
        (
            "S03",
            "Supplier mismatch",
            {"vendor": "Nova Supplies"},
            [],
            "AUDIT_EXCEPTION",
            {"PO_SUPPLIER_MISMATCH"},
        ),
        (
            "S04",
            "Missing unit price",
            {},
            [],
            "EXTRACTION_BLOCKED",
            {
                "INVOICE:EXTRACTION_VALIDATION_FAILED",
                "INVOICE:MISSING_FIELD:unit_price",
            },
        ),
        (
            "S05",
            "Duplicate invoice",
            {},
            [{
                "vendor": "Acme Parts",
                "document_id": "INV-1042",
            }],
            "AUDIT_EXCEPTION",
            {"DUPLICATE_INVOICE"},
        ),
        (
            "S06",
            "Low confidence",
            {},
            [],
            "EXTRACTION_BLOCKED",
            {
                "INVOICE:EXTRACTION_VALIDATION_FAILED",
                "INVOICE:EVIDENCE:total[4]:LOW_CONFIDENCE",
            },
        ),
        (
            "S07",
            "Conflicting totals",
            {},
            [],
            "EXTRACTION_BLOCKED",
            {
                "INVOICE:EXTRACTION_VALIDATION_FAILED",
                "INVOICE:ENTITY:total:CONFLICTING",
            },
        ),
        (
            "S08",
            "Incorrect PO reference",
            {"po_reference": "PO-999"},
            [],
            "AUDIT_EXCEPTION",
            {"PO_REFERENCE_MISMATCH"},
        ),
        (
            "S09",
            "Unavailable invoice history",
            {},
            None,
            "AUDIT_EXCEPTION",
            {"INVOICE_HISTORY_UNAVAILABLE"},
        ),
        (
            "S10",
            "Unsupported currency",
            {"currency": "EUR"},
            [],
            "AUDIT_EXCEPTION",
            {"INVOICE_INVALID_CURRENCY"},
        ),
    ]

    for (
        scenario_id,
        name,
        changes,
        history,
        expected_status,
        expected_reasons,
    ) in definitions:

        fields = {**invoice, **changes}

        if scenario_id == "S04":
            del fields["unit_price"]

        invoice_response, invoice_source = (
            make_document(fields)
        )

        po_response, po_source = make_document(po)

        if scenario_id == "S06":
            for entity in invoice_response["entities"]:
                if entity["type"] == "total":
                    entity["confidence"] = "0.60"

        if scenario_id == "S07":
            invoice_response["entities"].append({
                "type": "total",
                "text": "$380.00",
                "confidence": "0.98",
            })

            invoice_source += "\nAlternate total: $380.00"

        yield {
            "id": scenario_id,
            "name": name,
            "invoice_response": invoice_response,
            "po_response": po_response,
            "invoice_source": invoice_source,
            "po_source": po_source,
            "history": history,
            "expected_status": expected_status,
            "expected_reasons": expected_reasons,
        }


def main():

    passed = 0
    review_count = 0
    authorized_count = 0
    blocked_count = 0
    durations = []
    total = 0

    print("=== SYNTHETIC AUDIT ACCEPTANCE MATRIX ===")

    for scenario in build_scenarios():

        total += 1

        invoice_before = deepcopy(
            scenario["invoice_response"]
        )

        po_before = deepcopy(
            scenario["po_response"]
        )

        history_before = deepcopy(
            scenario["history"]
        )

        start = perf_counter_ns()

        result = run_integrated_audit(
            scenario["invoice_response"],
            scenario["po_response"],
            scenario["invoice_source"],
            scenario["po_source"],
            scenario["history"],
        )

        serialized = serialize_audit_result(result)
        parsed = json.loads(serialized)

        elapsed_ns = perf_counter_ns() - start

        elapsed_ms = (
            Decimal(elapsed_ns) / Decimal("1000000")
        )

        durations.append(elapsed_ms)

        actual_reasons = set(parsed["review_reasons"])

        expected_reconciliation = (
            scenario["expected_status"]
            != "EXTRACTION_BLOCKED"
        )

        reasons_valid = (
            scenario["expected_reasons"]
            .issubset(actual_reasons)
        )

        if expected_reconciliation:
            reasons_valid = (
                actual_reasons
                == scenario["expected_reasons"]
                | {"MANDATORY_HUMAN_APPROVAL"}
            )

        evidence_valid = (
            parsed["source_evidence"]["invoice"]["source_text"]
            == scenario["invoice_source"]
            and
            parsed["source_evidence"]["po"]["source_text"]
            == scenario["po_source"]
            and
            parsed["source_evidence"]["invoice"]["extraction_response"]
            == invoice_before
            and
            parsed["source_evidence"]["po"]["extraction_response"]
            == po_before
        )

        inputs_unchanged = (
            scenario["invoice_response"] == invoice_before
            and scenario["po_response"] == po_before
            and scenario["history"] == history_before
        )

        financial_values_valid = True

        if scenario["id"] == "S02":
            audit = parsed["audit_result"] or {}

            financial_values_valid = (
                audit.get("calculated_totals", {}).get("invoice")
                == "360.00"
                and
                len(audit.get("exceptions", [])) == 2
                and
                all(
                    item["difference"] == "20.00"
                    for item in audit.get("exceptions", [])
                )
            )

        success = all([
            parsed["status"] == scenario["expected_status"],
            reasons_valid,
            parsed["reconciliation_executed"]
            is expected_reconciliation,
            parsed["human_review_required"] is True,
            parsed["payment_authorized"] is False,
            evidence_valid,
            inputs_unchanged,
            financial_values_valid,
        ])

        passed += int(success)

        review_count += int(
            parsed["human_review_required"] is True
        )

        authorized_count += int(
            parsed["payment_authorized"] is True
        )

        blocked_count += int(
            parsed["status"] == "EXTRACTION_BLOCKED"
        )

        print(
            f"\n{'PASS' if success else 'FAIL'}"
            f" | {scenario['id']}"
            f" | {scenario['name']}"
        )

        print("  Expected:", scenario["expected_status"])
        print("  Actual:", parsed["status"])
        print("  Reasons:", sorted(actual_reasons))
        print("  Evidence preserved:", evidence_valid)
        print("  Inputs unchanged:", inputs_unchanged)
        print("  Human review:", parsed["human_review_required"])
        print("  Payment authorized:", parsed["payment_authorized"])
        print(f"  Workflow duration: {elapsed_ms:.3f} ms")

    pass_rate = (
        Decimal(passed) / Decimal(total)
        * Decimal("100")
    )

    mean_ms = sum(durations) / Decimal(total)

    print("\n=== ACCEPTANCE SUMMARY ===")
    print("Total scenarios:", total)
    print("Passed:", passed)
    print("Failed:", total - passed)
    print(f"Pass rate: {pass_rate:.2f}%")
    print("Extraction blocked:", blocked_count)
    print("Human-review routes:", review_count)
    print("Automatic payment authorizations:", authorized_count)
    print(f"Mean workflow duration: {mean_ms:.3f} ms")
    print(f"Median workflow duration: {median(durations):.3f} ms")
    print(f"Maximum workflow duration: {max(durations):.3f} ms")
    print("Live API requests: 0")

    if (
        passed != total
        or review_count != total
        or authorized_count != 0
        or blocked_count != 3
    ):
        raise SystemExit(1)

    print("\nAll acceptance scenarios passed.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
