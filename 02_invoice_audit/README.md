# Project 02 - AI Invoice Audit

Part of the AICONIC ScaleDown AI Build Cast series.

## Project Status

Early-stage development.

Day 01: Environment verification, project initialization,
synthetic dataset preparation and preliminary documentation.

API integration, reconciliation logic, automated tests,
dashboard development and performance evaluation are pending.

## Business Problem

Accounts Payable teams must verify supplier invoices against
purchase orders before processing payments.

Manual verification can be time-consuming and susceptible to
errors, duplicate invoices and inconsistent financial values.

This project explores AI-assisted document extraction combined
with deterministic financial reconciliation and human review.

## Project Objective

Build an AI-assisted invoice auditing application that extracts
structured information from fictional purchase orders and invoices,
identifies discrepancies and generates actionable exception reports.

The application does not authorize payments or make autonomous
financial decisions.

## Planned Architecture

1. Synthetic purchase order and invoice documents.
2. ScaleDown Extract API.
3. JSON response parsing and schema validation.
4. Missing-field validation and multiple-entity resolution.
5. Decimal-based financial normalization and reconciliation.
6. Deterministic discrepancy and duplicate detection.
7. Mandatory human review for exceptions and uncertainty.
8. Streamlit dashboard with source evidence and audit results.

## Technology Stack

- Python 3.13.3
- ScaleDown Extract API
- Requests
- python-dotenv
- Python Decimal
- JSON and jsonschema
- pandas
- Streamlit
- unittest
- Git and GitHub

## Initial Synthetic Dataset

| Field | Purchase Order | Invoice |
|---|---|---|
| Document ID | PO-227 | INV-1042 |
| Vendor | Acme Parts | Acme Parts |
| Product | Scanners | Scanners |
| Quantity | 3 | 3 |
| Unit price | $120.00 | $120.00 |
| Stated total | $360.00 | $380.00 |
| Currency | USD | USD |

### Expected Ground Truth

- Recomputed total: $360.00
- Purchase order total: $360.00
- Invoice stated total: $380.00
- Invoice discrepancy: +$20.00
- Expected outcome: Human review required

These values are manually established expectations,
not measured application results.

## Project Structure

    02_invoice_audit/
    |-- data/
    |   |-- 02_po.txt
    |   |-- 02_invoice.txt
    |-- tests/
    |-- README.md
    |-- INCIDENT_LOG.md

The tests directory is reserved for future implementation.
Git does not track empty directories.

The project will reuse the repository-level sd_client.py
and existing virtual environment.

## Engineering Guardrails

- Use synthetic and fictional data only.
- Keep API credentials in the ignored .env file.
- Never commit credentials or generated sensitive output.
- Use Decimal instead of float for financial calculations.
- Validate JSON response structures.
- Preserve original source values and evidence.
- Do not silently resolve ambiguous extracted entities.
- Require human review for discrepancies, missing information,
  uncertainty and processing failures.
- Never authorize payments automatically.
- Never claim untested performance or financial savings.

## Evaluation Strategy

Functional validation:
Verify parsing, normalization, calculations and business rules.

AI performance evaluation:
Measure field-level extraction accuracy against independently
prepared ground truth.

Business validation:
Measure exception detection, missed discrepancies,
false positives and mandatory human-review behavior.

Planned scenarios include:

- Exact match
- Incorrect invoice total
- Supplier mismatch
- Missing unit price
- Duplicate invoice number
- Multiple or conflicting entities
- Rounding differences
- Malformed API responses

## Development Roadmap

- [x] Review Project 02 technical playbook
- [x] Verify existing Python environment
- [x] Inspect Git repository and credential exclusions
- [x] Initialize project directories
- [x] Prepare initial synthetic documents
- [ ] Verify documentation and final Day 01 files
- [ ] Validate reusable Extract API client
- [ ] Implement extraction schema and response parsing
- [ ] Implement deterministic reconciliation engine
- [ ] Implement mandatory human-review policies
- [ ] Develop automated tests
- [ ] Expand synthetic evaluation dataset
- [ ] Build Streamlit dashboard
- [ ] Conduct measured evaluation and document limitations

## Current Limitations

Only one synthetic transaction pair is currently available.

No live Extract API calls, automated financial reconciliation,
performance benchmarks or production validation have been
completed for Project 02.

The initial dataset is a development fixture and is not
representative of real-world invoice distributions.

## References

- ScaleDown AI Technical Video Playbook, Project 02, page 6.
- ScaleDown Extract documentation:
  https://docs.scaledown.ai/api-reference/extract

## Author

Nikhila

GitHub: https://github.com/morthanikhila
