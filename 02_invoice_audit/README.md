# Project 02 - AI Invoice Audit

Part of the **AICONIC ScaleDown AI Build Cast** series.

An AI-assisted financial document auditing application that combines schema-driven AI extraction, deterministic validation, financial reconciliation and mandatory human review.

---

## 1. Project Status

**Current milestone:** Day 02 - AI Extraction Foundation

**Last updated:** 19 December 2026

**Development status:** In progress

| Milestone | Status |
|---|---|
| Day 01 - Environment and project initialization | Completed |
| Day 02 - Extraction schema and implementation | Completed |
| Day 02 - Deterministic extraction validation | Completed |
| Day 02 - Offline automated testing | Completed |
| Day 02 - Live API acceptance testing | Completed |
| Day 02 - Engineering quality inspection | Completed |
| Day 02 - Documentation and Git closure | In progress |
| Day 03 - Financial reconciliation | Planned |
| Expanded synthetic evaluation | Planned |
| Streamlit dashboard | Planned |

### Engineering Highlights

| Metric | Observed Result |
|---|---:|
| Offline automated tests passed | 67/67 |
| Offline test pass rate | 100% |
| Successful live extraction tests | 2/2 |
| Correctly extracted fields | 13/13 |
| Manually evaluated field accuracy | 100% |
| Mean model-reported confidence | 99.9846% |
| Mean observed extraction workflow duration | 9.844 seconds |
| Live extraction validation issues | 0 |
| Repository quality inspection checks | 11/11 |
| Manually identified invoice discrepancy | USD 20.00 |
| Payments authorized | 0 |

Live evaluation is limited to two synthetic documents. These results do not establish general model accuracy or production performance.

---

## 2. Business Problem

Accounts Payable teams must verify supplier invoices against purchase orders before processing payments.

Manual verification can be time-consuming and susceptible to:

- Incorrect invoice totals.
- Duplicate invoices.
- Supplier mismatches.
- Missing financial information.
- Incorrect quantities and unit prices.
- Inconsistent currencies.
- Human data-entry errors.

This project explores AI-assisted document extraction combined with deterministic financial reconciliation and human review.

The intended business outcome is to support financial reviewers with structured information, traceable evidence and actionable exception reports.

Actual operational savings have not yet been measured.

---

## 3. Project Objective

Build an AI-assisted invoice auditing application that:

- Extracts structured information from fictional purchase orders and invoices.
- Validates AI-generated JSON responses.
- Detects missing, repeated and conflicting entities.
- Evaluates extraction confidence.
- Preserves original source values and evidence.
- Performs deterministic financial reconciliation.
- Identifies financial discrepancies and duplicate invoices.
- Generates actionable exception reports.
- Routes uncertain or high-risk findings to human reviewers.
- Presents audit results through a Streamlit dashboard.

The application does not authorize payments or make autonomous financial decisions.

---

## 4. System Architecture

### Processing Workflow

```text
Synthetic Purchase Order / Invoice
                 |
                 v
        Document Ingestion
                 |
                 v
         Extraction Schema
                 |
                 v
        ScaleDown Extract API
                 |
                 v
         JSON Response Parsing
                 |
                 v
     Response Structure Validation
                 |
                 v
      Mandatory Field Validation
                 |
                 v
       Multiple-Entity Validation
                 |
                 v
     Confidence and Evidence Checks
                 |
                 v
       Integrated Validation Gate
              /     \
             /       \
            v         v
   Human Review    Ready for
     Required     Reconciliation
                       |
                       v
              Financial Normalization
                  [Planned]
                       |
                       v
             Financial Reconciliation
                  [Planned]
                       |
                       v
              Discrepancy Detection
                  [Planned]
                       |
                       v
               Human Review Gate
                  [Planned]
                       |
                       v
              Streamlit Dashboard
                  [Planned]
```

### Architectural Principle

AI extraction and financial decision-making are separate responsibilities.

The AI extraction layer identifies what is stated in the source document.

The deterministic reconciliation layer will evaluate whether those extracted values satisfy financial business rules.

A successfully extracted invoice is not necessarily a financially valid invoice.

---

## 5. Technology Stack

| Technology | Purpose | Status |
|---|---|---|
| Python 3.13.3 | Core application development | In use |
| ScaleDown Extract API | AI-powered document extraction | In use |
| Requests | HTTP communication with API | In use |
| python-dotenv | Environment variable management | In use |
| JSON | Structured response representation | In use |
| jsonschema | Response structure validation | In use |
| Python Decimal | Confidence validation and financial arithmetic | Partially implemented |
| unittest | Automated testing | In use |
| unittest.mock | Offline API response simulation | In use |
| pathlib | File and directory management | In use |
| pandas | Structured audit data presentation | Planned |
| Streamlit | Interactive audit dashboard | Planned |
| Git | Version control | In use |
| GitHub | Remote repository management | In use |
| VS Code | Development environment | In use |
| PowerShell | Command-line execution | In use |

---

## 6. Synthetic Dataset

All project documents are fictional and intended exclusively for development and evaluation.

### Initial Transaction Pair

| Field | Purchase Order | Invoice |
|---|---|---|
| Document ID | PO-227 | INV-1042 |
| PO reference | Not applicable | PO-227 |
| Vendor | Acme Parts | Acme Parts |
| Product | Scanners | Scanners |
| Quantity | 3 | 3 |
| Unit price | $120.00 | $120.00 |
| Stated total | $360.00 | $380.00 |
| Currency | USD | USD |

### Expected Ground Truth

| Financial Attribute | Expected Value |
|---|---:|
| Quantity | 3 |
| Unit price | USD 120.00 |
| Recomputed total | USD 360.00 |
| Purchase order stated total | USD 360.00 |
| Invoice stated total | USD 380.00 |
| Invoice discrepancy | +USD 20.00 |
| Variance relative to PO | 5.56% |

**Expected financial audit outcome:** Human review required.

The invoice contains an intentionally incorrect stated total to evaluate discrepancy detection.

The initial ground truth was established manually before live extraction testing.

The product description is retained in the synthetic dataset but is not currently part of the required extraction schema.

---

## 7. Project Structure

```text
02_invoice_audit/
|
|-- data/
|   |-- 02_po.txt
|   |-- 02_invoice.txt
|
|-- tests/
|   |-- test_response_parsing.py
|   |-- test_mocked_extraction.py
|
|-- check_api_connection.py
|-- extraction_schema.py
|-- extractor.py
|-- response_validator.py
|-- field_validator.py
|-- entity_validator.py
|-- evidence_validator.py
|-- validation_pipeline.py
|-- run_live_extraction.py
|
|-- README.md
|-- INCIDENT_LOG.md
```

### File Inventory

| Category | Count |
|---|---:|
| Python application modules and scripts | 9 |
| Python test files | 2 |
| Synthetic data files | 2 |
| Documentation files | 2 |
| Total project files | 15 |

The project reuses the repository-level `sd_client.py` and existing Python virtual environment.

Generated Python cache files and environment credentials are excluded from version control.

---

## 8. Implemented Components

| Component | Engineering Responsibility |
|---|---|
| `extraction_schema.py` | Defines the required extraction fields for purchase orders and invoices |
| `extractor.py` | Reads source documents and orchestrates dependency-injected extraction |
| `response_validator.py` | Validates API response structure using JSON Schema |
| `field_validator.py` | Checks mandatory field completeness |
| `entity_validator.py` | Detects missing, repeated and conflicting entities |
| `evidence_validator.py` | Evaluates confidence and literal source evidence |
| `validation_pipeline.py` | Integrates validation controls and human-review decisions |
| `check_api_connection.py` | Verifies API authentication and available models |
| `run_live_extraction.py` | Executes controlled live extraction and reports diagnostics |
| `tests/test_response_parsing.py` | Tests shared-client JSON response parsing |
| `tests/test_mocked_extraction.py` | Tests mocked extraction workflows and failure scenarios |
| `INCIDENT_LOG.md` | Records engineering incidents, observations and resolutions |

The modular architecture follows separation of concerns, supporting independent testing, maintainability and future extension.

---

## 9. Extraction Schema

### Purchase Order Fields

| Field | Required | Description |
|---|---|---|
| vendor | Yes | Supplier or vendor name |
| document_id | Yes | Primary purchase order identifier |
| quantity | Yes | Stated quantity |
| unit_price | Yes | Original stated unit price |
| total | Yes | Original stated document total |
| currency | Yes | Stated currency |

### Invoice Fields

| Field | Required | Description |
|---|---|---|
| vendor | Yes | Supplier or vendor name |
| document_id | Yes | Primary invoice identifier |
| quantity | Yes | Stated quantity |
| unit_price | Yes | Original stated unit price |
| total | Yes | Original stated document total |
| currency | Yes | Stated currency |
| po_reference | Yes | Referenced purchase order identifier |

Purchase orders contain six required extraction fields.

Invoices contain seven required extraction fields.

All extracted field values are initially preserved as strings.

Financial values will be normalized using Decimal during the reconciliation stage.

The extraction layer must preserve the stated document total without calculating or silently correcting it.

---

## 10. Deterministic Extraction Validation

The validation pipeline implements four primary controls.

### 10.1 Response Structure Validation

Validates:

- Root response object.
- Presence of the entities list.
- Entity object structure.
- Required entity type and text attributes.
- Nonempty extracted text.
- Supported extracted text data type.

Malformed responses are routed to human review.

### 10.2 Mandatory Field Validation

Checks whether all required fields are present for the selected document type.

Missing required fields prevent the document from being marked ready for reconciliation.

### 10.3 Multiple-Entity Validation

| Entity Status | Meaning | Review Required |
|---|---|---|
| UNIQUE | Exactly one matching entity | No, if other checks pass |
| MISSING | No matching entity | Yes |
| REPEATED | Multiple matching entities with identical raw values | Yes |
| CONFLICTING | Multiple matching entities with different raw values | Yes |

All matching entities are inspected.

Ambiguous extracted values are not silently resolved.

Original entity text and metadata are preserved for investigation.

### 10.4 Confidence and Source Evidence Validation

The provisional minimum confidence threshold is:

```python
CONFIDENCE_THRESHOLD = Decimal("0.90")
```

Human review is required when:

- Confidence metadata is missing.
- Confidence is invalid.
- Confidence falls below the threshold.
- Extracted text cannot be located literally in the source.
- The source document is empty.
- No entities are returned.

Confidence scores are validated for finite values within the range of zero to one.

The confidence threshold has not yet been statistically calibrated.

Literal source matching does not independently establish semantic correctness or exact source-offset alignment.

---

## 11. Human-Review Policy

The extraction pipeline supports two principal statuses.

| Status | Meaning |
|---|---|
| READY_FOR_RECONCILIATION | Implemented extraction validation controls passed |
| HUMAN_REVIEW_REQUIRED | Extraction validation failed or uncertainty was detected |

The controlled live runner also reports human review when supported provider or document-processing exceptions occur.

The system does not authorize payments.

```text
payment_authorized = False
```

Financial reconciliation will introduce additional review conditions, including supplier mismatches, incorrect totals, currency mismatches and duplicate invoices.

Passing extraction validation does not constitute financial approval.

---

## 12. Day 01 - Project Initialization

**Date:** 14 December 2026

### Objective

Establish the development environment, synthetic dataset and initial project documentation.

### Completed Activities

- Reviewed the Project 02 technical playbook.
- Verified the existing Python environment.
- Reused the repository-level virtual environment.
- Verified Git repository and credential exclusions.
- Created the Project 02 directory structure.
- Prepared synthetic purchase order and invoice documents.
- Established expected financial ground truth.
- Created initial README documentation.
- Created the engineering incident log.
- Preserved the completed Project 01 implementation.

### Deliverables

| Deliverable | Status |
|---|---|
| Synthetic purchase order | Completed |
| Synthetic invoice | Completed |
| Initial README | Completed |
| Incident log | Completed |

Day 01 established the initial development foundation.

---

## 13. Day 02 - AI Extraction Foundation

**Date:** 19 December 2026

### Objective

Implement and validate a reliable AI extraction foundation before introducing financial reconciliation.

### Completed Activities

- Inspected the reusable ScaleDown API client.
- Verified shared-client Python syntax.
- Designed document-specific extraction schemas.
- Implemented source document ingestion.
- Introduced dependency-injected extraction orchestration.
- Implemented JSON Schema validation.
- Implemented mandatory field validation.
- Implemented multiple-entity validation.
- Implemented confidence and source evidence checks.
- Integrated deterministic validation controls.
- Implemented offline response parsing tests.
- Implemented mocked extraction integration tests.
- Verified live API connectivity and authentication.
- Executed controlled live purchase order extraction.
- Executed controlled live invoice extraction.
- Compared actual extracted values against synthetic ground truth.
- Performed repository quality inspection.

Documentation and final regression testing are complete. Git closure remains in progress.

---

## 14. Offline Automated Testing

### Test Results

| Test Suite | Cases | Passed | Failed |
|---|---:|---:|---:|
| Response structure validation | 10 | 10 | 0 |
| Mandatory field validation | 6 | 6 | 0 |
| Multiple-entity validation | 7 | 7 | 0 |
| Confidence and evidence validation | 14 | 14 | 0 |
| Shared-client JSON parsing | 12 | 12 | 0 |
| Integrated validation pipeline | 10 | 10 | 0 |
| Mocked extraction integration | 8 | 8 | 0 |
| **Total** | **67** | **67** | **0** |

**Reported offline test pass rate:** 100%.

These results were collected across the individual development checkpoints. Final consolidated regression execution passed: 67/67 cases.

### Tested Failure Scenarios

- Missing entities list.
- Invalid entities container.
- Invalid entity object.
- Missing extracted text.
- Numeric extracted text.
- Whitespace-only extracted text.
- Invalid root response.
- Malformed JSON.
- Missing completion choices.
- Empty completion choices.
- Truncated model output.
- Missing mandatory fields.
- Repeated matching entities.
- Conflicting matching entities.
- Missing confidence metadata.
- Invalid confidence metadata.
- Low-confidence extraction.
- Unsupported confidence values.
- Extracted text absent from the source.
- Empty extraction results.
- Simulated provider failures.

Offline testing uses synthetic fixtures and mocked provider responses without consuming live API credits.

The reported pass rate describes the implemented test cases, not complete software coverage or general AI accuracy.

---

## 15. API Connectivity and Authentication

### Verified API Host

```text
https://api.scaledown.ai
```

### API Endpoints Used

| Method | Endpoint | Purpose |
|---|---|---|
| GET | /v1/models | Authentication and model discovery |
| POST | /v1/chat/completions | AI document extraction |

### Connectivity Diagnostics

| Request | HTTP Status | Observed Outcome |
|---|---:|---|
| Unauthenticated HEAD | 403 | HTTPS response received |
| Unauthenticated GET | 401 | API key header requirement confirmed |
| Authenticated GET | 200 | Authentication successful |

### Model Discovery

| Metric | Result |
|---|---|
| Environment file | Found |
| API credential | Configured |
| Authenticated request | Passed |
| Response JSON | Valid |
| Available model count | 11 |
| Extract model available | True |
| Extract-1 model available | True |
| Credentials printed | No |

### Shared Client Compatibility

The existing repository-level `sd_client.py` uses a different base URL from the host verified during Project 02 testing.

To preserve Project 01 compatibility, Project 02 uses a temporary process-local host override during controlled live extraction.

The original base URL is restored after execution.

The shared client source remains unchanged.

This approach is intended for controlled single-process diagnostics and is not designed for concurrent production execution.

---

## 16. Live Extraction Acceptance Testing

Two controlled live extraction requests were successfully completed using the ScaleDown Extract model.

### Purchase Order Extraction

| Field | Expected Value | Actual Value | Result |
|---|---|---|---|
| Vendor | Acme Parts | Acme Parts | PASS |
| Document ID | PO-227 | PO-227 | PASS |
| Quantity | 3 | 3 | PASS |
| Unit price | $120.00 | $120.00 | PASS |
| Total | $360.00 | $360.00 | PASS |
| Currency | USD | USD | PASS |

### Invoice Extraction

| Field | Expected Value | Actual Value | Result |
|---|---|---|---|
| Vendor | Acme Parts | Acme Parts | PASS |
| Document ID | INV-1042 | INV-1042 | PASS |
| Quantity | 3 | 3 | PASS |
| Unit price | $120.00 | $120.00 | PASS |
| Total | $380.00 | $380.00 | PASS |
| Currency | USD | USD | PASS |
| PO reference | PO-227 | PO-227 | PASS |

### Combined Evaluation

| Metric | Purchase Order | Invoice | Combined |
|---|---:|---:|---:|
| Documents processed | 1 | 1 | 2 |
| Expected fields | 6 | 7 | 13 |
| Correct fields | 6 | 7 | 13 |
| Field-level accuracy | 100% | 100% | 100% |
| Mean reported confidence | 99.9833% | 99.9857% | 99.9846% |
| Missing required fields | 0 | 0 | 0 |
| Conflicting required fields | 0 | 0 | 0 |
| Low-confidence entities | 0 | 0 | 0 |
| Validation issues | 0 | 0 | 0 |
| Workflow duration | 10.978 s | 8.710 s | 19.688 s |

### Field-Level Accuracy

```text
Field accuracy = Correct fields / Expected fields x 100

Field accuracy = 13 / 13 x 100

Field accuracy = 100%
```

Accuracy was manually evaluated against independently prepared synthetic ground truth.

The current live runner does not automatically calculate ground-truth accuracy.

### Observed Workflow Duration

```text
Purchase order: 10.978 seconds
Invoice:         8.710 seconds

Total:          19.688 seconds
Mean:            9.844 seconds
```

Workflow duration includes local processing, network communication and response parsing.

These are two observed executions, not isolated inference latency measurements or statistically established performance benchmarks.

### Validation Outcome

| Control | Purchase Order | Invoice |
|---|---|---|
| Response structure | PASS | PASS |
| Required field completeness | PASS | PASS |
| Entity uniqueness | PASS | PASS |
| Confidence and evidence | PASS | PASS |
| Extraction review required | False | False |
| Extraction status | READY_FOR_RECONCILIATION | READY_FOR_RECONCILIATION |
| Payment authorized | False | False |

Model-reported confidence is not equivalent to independently measured extraction accuracy.

---

## 17. Source Evidence and Explainability

The live extraction responses included source offsets for all thirteen extracted entities.

### Purchase Order Evidence

| Field | Confidence | Start Offset | End Offset |
|---|---:|---:|---:|
| vendor | 0.999 | 95 | 105 |
| document_id | 1.0 | 80 | 86 |
| quantity | 1.0 | 134 | 135 |
| unit_price | 1.0 | 148 | 155 |
| total | 1.0 | 163 | 170 |
| currency | 1.0 | 181 | 184 |

### Invoice Evidence

| Field | Confidence | Start Offset | End Offset |
|---|---:|---:|---:|
| vendor | 0.999 | 116 | 126 |
| document_id | 1.0 | 66 | 74 |
| quantity | 1.0 | 155 | 156 |
| unit_price | 1.0 | 169 | 176 |
| total | 1.0 | 184 | 191 |
| currency | 1.0 | 202 | 205 |
| po_reference | 1.0 | 101 | 107 |

Source offsets support traceability between extracted information and source documents.

The current implementation preserves returned entity metadata and performs literal source-text validation.

Exact source-offset alignment has not yet been independently verified.

---

## 18. Preliminary Financial Audit

The live extraction layer correctly preserved the intentionally incorrect invoice total.

### Manual Reconciliation

| Audit Control | Purchase Order | Invoice | Finding |
|---|---|---|---|
| Supplier | Acme Parts | Acme Parts | Match |
| PO identifier/reference | PO-227 | PO-227 | Match |
| Quantity | 3 | 3 | Match |
| Unit price | $120.00 | $120.00 | Match |
| Currency | USD | USD | Match |
| Stated total | $360.00 | $380.00 | Mismatch |
| Recomputed total | $360.00 | $360.00 | Invoice arithmetic mismatch |

### Financial Discrepancy

```text
Expected total = Quantity x Unit price

Expected total = 3 x 120.00

Expected total = USD 360.00

Discrepancy = Invoice total - Expected total

Discrepancy = 380.00 - 360.00

Discrepancy = USD 20.00
```

### Variance Percentage

```text
Variance = Discrepancy / PO total x 100

Variance = 20.00 / 360.00 x 100

Variance = 5.56% (rounded)
```

### Planned Decimal Implementation

```python
from decimal import Decimal

quantity = Decimal("3")
unit_price = Decimal("120.00")
invoice_total = Decimal("380.00")

expected_total = quantity * unit_price
discrepancy = invoice_total - expected_total

print(expected_total)
print(discrepancy)
```

Expected output:

```text
360.00
20.00
```

This example describes the planned financial arithmetic and is not yet part of the implemented reconciliation engine.

### Financial Finding

- Discrepancy amount: USD 20.00.
- Discrepancy direction: Invoice exceeds expected total.
- Variance relative to purchase order: 5.56%.
- Expected financial outcome: Human review required.
- Automatic payment authorization: Prohibited.

The purchase order total mismatch and invoice arithmetic mismatch describe the same USD 20.00 discrepancy.

They must not be double-counted as USD 40.00.

The financial finding was established through manual comparison of actual extracted values.

Automated financial reconciliation remains pending.

---

## 19. Installation and Environment Setup

### Prerequisites

- Python 3.13.3 or a compatible Python environment.
- Git.
- VS Code or another suitable code editor.
- ScaleDown API credentials for live testing.

The current project reuses the existing repository-level virtual environment.

### Required Packages

```powershell
python -m pip install requests python-dotenv jsonschema
```

### Planned Dashboard Dependencies

```powershell
python -m pip install pandas streamlit
```

These dependencies are already available in the current development environment.

### Environment Configuration

Configure the API credential in the repository-root `.env` file.

```dotenv
SCALEDOWN_API_KEY=YOUR_API_KEY_HERE
```

Never commit the actual API key.

The `.env` file must remain excluded from version control.

---

## 20. Execution Instructions

Execute the following commands from the repository root using PowerShell.

### Verify Python Environment

```powershell
.\.venv\Scripts\python.exe --version
```

### Inspect Extraction Schemas

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\extraction_schema.py
```

### Run Offline Extraction Orchestration

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\extractor.py
```

### Run Response Structure Tests

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\response_validator.py
```

### Run Mandatory Field Tests

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\field_validator.py
```

### Run Multiple-Entity Tests

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\entity_validator.py
```

### Run Confidence and Evidence Tests

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\evidence_validator.py
```

### Run Integrated Validation Tests

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\validation_pipeline.py
```

### Run Shared-Client Response Parsing Tests

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\tests\test_response_parsing.py
```

### Run Mocked Extraction Integration Tests

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\tests\test_mocked_extraction.py
```

### Verify API Authentication

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\check_api_connection.py
```

### Execute Live Purchase Order Extraction

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\run_live_extraction.py po
```

### Execute Live Invoice Extraction

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\run_live_extraction.py invoice
```

The live extraction runner requires explicit document selection.

Supported arguments:

- `po`
- `invoice`

Live API requests may consume API credits.

Routine regression testing should use offline tests rather than repeatedly executing live requests.

---

## 21. Engineering Quality Inspection

### Verified Results

| Quality Control | Result |
|---|---|
| Python syntax compilation | Passed |
| Compilation exit code | 0 |
| Git branch inspection | Passed |
| Working-tree inspection | Passed |
| Existing tracked file inspection | Passed |
| Project 01 baseline protection | Passed |
| Shared client protection | Passed |
| Environment file exclusion | Passed |
| Virtual environment exclusion | Passed |
| Tracked environment file inspection | Passed |
| Python cache exclusion and inventory inspection | Passed |

**Recorded quality inspection result:** 11/11 checks passed, grouped for reporting.

These checks were performed before final documentation changes.

Final regression testing and configured secret-content scanning passed.

### Compilation Command

```powershell
.\.venv\Scripts\python.exe -m compileall -q .\02_invoice_audit
```

### Protected Baseline Verification

```powershell
git diff --name-status 208d11e -- 01_email_router/ sd_client.py
```

No differences were reported during Day 02 inspection.

### Environment Exclusion Verification

```powershell
git check-ignore .env .venv/
```

### Tracked Environment File Verification

```powershell
git ls-files -- .env .venv/
```

No tracked environment files were reported.

### Python Cache Exclusion Verification

```powershell
git check-ignore 02_invoice_audit/__pycache__/ 02_invoice_audit/tests/__pycache__/
```

Both Python cache directories were confirmed as ignored.

---

## 22. Engineering Guardrails

### Data Protection

- Use synthetic and fictional data only.
- Never process real customer financial records during development.
- Keep API credentials in the ignored `.env` file.
- Never commit credentials or generated sensitive output.
- Avoid printing API keys in diagnostic output.
- Disable automatic HTTP redirects for controlled API requests.
- Do not bypass HTTPS certificate verification.

### AI Reliability

- Validate JSON response structures.
- Preserve original source values and entity metadata.
- Inspect all matching entities.
- Do not silently resolve ambiguous values.
- Route missing, repeated or conflicting required entities to human review.
- Route low-confidence or invalid-confidence results to human review.
- Preserve the stated document total without correction.
- Independently evaluate extraction accuracy against ground truth.

### Financial Safety

- Use Decimal instead of float for financial calculations.
- Separate AI extraction from financial reconciliation.
- Require human review for discrepancies and uncertainty.
- Prevent discrepancy double-counting.
- Never authorize payments automatically.
- Never treat model confidence as financial approval.

### Engineering Quality

- Perform offline testing before live API requests.
- Preserve existing project implementations.
- Record actual test results.
- Document known limitations and failure scenarios.
- Avoid unsupported performance, accuracy or financial savings claims.
- Use selective Git staging and normal Git pushes.
- Verify credential exclusions before repository closure.

---

## 23. Evaluation Strategy

### Functional Validation

Evaluate:

- JSON parsing.
- Response structure.
- Required field completeness.
- Multiple-entity handling.
- Confidence validation.
- Source evidence checks.
- Financial normalization.
- Deterministic calculations.
- Business rule execution.

### AI Performance Evaluation

Evaluate:

- Field-level extraction accuracy.
- Missing-field rate.
- Conflicting entity rate.
- Reported confidence.
- Observed workflow duration.
- Provider response failures.

### Business Validation

Evaluate:

- Financial discrepancy detection.
- Missed discrepancies.
- False positives.
- Duplicate invoice detection.
- Human-review routing.
- Financial exception classification.

### Synthetic Evaluation Scenarios

| Scenario | Current Status |
|---|---|
| Exact financial match | Planned |
| Incorrect invoice total | Live extraction verified; automated reconciliation pending |
| Supplier mismatch | Planned |
| Missing unit price | Offline extraction validation tested |
| Duplicate invoice number | Planned |
| Multiple or conflicting entities | Offline validation tested |
| Repeated identical entities | Offline validation tested |
| Low-confidence extraction | Offline validation tested |
| Missing confidence metadata | Offline validation tested |
| Invalid source evidence | Offline validation tested |
| Rounding differences | Planned |
| Malformed API responses | Offline parsing tested |
| Empty extraction response | Offline validation tested |
| Provider failure | Mocked failure handling tested |

The dataset will be expanded before broader performance and business validation claims are made.

---

## 24. Engineering Decisions

| Decision | Rationale |
|---|---|
| Reuse existing virtual environment | Avoid unnecessary environment duplication |
| Preserve Project 01 and shared client | Prevent unintended regressions |
| Use document-specific schemas | Distinguish purchase orders from invoices |
| Preserve extracted values as strings | Avoid premature financial normalization |
| Use dependency injection | Enable offline and live extraction workflows |
| Use JSON Schema validation | Establish a deterministic response contract |
| Inspect all matching entities | Prevent silent ambiguity resolution |
| Use a provisional 0.90 confidence threshold | Establish conservative review routing |
| Preserve source evidence | Support traceability and investigation |
| Separate extraction and reconciliation | Keep AI interpretation independent from financial rules |
| Use mocked API responses | Reduce live API dependency during testing |
| Verify authentication before inference | Isolate connectivity and credential failures |
| Use a temporary API host override | Preserve existing shared-client source |
| Require explicit document selection | Reduce accidental live API execution |
| Use Decimal for financial arithmetic | Avoid binary floating-point currency errors |
| Prohibit automatic payment authorization | Maintain human oversight |
| Report measured results only | Maintain evaluation integrity |

---

## 25. Development Roadmap

### Day 01 - Foundation

- [x] Review Project 02 technical playbook.
- [x] Verify existing Python environment.
- [x] Inspect Git repository and credential exclusions.
- [x] Initialize project directories.
- [x] Prepare initial synthetic documents.
- [x] Establish financial ground truth.
- [x] Create initial README and incident log.

### Day 02 - AI Extraction

- [x] Validate reusable Extract API client.
- [x] Implement document-specific extraction schemas.
- [x] Implement document ingestion.
- [x] Implement extraction orchestration.
- [x] Validate JSON response parsing.
- [x] Implement response structure validation.
- [x] Implement mandatory field validation.
- [x] Implement multiple-entity validation.
- [x] Implement confidence validation.
- [x] Implement source evidence validation.
- [x] Implement extraction human-review policies.
- [x] Implement integrated validation pipeline.
- [x] Develop offline automated tests.
- [x] Develop mocked extraction integration tests.
- [x] Verify API connectivity and authentication.
- [x] Execute live purchase order extraction.
- [x] Execute live invoice extraction.
- [x] Evaluate extracted fields against ground truth.
- [x] Perform initial engineering quality inspection.
- [x] Complete final documentation verification.
- [x] Update incident log.
- [x] Execute final consolidated regression tests.
- [x] Perform secret-content scanning.
- [ ] Commit and push Day 02 changes.
- [ ] Verify remote repository synchronization.

### Day 03 - Financial Reconciliation

- [ ] Implement Decimal-based monetary normalization.
- [ ] Validate purchase order references.
- [ ] Implement supplier matching.
- [ ] Validate quantities and unit prices.
- [ ] Validate currencies.
- [ ] Recompute invoice totals.
- [ ] Detect financial discrepancies.
- [ ] Prevent discrepancy double-counting.
- [ ] Implement duplicate invoice detection.
- [ ] Implement mandatory financial human-review policies.
- [ ] Develop financial reconciliation tests.

### Future Development

- [ ] Expand synthetic evaluation dataset.
- [ ] Automate ground-truth accuracy evaluation.
- [ ] Implement exact source-offset validation.
- [ ] Calibrate confidence thresholds.
- [ ] Build Streamlit dashboard.
- [ ] Present source evidence and audit findings.
- [ ] Generate structured exception reports.
- [ ] Conduct broader measured evaluation.
- [ ] Document API cost and operational limitations.
- [ ] Prepare portfolio demonstration.

---

## 26. Current Limitations

- Only one synthetic transaction pair is currently available.
- Live extraction evaluation covers two synthetic documents.
- The observed 100% field accuracy does not establish general model accuracy.
- The 67 offline test results do not establish complete code coverage.
- Confidence thresholds have not been statistically calibrated.
- Literal source matching does not establish semantic correctness.
- Exact source-offset alignment has not been validated.
- Unexpected entity types do not yet have a dedicated validation policy.
- Ground-truth accuracy evaluation is currently manual.
- Financial value normalization is not yet implemented.
- Automated financial reconciliation is not yet implemented.
- Duplicate invoice detection is not yet implemented.
- The Streamlit dashboard is not yet implemented.
- API costs have not been measured.
- The temporary process-local API host override is not designed for concurrent production execution.
- Provider failures are handled by the controlled diagnostic runner; broader application-level recovery remains pending.
- Production readiness has not been established.
- Final Day 02 regression and configured secret scanning passed. Staged-content verification and Git closure remain pending.

The initial synthetic dataset is a development fixture and is not representative of real-world invoice distributions.

---

## 27. Business Value and Engineering Outcomes

| Context | Engineering Action | Observed or Intended Impact |
|---|---|---|
| Unstructured financial documents | Implemented schema-driven extraction | Structured financial fields available |
| Uncertain AI-generated responses | Implemented deterministic validation | Controlled extraction readiness |
| Ambiguous extracted entities | Inspected all matching entities | Reduced silent ambiguity resolution |
| Potential extraction errors | Compared against synthetic ground truth | 13/13 correct fields in controlled evaluation |
| Financial inconsistency | Preserved original invoice total | USD 20.00 discrepancy identified manually |
| Credential exposure risk | Verified environment exclusions | Reduced accidental credential exposure risk |
| Existing project regression risk | Preserved shared client and Project 01 | No protected-path differences detected |
| Financial authorization risk | Explicitly prohibited payment authorization | Human oversight maintained |

Operational efficiency, financial savings and production-scale performance remain unmeasured.

---

## 28. Portfolio Achievement

Developed and validated an AI-powered financial document extraction foundation using Python and ScaleDown Extract, achieving 67 reported passing offline test cases and 13/13 correct field extractions across two synthetic financial documents.

Implemented deterministic response validation, mandatory field checks, multiple-entity detection, confidence validation, source evidence preservation and explicit human-review controls.

Manually identified a USD 20.00 discrepancy between the extracted purchase order and invoice totals while maintaining separation between AI extraction and financial authorization.

---

## 29. Engineering Incident Management

Engineering incidents, observations, root causes, resolutions and preventive actions are documented in:

[INCIDENT_LOG.md](INCIDENT_LOG.md)

The incident log supports engineering traceability, continuous improvement and transparent reporting of development challenges.

---

## 30. References

- ScaleDown AI Technical Video Playbook, Project 02, page 6.
- ScaleDown Extract documentation: https://docs.scaledown.ai/api-reference/extract
- Python documentation: https://docs.python.org/3/
- JSON Schema documentation: https://json-schema.org/
- Streamlit documentation: https://docs.streamlit.io/

---

## 31. Author

**Nikhila**

AICONIC - ScaleDown AI Build Cast

GitHub: https://github.com/morthanikhila

Project repository: https://github.com/morthanikhila/scaledown-video-lab

---

**Project principle:** AI extracts information. Deterministic logic evaluates financial correctness. Humans retain financial decision authority.

---

## Day 02 - Final Quality Gate Results

Date: 2026-12-19

| Quality Control | Actual Result |
|---|---|
| Module-level regression cases | 47/47 passed |
| Unittest regression cases | 20/20 passed |
| Total offline regression cases | 67/67 passed |
| Regression failures | 0 |
| Unittest execution duration | 0.017 seconds |
| Python test exit codes | All 0 |
| Live API requests during regression | 0 |
| Project files scanned for configured credentials | 15 |
| Configured credential matches | 0 |
| Security scan file read errors | 0 |
| Security scan exit code | 0 |
| Credentials printed | No |
| Payments authorized | 0 |

Final offline regression and configured secret-content scanning passed.

The credential scan performs exact-match comparisons against
configured ScaleDown credentials. It is not a comprehensive
security audit or historical secret scan.

Staged-content verification, Git commit, push and remote
synchronization verification remain pending.



---

## Day 03 - Deterministic Financial Reconciliation

### Implementation Status

**Status: Implemented and verified through offline acceptance testing.**

Day 03 extends the validated AI extraction foundation
established during Day 02 with deterministic financial
reconciliation, business validation controls, source
evidence preservation, and mandatory human-review routing.

This section supersedes earlier roadmap statements
that describe deterministic financial reconciliation
as planned implementation.

The system does not authorize or execute payments.

### Context

AI extraction can identify financial information from
documents, but extracted values must not be treated
as financially correct without independent validation.

An invoice may contain valid, accurately extracted
information while still containing an arithmetic error,
supplier mismatch, incorrect purchase order reference,
or duplicate invoice identifier.

### Action

Implemented a deterministic audit layer that separates
AI-assisted extraction from financial decision logic.

The implementation uses Python Decimal for financial
normalization, arithmetic, and discrepancy calculations.

The existing extraction validation pipeline remains
the mandatory entry gate for integrated reconciliation.

### Implemented Components

| Component | Responsibility |
|---|---|
| financial_validator.py | Strict Decimal normalization and financial input validation |
| reconciliation_engine.py | Arithmetic validation and purchase order comparison |
| business_controls.py | Supplier validation and duplicate invoice detection |
| integrated_audit.py | Extraction integration, PO reference validation, evidence preservation, and human-review routing |
| run_audit_scenarios.py | Repeatable offline acceptance testing and workflow measurement |

### Integrated Processing Workflow

    Synthetic Invoice + Purchase Order
                    |
                    v
           AI Extraction Response
                    |
                    v
         Extraction Validation Gate
                    |
           +--------+--------+
           |                 |
         Valid             Invalid
           |                 |
           v                 v
    Decimal Financial    Extraction
     Reconciliation       Blocked
           |                 |
           v                 |
     Business Controls       |
           |                 |
           +--------+--------+
                    |
                    v
         Human Review Required
                    |
                    v
         Payment Authorized: False

### Financial Validation Policy

- Financial calculations use Decimal rather than float.
- Financial values must be supplied as strings.
- Unsupported numeric formats are rejected.
- Non-finite values are rejected.
- Currency precision is limited to two decimal places.
- Silent rounding is not permitted.
- Supported currency is USD.
- Quantities must be positive whole numbers.
- Monetary values must be non-negative.
- Financial comparisons use zero tolerance.
- Invalid fields are not replaced with invented values.
- Original extracted values remain available as evidence.

### Business Validation Policy

Supplier names are normalized using case folding
and whitespace normalization.

Duplicate invoice detection uses the combination of
normalized supplier name and normalized invoice ID.

A matching historical record is classified as a
duplicate candidate requiring human investigation.

Unavailable or invalid invoice history is not treated
as evidence of invoice uniqueness.

Invoice purchase order references are compared against
the supplied purchase order document identifier.

### Integrated Audit Statuses

| Status | Meaning |
|---|---|
| AUDIT_MATCH | Implemented financial and business checks passed |
| AUDIT_EXCEPTION | One or more audit exceptions were identified |
| EXTRACTION_BLOCKED | Extraction validation failed and reconciliation was not executed |

All three statuses require human review.

An AUDIT_MATCH is not equivalent to payment approval.

### Verified Synthetic Financial Finding

| Financial Field | Purchase Order | Invoice |
|---|---:|---:|
| Document ID | PO-227 | INV-1042 |
| Supplier | Acme Parts | Acme Parts |
| Quantity | 3 | 3 |
| Unit Price | USD 120.00 | USD 120.00 |
| Calculated Total | USD 360.00 | USD 360.00 |
| Stated Total | USD 360.00 | USD 380.00 |

Deterministic calculation:

    3 x USD 120.00 = USD 360.00

Invoice arithmetic discrepancy:

    USD 380.00 - USD 360.00 = USD 20.00

Invoice versus purchase order discrepancy:

    USD 380.00 - USD 360.00 = USD 20.00

The two exception codes identify the same underlying
USD 20.00 discrepancy through independent controls.

They must not be aggregated into a USD 40.00 exposure.

Expected exception codes:

- INVOICE_ARITHMETIC_MISMATCH
- PO_TOTAL_MISMATCH

Human review is required.

Payment authorization remains False.

### Verified Acceptance Scenarios

| ID | Scenario | Expected Status | Result |
|---|---|---|---|
| S01 | Exact financial match | AUDIT_MATCH | PASS |
| S02 | Total discrepancy | AUDIT_EXCEPTION | PASS |
| S03 | Supplier mismatch | AUDIT_EXCEPTION | PASS |
| S04 | Missing unit price | EXTRACTION_BLOCKED | PASS |
| S05 | Duplicate invoice | AUDIT_EXCEPTION | PASS |
| S06 | Low-confidence extraction | EXTRACTION_BLOCKED | PASS |
| S07 | Conflicting extracted totals | EXTRACTION_BLOCKED | PASS |
| S08 | Incorrect PO reference | AUDIT_EXCEPTION | PASS |
| S09 | Unavailable invoice history | AUDIT_EXCEPTION | PASS |
| S10 | Unsupported currency | AUDIT_EXCEPTION | PASS |

### Verified Offline Regression Results

| Metric | Observed Result |
|---|---:|
| Discovered unittest test methods | 67 |
| Passed test methods | 67 |
| Failed test methods | 0 |
| Regression pass rate | 100% |
| Regression execution duration | 0.197 seconds |

The reported unittest count represents discovered
test methods rather than individual parameterized
subtests or standalone validation cases.

### Verified Acceptance Metrics

| Metric | Observed Result |
|---|---:|
| Total acceptance scenarios | 10 |
| Passed scenarios | 10 |
| Failed scenarios | 0 |
| Acceptance pass rate | 100.00% |
| Extraction blocked | 3 |
| Human-review routes | 10 |
| Human-review coverage | 100% |
| Automatic payment authorizations | 0 |
| Live API requests | 0 |

### Observed Offline Workflow Duration

| Metric | Observed Duration |
|---|---:|
| Mean | 4.169 ms |
| Median | 4.119 ms |
| Maximum | 5.450 ms |

Measurements were captured using perf_counter_ns()
during a local execution of ten synthetic scenarios.

The measured workflow includes extraction validation,
applicable deterministic reconciliation, JSON
serialization, and JSON parsing.

These observations exclude live AI extraction,
network latency, document upload, and dashboard
rendering.

The results are not production latency benchmarks,
statistical accuracy estimates, or evidence of
performance improvement over live AI extraction.

### Source Evidence and JSON Safety

The integrated audit preserves original synthetic
document text, extraction responses, validation
results, and relevant duplicate history records.

Decimal values are serialized as JSON strings
without conversion to floating-point values.

Non-finite Decimal values are rejected during
serialization.

Acceptance testing verifies evidence preservation
and unchanged input objects.

### Execution Instructions

From the repository root in PowerShell:

    Set-Location 02_invoice_audit

Run the complete offline unittest regression:

    ..\.venv\Scripts\python.exe -m unittest discover -s tests -p "test_*.py" -v

Run the measurable acceptance scenarios:

    ..\.venv\Scripts\python.exe run_audit_scenarios.py

Return to the repository root:

    Set-Location ..

These commands require no live API requests.

### Engineering Guardrails

- Synthetic and fictional financial documents only.
- API credentials remain in the ignored .env file.
- No automatic payment authorization.
- Mandatory human review for all audit outcomes.
- Extraction failures block integrated reconciliation.
- Deterministic financial calculations use Decimal.
- Existing extraction components remain unchanged.
- No additional third-party dependencies introduced.
- Measured results are distinguished from expected results.

### Current Limitations

- Single-line synthetic invoice transactions.
- USD-only financial reconciliation.
- No tax, discount, shipping, or credit-note processing.
- No fractional quantities.
- Supplier identity is based on normalized names,
  not verified vendor master identifiers.
- Duplicate detection uses caller-supplied history.
- No persistent invoice database or concurrency controls.
- Synthetic extraction confidence is simulated.
- Offline acceptance scenarios do not exercise live
  API extraction or the original dataset files.
- Streamlit dashboard integration remains future work.
- No production payment system integration.

### Business Value and Engineering Outcome

The implemented audit layer demonstrates how
AI-assisted document extraction can be combined
with deterministic financial controls to identify
invoice discrepancies and preserve review evidence.

Verified synthetic scenarios demonstrate correct
routing of financial exceptions, supplier mismatches,
duplicate candidates, and unreliable extraction results.

The system supports human financial review rather
than autonomous financial authorization.

### Portfolio Achievement

Implemented a modular AI invoice audit pipeline
with Decimal-based financial reconciliation,
supplier-scoped duplicate detection, extraction
validation gates, and evidence-preserving JSON output.

Verified 67 offline unittest methods and 10 synthetic
acceptance scenarios, with mandatory human review
across all acceptance scenarios and zero automatic
payment authorizations.

### Next Development Phase

- Streamlit dashboard integration.
- Side-by-side invoice and purchase order presentation.
- Source evidence and exception visualization.
- Human-review workflow presentation.
- Recorded technical demonstration.

<!-- DAY-04-DASHBOARD-FINAL -->

---

## Day 04: Interactive Invoice Audit Dashboard

### Executive Summary

Project 02 demonstrates an AI-assisted invoice auditing workflow
that separates extraction from deterministic financial validation,
purchase order reconciliation, business controls, and human review.

The Streamlit dashboard provides an interactive, offline demonstration
using fictional invoices, purchase orders, extraction responses,
and invoice history.

The application does not authorize payments.

### Business Problem

Unstructured invoice data can contain missing fields, conflicting
values, incorrect totals, supplier mismatches, duplicate invoices,
and unsupported financial information.

AI-generated extraction results must therefore be validated before
they can support financial decisions.

The project addresses this problem through deterministic controls,
explicit exception reporting, source evidence, and mandatory human
review.

### Architecture

```mermaid
flowchart TD
    A[Synthetic invoice and purchase order] --> B[Synthetic extraction responses]
    B --> C[Extraction validation]
    C --> D{Extraction acceptable?}
    D -->|No| E[EXTRACTION_BLOCKED]
    D -->|Yes| F[Decimal financial validation]
    F --> G[Invoice and PO reconciliation]
    G --> H[Business controls]
    H --> I{Exceptions detected?}
    I -->|Yes| J[AUDIT_EXCEPTION]
    I -->|No| K[AUDIT_MATCH]
    E --> L[Mandatory human review]
    J --> L
    K --> L
    L --> M[Streamlit evidence dashboard]
    M --> N[Validated JSON evidence export]
    L --> O[Payment authorization disabled]
```

### Dashboard Capabilities

- Selection of ten synthetic invoice audit scenarios.
- Original invoice and purchase order source documents.
- Inspection of synthetic extraction responses.
- Invoice history and business control evidence.
- Explicit user-triggered audit execution.
- Financial reconciliation using Decimal values.
- Stated and calculated financial totals.
- Supplier and duplicate invoice controls.
- Extraction validation and exception reporting.
- Status-specific human-review guidance.
- Validated JSON evidence downloads.
- Session-state cleanup when scenarios change.
- Fail-closed recovery after execution errors.
- Offline audit execution without live API requests.

### Component Responsibilities

| Component | Responsibility |
|---|---|
| `app.py` | Streamlit interface, audit execution boundary, evidence presentation and export |
| `financial_validator.py` | Deterministic financial validation |
| `reconciliation_engine.py` | Invoice and purchase order reconciliation |
| `business_controls.py` | Supplier, invoice identity and duplicate controls |
| `integrated_audit.py` | Integrated audit orchestration and serialization |
| `run_audit_scenarios.py` | Synthetic acceptance scenarios |
| `tests/test_dashboard.py` | Persistent dashboard and safety regression tests |

### Audit Status Definitions

| Status | Meaning |
|---|---|
| `AUDIT_MATCH` | No exception detected by the implemented controls |
| `AUDIT_EXCEPTION` | One or more audit exceptions require investigation |
| `EXTRACTION_BLOCKED` | Extraction validation prevented financial reconciliation |

An audit match is not an invoice approval.

All statuses require human review, and automatic payment
authorization remains disabled.

### Synthetic Scenario Coverage

| Scenario | Demonstrated condition | Expected outcome |
|---|---|---|
| S01 | Exact financial match | AUDIT_MATCH |
| S02 | Invoice total discrepancy | AUDIT_EXCEPTION |
| S03 | Supplier mismatch | AUDIT_EXCEPTION |
| S04 | Missing unit price | EXTRACTION_BLOCKED |
| S05 | Duplicate invoice | AUDIT_EXCEPTION |
| S06 | Low-confidence extraction | EXTRACTION_BLOCKED |
| S07 | Conflicting extracted totals | EXTRACTION_BLOCKED |
| S08 | Incorrect purchase order reference | AUDIT_EXCEPTION |
| S09 | Unavailable invoice history | AUDIT_EXCEPTION |
| S10 | Unsupported currency | AUDIT_EXCEPTION |

### Verified Regression Test Inventory

| Test category | Permanent test methods |
|---|---:|
| Existing backend regression tests | 67 |
| Dashboard foundation | 6 |
| Financial and business control presentation | 6 |
| Controlled backend failure injection | 4 |
| UI failure recovery | 1 |
| Audit-boundary network interception | 1 |
| JSON export and session isolation | 6 |
| Total | 91 |

The Day 04 dashboard adds 24 permanent test methods to the
67-test backend foundation.

The test inventory increased by 35.82 percent. This is not
a statement about measured code coverage.

### Measured Synthetic Demonstration

Measurement date: 2026-12-26.

Environment:

- Python 3.13.3
- Windows
- AMD64 architecture
- Streamlit 1.68.0

Methodology:

- Ten unique synthetic scenarios.
- Two warm-up rounds, excluded from timing.
- Ten measured rounds.
- One hundred measured audit executions.
- Timing collected using `time.perf_counter_ns()`.
- P95 calculated using the nearest-rank method.
- Outcome and safety assertions checked for every execution.
- JSON export generation validated outside the timed interval.

| Measurement | Observed result |
|---|---:|
| Unique synthetic scenarios | 10 |
| Excluded warm-up executions | 20 |
| Measured executions | 100 |
| Expected outcomes matched | 100 |
| AUDIT_MATCH | 10 |
| AUDIT_EXCEPTION | 60 |
| EXTRACTION_BLOCKED | 30 |
| Mandatory human-review flags | 100 |
| Automatic payment authorizations | 0 |
| JSON reports validated | 100 |
| Minimum execution latency | 2.635 ms |
| Median execution latency | 3.644 ms |
| P95 execution latency | 5.876 ms |
| Maximum execution latency | 6.801 ms |

The measurements cover local `execute_audit()` execution,
including backend validation and the serialization check.

They exclude Streamlit rendering, browser latency, JSON export
generation, and external API latency.

These are observed measurements from a repeated synthetic
workload on one local environment. They are not production
throughput, independent invoice accuracy, or live AI benchmarks.

### JSON Evidence Export

The downloadable JSON report contains:

- Schema version.
- Project identifier.
- Synthetic scenario identifier and name.
- Synthetic data classification.
- Offline execution mode.
- Complete serialized audit result.
- Extraction and source evidence.
- Financial and business control results.
- Review reasons and safety flags.

Decimal financial values are serialized as strings to preserve
their exact decimal representation.

Browser downloads were manually verified for S01, S02, and S04,
covering all three audit statuses.

The downloaded JSON objects matched freshly generated reports
from the same export builder.

The export is an evidence artifact, not an approval record,
payment instruction, digitally signed document, or proof of
completed human review.

### Running the Dashboard

From the repository root in PowerShell:

```powershell
.\.venv\Scripts\python.exe -m streamlit run .\02_invoice_audit\app.py
```

Select a synthetic scenario and click **Run Audit**.

Review the extraction evidence, financial reconciliation,
business controls, exceptions, and human-review guidance.

Use **Download Audit JSON** to export the current audit evidence.

No API credentials are required for this offline dashboard.

### Running the Complete Regression Suite

From the repository root in PowerShell:

```powershell
$root = (Get-Location).Path
$previousPythonPath = $env:PYTHONPATH

try {
    $env:PYTHONPATH = "$root\02_invoice_audit;$root"

    & ".\.venv\Scripts\python.exe" -m unittest discover `
        -s 02_invoice_audit/tests -v

    if ($LASTEXITCODE -ne 0) {
        throw "Regression suite failed"
    }
}
finally {
    if ($null -eq $previousPythonPath) {
        Remove-Item Env:PYTHONPATH -ErrorAction SilentlyContinue
    }
    else {
        $env:PYTHONPATH = $previousPythonPath
    }
}
```

Expected test inventory: 91 permanent test methods.

Streamlit may emit missing ScriptRunContext warnings during
bare-mode testing. Test failures and application exceptions
must still be investigated.

### Engineering Guardrails

- Use fictional financial documents and synthetic data only.
- Keep credentials in an ignored, untracked `.env` file.
- Use Decimal for monetary calculations.
- Reject unsafe or unsupported audit results.
- Block reconciliation when extraction validation fails.
- Require human review for every audit outcome.
- Never automatically authorize payments.
- Clear stale evidence when execution fails or scenarios change.
- Preserve exact serialized financial values.
- Report observed measurements without unsupported claims.

### Engineering Limitations

- The dashboard uses synthetic extraction responses rather than
  live AI extraction.
- Ten scenarios do not establish general financial audit accuracy.
- Duplicate detection depends on the supplied invoice history.
- An unavailable history cannot establish that an invoice is unique.
- No-match outcomes do not constitute payment approval.
- Exception counts are not equivalent to financial exposure.
- Independent discrepancy controls must not be summed blindly.
- Cross-currency differences are not validated foreign-exchange
  calculations.
- Network interception covers selected Python socket connection
  methods at the audit execution boundary, not the entire process,
  browser, operating system, or every networking mechanism.
- Session isolation tests cover independent AppTest instances,
  not production multi-user security.
- Export metadata is not cryptographically bound to the result.
- JSON export tests do not establish document authenticity.
- This project is an educational prototype, not a production
  accounts-payable or financial compliance system.

### Portfolio Outcome

Implemented an interactive AI-assisted invoice audit prototype
with deterministic Decimal reconciliation, business controls,
mandatory human review, validated JSON evidence export,
and 91 permanent regression tests.

Verified 100 expected outcomes across repeated executions of
ten synthetic scenarios, with zero automatic payment
authorizations.

Observed local median audit execution latency of 3.644 ms
and P95 latency of 5.876 ms within the documented measurement
boundary.
