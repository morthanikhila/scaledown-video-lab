# Project 03 - Engineering Incident and Decision Log

## Purpose

Record actual engineering incidents, root causes,
corrective actions, preventive controls, and
architectural decisions.

Potential risks are recorded separately from
observed incidents.

## Day 01 - 2026-12-28

### Observed Incidents

No implementation failures were reported during
the completed Day 01A through Day 01D checkpoints.

This statement reflects developer-reported execution
results, not independent inspection of the workstation.

### DEC-001 - Project Isolation

Context:
Projects 01 and 02 have already been delivered.

Decision:
Create Project 03 in a separate numbered directory.

Impact:
Reduces unintended changes to completed projects.

Verification:
Protected tracked project content was reported unchanged.

### DEC-002 - Synthetic Data Only

Context:
Enterprise meeting transcripts may contain confidential
business information and personal data.

Decision:
Use a fictional Project Atlas meeting.

Impact:
Enables controlled evaluation without exposing
real meeting information.

### DEC-003 - Independent Ground Truth

Context:
AI-generated results cannot serve as their own
independent evaluation reference.

Decision:
Create a human-authored JSON dataset before API calls.

Impact:
Supports detection of missing decisions, hallucinated
tasks, incorrect owners, and incorrect deadlines.

### DEC-004 - Source-Grounded Associations

Context:
Extract may return multiple entities of the same type.

Decision:
Preserve source timestamps and exact supporting sentences.

Impact:
Provides a reference for validating task-owner-date
relationships.

### DEC-005 - Mandatory Human Approval

Context:
Incorrect action assignments may create operational
confusion or unintended commitments.

Decision:
Require human approval before exporting action items.

Impact:
Prevents unreviewed AI predictions from becoming
approved task records.

Implementation status:
Planned for subsequent checkpoints.

### DEC-006 - Encoding and Date Normalization

Context:
Windows text encoding and ambiguous date formats
can cause parsing and interoperability issues.

Decision:
Store ground-truth JSON as UTF-8 without BOM.
Read the transcript with UTF-8 BOM compatibility.
Use ISO-formatted action deadlines.

Impact:
Reduces avoidable parsing ambiguity.

## Prospective Risk Register

| Risk ID | Potential failure | Planned control |
|---|---|---|
| RISK-001 | Invalid API JSON | Response parsing and validation |
| RISK-002 | Incorrect task-owner pairing | Source-context validation |
| RISK-003 | Hallucinated deadlines | Explicit source evidence checks |
| RISK-004 | Missing action items | Ground-truth recall evaluation |
| RISK-005 | Truncated summaries | Finish-reason checks and chunking |
| RISK-006 | Unapproved export | Mandatory approval gate |
| RISK-007 | Credential exposure | Environment variables and Git exclusions |
| RISK-008 | Regression in completed projects | Protected-path verification |

These are anticipated risks, not observed model failures.

## Day 01 Measurement Boundary

The current results concern synthetic dataset structure
and reference evidence validation only.

No live API accuracy, latency, cost, or productivity
improvement has been measured.

## Next Checkpoint

Inspect the existing ScaleDown client and implement
validated Summarize and Extract integration.

---

## Day 02 - Engineering Risk Review

### Session Scope

Validated Summarize and Extract integration, source
evidence, association candidates, regression testing
and controlled live API structural verification.

The following records describe engineering risks and
preventive controls. They are not claims of observed
production incidents.

### P03-RISK-001 - Malformed or Truncated Responses

**Context:** Model responses may contain invalid JSON,
duplicate keys or incomplete generated content.

**Root cause:** Generative responses and transport
envelopes cannot be assumed structurally reliable.

**Action:** Introduced strict response validation,
completion-status checks and JSON parsing controls.

**Impact:** Tested malformed response cases are rejected
instead of silently entering downstream processing.

**Status:** Mitigated for covered regression cases.

### P03-RISK-002 - Multiple Entity Loss

**Context:** Selecting only the first extracted value
may discard valid actions, owners or deadlines.

**Root cause:** First-match extraction is unsuitable
for multi-entity meeting transcripts.

**Action:** Preserve every returned entity and report
missing entity types explicitly.

**Impact:** Multiple and repeated entity matches remain
available for evidence and relationship validation.

**Status:** Mitigated for covered regression cases.

### P03-RISK-003 - Incorrect Positional Associations

**Context:** Independent entity lists may have different
ordering and cardinality.

**Root cause:** Positional pairing assumes relationships
that the source transcript may not support.

**Action:** Generate association candidates from common
source-line evidence instead of positional pairing.

**Impact:** Shuffled synthetic fixtures can be associated
without depending on entity list order.

**Residual risk:** Co-occurrence is not semantic proof.

**Status:** Partially mitigated; human review required.

### P03-RISK-004 - Unsupported Source Claims

**Context:** Extracted entities may not appear in the
original meeting transcript.

**Root cause:** Model hallucination, paraphrasing or
incorrect extraction.

**Action:** Recompute exact source matches and preserve
all matching locations and source context.

**Impact:** Unsupported and ambiguous entities receive
explicit review findings.

**Residual risk:** Substring matching may match within
larger words and may reject legitimate paraphrases.

**Status:** Partially mitigated.

### P03-RISK-005 - Confidence Misinterpretation

**Context:** High model confidence may be mistaken for
verified factual correctness.

**Root cause:** Model confidence is not independent
evidence or a calibrated accuracy guarantee.

**Action:** Introduced a provisional Decimal threshold
of 0.80 and explicit confidence classifications.

**Impact:** Low, missing and invalid confidence values
are visible to reviewers.

**Status:** Review policy implemented; calibration
remains unverified.

### P03-RISK-006 - Source Transcript Mismatch

**Context:** Extraction results could be evaluated
against a modified or unrelated transcript.

**Root cause:** Filename equality does not establish
content identity.

**Action:** Attach and verify SHA-256 fingerprints.

**Impact:** Mismatched source content is rejected.

**Status:** Mitigated for covered regression cases.

### P03-RISK-007 - Unverified Semantic Relationships

**Context:** Negated, hypothetical or unrelated
statements may contain the same entity values.

**Root cause:** Exact source-line matching does not
resolve semantic intent or discourse relationships.

**Action:** Keep association_verified false and
approval_status pending_review.

**Impact:** Candidate generation is not represented
as confirmed task assignment.

**Status:** Open; mandatory human review retained.

### P03-RISK-008 - Shared Client Dependency

**Context:** Project 03 requires access to the raw
response envelope and completion metadata.

**Action:** Reuse the existing private _post transport
during controlled live verification.

**Impact:** Completed projects and the shared client
remain unchanged.

**Residual risk:** Dependency on a private function
creates potential compatibility risk.

**Status:** Live structural smoke test passed;
long-term transport abstraction remains open.

### P03-RISK-009 - Unsupported Performance Claims

**Context:** Mocked tests and successful API responses
may be incorrectly presented as AI accuracy evidence.

**Action:** Separate offline regression results,
live structural verification and future ground-truth
evaluation.

**Impact:** No extraction precision, recall, semantic
accuracy or latency benchmark is claimed.

**Status:** Measurement policy enforced.

### P03-RISK-010 - Incomplete Live Measurement Record

**Context:** The successful live completion banner was
captured, but detailed generated outputs, entity counts
and request durations were not retained in the available
session record.

**Action:** Document only the supported structural
verification outcome.

**Impact:** Detailed AI quality and latency evaluation
cannot be reconstructed from the completion banner.

**Preventive control:** Future evaluation runs should
produce sanitized, persistent measurement reports.

**Status:** Open; persistent evaluation runner planned.

### Day 02 Verification Summary

- Five core implementation modules created.
- Forty persistent offline regression methods passed.
- Both live model pipelines passed structural checks.
- No automatic approvals.
- Original synthetic dataset preserved.
- Existing shared client preserved.
- Completed projects preserved.
- No confirmed runtime failures reported in the
  available checkpoint outputs.
- AI accuracy and latency benchmarks remain unmeasured.

### P03-INC-001 - Documentation EOF Whitespace

**Classification:** Observed development incident.

**Context:** Day 02H.1 documentation updates completed
successfully, but Git whitespace validation failed.

**Observed failure:** git diff --check reported new blank
lines at EOF in README.md and INCIDENT_LOG.md.

**Root cause:** Extra trailing newlines introduced by
the PowerShell documentation append operation.

**Impact:** Documentation delivery checkpoint stopped.
No Python implementation failure was reported.

**Observed regression result:** 40/40 tests passed in
0.045 seconds before the documentation failure.

This duration represents one offline test-suite execution,
not an AI inference or API latency benchmark.

**Corrective action:** Remove unnecessary trailing
newlines while retaining one terminating newline.

**Preventive control:** Validate documentation whitespace
before staging and committing changes.

**Status:** Corrective action applied; verification
required before GitHub delivery.

## Day 03 - Controlled Live Evaluation

### Observed issue: Summary measurement eligibility

- Observation: All three live summary responses completed successfully
  but were unavailable for structured exact-match evaluation.
- Root cause: The summary pipeline returns a string while the evaluator
  requires a specific category-based structured representation.
- Impact: No live summary exact-match F1 can be reported.
- Control: Preserve original predictions locally and represent
  unavailable metrics as null.
- Status: Measurement limitation remains open.
- Follow-up: Human semantic assessment or an explicitly validated
  structured-summary contract.

### Observed issue: Transport latency variability

- Observation: Transport latency varied substantially across repeated
  requests on the same synthetic dataset.
- Extract median: 20987.420 ms.
- Extract P95: 28915.578 ms.
- Summarize median: 26027.945 ms.
- Summarize P95: 27326.657 ms.
- Root cause: Not established by available instrumentation.
- Impact: Small-sample timing cannot support a production SLA.
- Control: Record individual observations, median, P95 and sample count.
- Status: Documented limitation; no unsupported optimization claim.

### Safety and delivery evidence

- Persistent regression tests: 190/190.
- Completed live evaluations: 6/6.
- Automatic approvals: 0.
- Human review: Required.
- Detailed model responses excluded from the committed metrics report.
- No additional API calls required for documentation.
