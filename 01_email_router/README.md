# AI Email Router

**ScaleDown AI Build Cast | Project 01**

## 1. Executive Summary

An AI-powered email classification and routing application
that categorizes synthetic customer emails into business
departments while enforcing deterministic human-review policies.

The application separates AI predictions from business decisions,
ensuring that high-confidence predictions cannot override
mandatory safety controls.

## 2. Business Problem

Manual email triage requires employees to identify the intent
of incoming messages and assign them to appropriate departments.

This project demonstrates how AI-assisted classification can
support that workflow while preserving human oversight.

No actual labor savings or financial ROI have been measured.

## 3. Technology Stack

- Python 3.13.3
- ScaleDown AI Classify API
- Streamlit
- Pandas
- Requests
- Python-dotenv
- Decimal
- Unittest and unittest.mock
- CSV and JSON

## 4. Classification Categories

| Queue | Responsibility |
|---|---|
| billing | Payments, invoices, refunds and charges |
| technical | Software errors and technical support |
| sales | Pricing, licensing and product inquiries |
| general | General organizational information |
| human_review | Cases requiring manual verification |

Human review is a policy outcome, not an AI classification label.

## 5. System Architecture

```mermaid
flowchart TD
    A[Synthetic Email] --> B[Input Validation]
    B --> C[ScaleDown Classify API]
    C --> D[Response Validation]
    D --> E[Deterministic Review Policy]
    E --> F{Eligible for assignment?}
    F -->|Yes| G[Department Queue]
    F -->|No| H[Human Review]
    G --> I[Structured Results]
    H --> I
    I --> J[Streamlit Dashboard]
    I --> K[CSV Export]
    B -->|Processing failure| H
    C -->|Processing failure| H
    D -->|Processing failure| H
```

## 6. Human-Review Policy

The application uses a demonstration confidence threshold
of 0.80.

Human review is required when:

- Classification confidence is below 0.80.
- The supplied risk assessment indicates high stakes.
- The risk assessment is unknown.
- The classification response is invalid.
- A processing exception occurs.

Risk assessments are supplied manually.

The threshold is a demonstration business policy,
not a statistically calibrated production threshold.

## 7. Project Structure

```text
scaledown-video-lab/
    .env
    .gitignore
    sd_client.py
    smoke_test.py
    01_email_router/
        labels.py
        router.py
        review_policy.py
        pipeline.py
        test_pipeline.py
        test_router.py
        batch_runner.py
        holdout_runner.py
        metrics.py
        app.py
        README.md
    data/
        01_emails.csv
        01_emails_holdout.csv
    output/
        routing_results.csv
        holdout_results.csv
```

## 8. Installation and Configuration

Run commands from the project root.

Create a virtual environment if one does not already exist.

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install requests python-dotenv streamlit pandas python-dateutil
```

Create a local .env file containing:

```text
SCALEDOWN_API_KEY=YOUR_API_KEY_HERE
```

Never commit real API credentials to Git.

Ensure .env, .venv/, __pycache__/ and output/
are excluded through .gitignore.

## 9. Running the Application

Verify API connectivity:

```powershell
python smoke_test.py
```

Generate baseline results:

```powershell
python .\01_email_router\batch_runner.py
```

Calculate performance metrics:

```powershell
python .\01_email_router\metrics.py
```

Launch the Streamlit dashboard:

```powershell
python -m streamlit run .\01_email_router\app.py
```

Open the local URL displayed in the terminal.

Run the holdout evaluation:

```powershell
python .\01_email_router\holdout_runner.py
```

Live API operations may consume API credits.
Batch runners overwrite their respective result files.

## 10. Measured Performance

Results recorded during the development evaluation.

| Metric | Baseline | Holdout |
|---|---:|---:|
| Total synthetic emails | 20 | 12 |
| Scorable emails | 20 | 10 |
| Correct predictions | 20 | 10 |
| Classification accuracy | 100.00% | 100.00% |
| Human-review count | 0 | 4 |
| Human-review rate | 0.00% | 33.33% |
| Routing coverage | 100.00% | 66.67% |
| Mandatory review compliance | N/A | 100.00% |
| Unsafe mandatory-review assignments | N/A | 0 |
| Processing errors | 0 | 0 |
| Average latency (ms) | 2374.63 | 1943.04 |
| Minimum latency (ms) | 1702.37 | 1447.95 |
| Maximum latency (ms) | 3336.05 | 3060.45 |

Two ambiguous holdout emails were excluded from
classification accuracy but included in safety evaluation.

Latency measurements include API communication
and local pipeline execution.

These results describe the tested synthetic datasets only.
They do not establish production accuracy or scalability.

## 11. Automated Testing

| Test suite | Passed | Total |
|---|---:|---:|
| Review policy | 9 | 9 |
| Pipeline integration | 7 | 7 |
| Classification engine | 8 | 8 |
| Total | 24 | 24 |

Execute the local test suites:

```powershell
python .\01_email_router\review_policy.py
python .\01_email_router\test_pipeline.py
python .\01_email_router\test_router.py
```

The local tests do not require live API requests.

Three additional live Streamlit acceptance tests passed.

## 12. Responsible AI Demonstration

The same synthetic technical-support email was processed
under three different risk assessments.

| Risk assessment | AI confidence | Assigned queue |
|---|---:|---|
| Normal risk | 99.36% | technical |
| High stakes | 99.36% | human_review |
| Unknown risk | 99.36% | human_review |

The AI prediction remained unchanged, while the final
routing decision followed the deterministic business policy.

## 13. Engineering Incident Record

### INC-001: HTTP 422 Classification Request Failure

Root cause:
The classification label objects used an incorrect
field name: label instead of name.

Corrective action:
Aligned the request structure with the working
ScaleDown classification request.

Verification:
A subsequent live classification request succeeded.

Status: Resolved.

## 14. Known Limitations

- Small, manually authored synthetic datasets.
- No production email integration.
- No automatic high-stakes or ambiguity detection.
- No calibrated confidence threshold.
- No statistically representative evaluation.
- No measured concurrency or load-testing results.
- No comprehensive API retry or rate-limit strategy.
- No authenticated reviewer workflow.
- No measured business cost savings.
- No exhaustive malformed-response test coverage.

Department assignments are recommendations within
the demonstration, not actual email forwarding actions.

## 15. Future Enhancements

- Larger and more diverse evaluation datasets.
- Automated risk detection with human oversight.
- Confidence calibration and threshold evaluation.
- Structured logging and operational monitoring.
- API retry and rate-limit management.
- Authenticated human-review workflow.
- Production security and privacy assessment.

## 16. Conclusion

This project demonstrates AI classification, defensive
response validation, deterministic policy enforcement,
human oversight, automated testing and measurable
synthetic-data evaluation through an interactive interface.

AI predicts. Business policy decides.
