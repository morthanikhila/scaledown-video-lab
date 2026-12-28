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
