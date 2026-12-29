# Project 03 - AI Meeting to Action Tracker

## Project Status

Day 01 - Synthetic data and evaluation foundation.

Implementation started: 2026-12-28.

The AI integration, deterministic validation engine,
Streamlit dashboard, and CSV export are not yet implemented.

## Business Context

Enterprise delivery teams spend time reviewing meeting
transcripts to identify decisions, action items, owners,
deadlines, risks, and unresolved questions.

This project aims to convert unstructured meeting text
into a source-grounded recap and reviewed action tracker.

## Proposed Solution

Use ScaleDown Summarize and Extract with deterministic
Python validation and mandatory human approval.

## Target Architecture

Synthetic meeting transcript
    -> ScaleDown Summarize and Extract
    -> JSON response validation
    -> Source evidence verification
    -> Task-owner-deadline association
    -> Streamlit review dashboard
    -> Human approval
    -> Approved actions.csv

Both AI models will receive the original transcript.

## Technology Stack

- Python 3.11+
- ScaleDown Summarize API
- ScaleDown Extract API
- Streamlit
- JSON
- CSV
- Python unittest
- Git and GitHub

The API integration and dashboard are planned components.

## Repository Structure

    03_meeting_tracker/
        data/
            03_meeting.txt
            03_ground_truth.json
        tests/
        output/
        README.md
        INCIDENT_LOG.md

Empty directories may not appear in GitHub.
Generated output files must remain excluded from Git.

## Synthetic Dataset

Meeting ID: MTG-003-001

Project: Atlas

Meeting date: 2026-12-28

The transcript is a condensed fictional representation
of a 60-minute enterprise pilot planning meeting.

All participants, assignments, and project details
are fictional.

| Dataset component | Expected count |
|---|---:|
| Speaker turns | 10 |
| Decisions | 3 |
| Action items | 3 |
| Distinct action owners | 3 |
| Explicit action deadlines | 3 |
| Risks | 2 |
| Open questions | 2 |
| Ground-truth evidence records | 10 |

## Expected Action Tracker

| Action | Owner | Due date |
|---|---|---|
| Prepare the pilot test plan | Ava | 2027-01-04 |
| Configure the staging environment | Ben | 2027-01-05 |
| Complete the deployment risk assessment | Maya | 2027-01-06 |

These are human-authored reference answers,
not AI-generated predictions.

## Evaluation Strategy

The ground-truth JSON file is maintained independently
of model-generated responses.

Planned evaluation metrics:

- Decision coverage
- Action recall
- Owner-task-deadline association accuracy
- Incorrect owner assignments
- Unsupported or hallucinated action items
- Source evidence coverage
- Missing deadlines
- API and end-to-end latency
- Reviewer editing time

No AI accuracy, latency, or productivity benchmark
has been established during Day 01.

## Engineering Guardrails

- Use synthetic data only.
- Preserve the original transcript.
- Validate JSON responses before processing.
- Inspect all extracted entity matches.
- Never associate owners and tasks by list position alone.
- Do not invent missing owners or deadlines.
- Route ambiguous assignments to human review.
- Require explicit approval before CSV export.
- Never automatically assign tasks to external systems.
- Keep API credentials in the ignored root .env file.
- Protect previously completed projects.

## Current Foundation Verification

Developer-reported Day 01 validation:

- JSON parsing successful.
- Ten speaker turns confirmed.
- Three explicit deadline occurrences confirmed.
- Ten of ten ground-truth evidence records validated.
- Three of three reference action associations validated.
- Three distinct action owners confirmed.
- ISO-formatted action deadlines validated.
- Protected tracked project content unchanged.

These checks validate the synthetic reference dataset.
They do not establish AI model accuracy.

## Development Roadmap

| Day | Scope | Status |
|---|---|---|
| 01 | Foundation and synthetic dataset | Implemented |
| 02 | Summarize and Extract integration | Planned |
| 03 | Deterministic validation and review controls | Planned |
| 04 | Dashboard, testing, and final delivery | Planned |

## Setup and Usage

Use the existing repository virtual environment.

No additional dependencies or API requests are required
for the Day 01 foundation.

API usage instructions will be documented after the
integration is implemented and verified.

## Limitations

- One synthetic baseline meeting.
- Condensed transcript rather than full-length audio.
- No audio transcription functionality.
- No live model evaluation yet.
- Ambiguous assignments and missing deadlines require
  additional test fixtures.
- No production-readiness or time-saving claims.

## Reference

ScaleDown AI Technical Video Playbook,
6 November 2026, Project 03, page 7.

---

## Day 02 - Validated AI Integration

### Context

Meeting summaries alone do not provide a reliable action
tracker. Independently extracted actions, owners and
deadlines may be incorrectly associated, unsupported by
source evidence or incomplete.

Day 02 establishes a validated AI integration foundation
using the fictional Project Atlas meeting transcript.

### Implementation Architecture

```text
Original synthetic meeting transcript
    |
    +--> ScaleDown Summarize
    |       |
    |       +--> Response structure validation
    |       +--> Pending-review meeting recap
    |
    +--> ScaleDown Extract
            |
            +--> Response structure validation
            +--> Multiple entity preservation
            +--> Source evidence validation
            +--> Association candidate generation
            +--> Mandatory human review
```

Both models receive the same original transcript.
The generated summary is not used as extraction input.

### Core Modules

| Module | Responsibility |
|---|---|
| response_validator.py | Validate response envelopes, completion status and JSON content |
| meeting_summarizer.py | Construct Summarize requests and return reviewable summaries |
| meeting_extractor.py | Construct Extract requests and preserve multiple entities |
| source_evidence.py | Locate source matches, offsets and confidence findings |
| association_validator.py | Generate conservative relationship candidates |
| tests/test_meeting_pipeline.py | Persistent offline regression suite |

### Response Validation Controls

- Require a valid response envelope.
- Require exactly one completion choice.
- Reject missing or unsupported completion status.
- Reject truncated responses.
- Reject malformed JSON.
- Reject duplicate JSON object keys.
- Reject non-standard JSON numeric constants.
- Validate required content fields and data types.

### Summarize Integration

The request asks for four recap categories:

1. Decisions
2. Action Items
3. Risks
4. Open Questions

The model is instructed not to invent commitments,
owners, deadlines or decisions.

The current validator checks summary structure.
Semantic correctness and complete category coverage
require separate evaluation.

### Extract Integration

Requested entity types:

- action
- owner
- due_date

All returned entity matches are preserved, including
repeated values. Missing entity types are reported
explicitly rather than populated with invented values.

### Source Evidence Controls

- Case-sensitive exact substring matching.
- Preservation of all matching source occurrences.
- Zero-based start and exclusive end character offsets.
- Original source-line context.
- SHA-256 transcript fingerprint verification.
- Unsupported and ambiguous evidence classifications.
- Explicit handling of missing or invalid confidence.

Confidence is evaluated using Decimal with a provisional
threshold of 0.80.

This threshold is an application review policy, not a
calibrated model-confidence guarantee.

### Association Validation

The current engine generates candidates using source-line
co-occurrence.

It does not pair independent entity lists by position.

Missing or ambiguous owners and deadlines remain null.
Candidate options and supporting evidence are preserved.

Same-line co-occurrence does not establish semantic
correctness. Every candidate remains pending human review.

### Verification Results

| Metric | Result |
|---|---|
| Core implementation modules | 5 |
| Persistent offline regression methods | 40 |
| Persistent regression outcome | 40/40 passed |
| Live Summarize structural verification | Passed |
| Live Extract structural verification | Passed |
| Successful live model pipelines | 2/2 |
| Automatic approvals | 0 |
| AI extraction precision | Not measured |
| AI extraction recall | Not measured |
| AI relationship accuracy | Not measured |
| Summary factual accuracy | Not measured |
| API latency benchmark | Not established |

Live structural results were confirmed through the
successful Day 02G.2 terminal completion status.

Detailed generated outputs, entity counts and individual
request durations were not retained in the available
session record.

Offline fixtures are not actual ScaleDown predictions.

### Run Offline Regression Tests

From the repository root using Windows PowerShell:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s 03_meeting_tracker/tests -v
```

The regression suite uses mocked API responses and
does not require live API calls.

### Security and Operational Guardrails

- Use synthetic or fictional meeting data only.
- Store API credentials in the ignored .env file.
- Never commit credentials or raw sensitive API logs.
- Preserve original source evidence.
- Do not invent owners or deadlines.
- Require human review for every action candidate.
- Do not automatically approve or assign actions.
- Do not claim unmeasured AI performance.

### Engineering Impact

The implementation separates model-generated content
from deterministic validation and human judgment.

This creates a testable foundation for an evidence-aware
meeting action tracker while reducing the risk of
unsupported commitments and incorrect assignments.

### Remaining Work

- Persistent live evaluation runner.
- Ground-truth entity and relationship scoring.
- Summary category coverage and factual evaluation.
- Improved source-boundary and semantic validation.
- Streamlit reviewer interface.
- Explicit human approval and controlled export.
- Repeatable performance measurement.

Day 02 completes the validated AI integration foundation.
It does not represent final Project 03 delivery.
