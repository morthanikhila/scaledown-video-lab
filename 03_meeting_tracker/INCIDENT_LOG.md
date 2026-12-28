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
