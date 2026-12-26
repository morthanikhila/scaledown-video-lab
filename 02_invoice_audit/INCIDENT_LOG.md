# Project 02 - Engineering Incident Log

Part of the **AICONIC ScaleDown AI Build Cast** series.

**Project:** AI Invoice Audit

**Author:** Nikhila

**Last updated:** 19 December 2026

---

## 1. Purpose

This document records engineering incidents, technical observations, root causes, corrective actions, verification results and preventive measures encountered during Project 02 development.

The objective is to maintain engineering traceability, improve development reliability and document technical learning transparently.

All incidents relate to development using synthetic financial documents.

---

## 2. Incident Management Classification

### Record Types

| Type | Description |
|---|---|
| INC | Engineering incident that interrupts or affects development |
| OBS | Technical observation, warning or compatibility concern |

### Severity Classification

| Severity | Description |
|---|---|
| Critical | Security compromise, data loss or severe system failure |
| High | Major functionality unavailable |
| Medium | Technical limitation requiring mitigation |
| Low | Minor development interruption |
| Informational | Non-blocking warning or technical observation |

### Status Classification

| Status | Description |
|---|---|
| Open | Investigation or corrective action pending |
| Resolved | Corrective action completed and verified |
| Mitigated | Immediate risk controlled; permanent improvement may remain pending |
| Non-blocking | Observation does not prevent current development |

---

## 3. Incident and Observation Register

| Record ID | Date | Description | Severity | Status |
|---|---|---|---|---|
| INV-INC-001 | 2026-12-14 | PowerShell CommandNotFoundException | Low | Resolved |
| INV-OBS-001 | 2026-12-14 / 2026-12-19 | Git LF-to-CRLF conversion warning | Informational | Non-blocking |
| INV-INC-002 | 2026-12-19 | Python source pasted into PowerShell | Low | Resolved |
| INV-OBS-002 | 2026-12-19 | Unauthenticated API diagnostics returned HTTP 403 and 401 | Informational | Resolved |
| INV-OBS-003 | 2026-12-19 | Shared-client API host differs from verified live API host | Medium | Mitigated |

---

## 4. INV-INC-001 - PowerShell CommandNotFoundException

### Incident Details

- Date: 2026-12-14
- Checkpoint: INVOICE-AUDIT-01A
- Category: Development workflow
- Severity: Low
- Status: Resolved
- Error: PowerShell CommandNotFoundException

### Root Cause

A documentation formatting tag was exposed in the assistant-generated PowerShell instructions and copied into the terminal as an executable command.

PowerShell attempted to interpret the formatting content as a command.

### Impact

Initial workspace inspection was interrupted.

No project files were reported damaged or modified.

### Corrective Action

Replaced the invalid formatting with a standard PowerShell code block containing executable commands.

Executed the corrected workspace inspection commands.

### Verification

The corrected workspace inspection successfully confirmed:

- Existing workspace and Project 01 directory.
- Python 3.13.3 and virtual environment.
- Required installed dependencies.
- Shared API client and configuration files.

### Preventive Action

- Use standard fenced code blocks for terminal commands.
- Copy only executable commands into PowerShell.
- Separate documentation markup from executable instructions.
- Clearly identify the intended execution environment.

### STAR-L

**Situation:** Workspace inspection failed during initialization.

**Task:** Restore execution without modifying the environment.

**Action:** Identified the invalid formatting tag and reran the corrected commands.

**Result:** Workspace and environment inspection succeeded.

**Learning:** Distinguish documentation markup from executable shell commands and validate command formatting before use.

---

## 5. INV-OBS-001 - Git LF-to-CRLF Conversion Warning

### Observation Details

- First observed: 2026-12-14
- Repeated observation: 2026-12-19
- Checkpoint: Day 01 Git inspection and INVOICE-AUDIT-02F.2A
- Category: Version control
- Severity: Informational
- Status: Non-blocking

### Observed Warning

```text
warning: in the working copy of '02_invoice_audit/README.md',
LF will be replaced by CRLF the next time Git touches it
```

### Technical Explanation

Different operating systems use different line-ending conventions.

| Convention | Meaning | Common Environment |
|---|---|---|
| LF | Line Feed | Linux and Unix |
| CRLF | Carriage Return and Line Feed | Windows |

Git can normalize or convert line endings according to applicable repository attributes and configuration.

The warning indicates that Git expects to convert the working-copy line endings during a subsequent operation.

### Root Cause Assessment

The warning is consistent with Git line-ending conversion behavior in a Windows development environment.

The exact configuration or repository attribute responsible has not been independently inspected.

### Impact

- Git reported a line-ending conversion warning.
- No application failure was reported.
- No source-code corruption was indicated.
- README modification inspection completed.
- No whitespace errors were reported.

The warning does not independently prevent a Git commit.

### Corrective Action

No immediate configuration change was required.

The warning was documented as a non-blocking observation.

Existing Git configuration was preserved to avoid introducing unrelated repository changes.

### Verification

The following command successfully reported the README modifications:

```powershell
git diff --stat -- 02_invoice_audit/README.md
```

Observed result:

```text
1 file changed, 1200 insertions(+), 113 deletions(-)
```

The following command reported no whitespace errors:

```powershell
git diff --check -- 02_invoice_audit/README.md
```

The line-ending warning remained present.

### Preventive Action

- Establish consistent repository-level line-ending conventions when appropriate.
- Consider a `.gitattributes` policy for future cross-platform development.
- Avoid unnecessary global Git configuration changes.
- Inspect actual source differences before committing.
- Distinguish informational warnings from execution failures.

### STAR-L

**Situation:** Git reported a line-ending conversion warning during documentation inspection.

**Task:** Determine whether the warning affected repository integrity or development progress.

**Action:** Reviewed the warning and verified README modifications and whitespace checks.

**Result:** Documentation inspection completed without reported whitespace errors.

**Learning:** Cross-platform line-ending normalization should be managed through consistent repository policies rather than unnecessary configuration changes.

---

## 6. INV-INC-002 - Python Source Pasted into PowerShell

### Incident Details

- Date: 2026-12-19
- Checkpoint: INVOICE-AUDIT-02D.3
- Component: `entity_validator.py`
- Category: Development workflow
- Severity: Low
- Status: Resolved

### Observed Behavior

Python source code was pasted directly into the PowerShell terminal instead of the VS Code Python editor.

The terminal displayed the continuation prompt:

```text
>>
```

### Root Cause

The Python implementation code was entered into the wrong execution environment.

PowerShell interpreted the pasted content as shell input rather than Python source code.

The continuation prompt indicated that PowerShell was waiting for additional input.

### Impact

- Multiple-entity validator implementation was temporarily interrupted.
- The intended Python test execution could not proceed immediately.
- No permanent source-file damage was reported.
- No live API requests were made during the incident.

### Corrective Action

Cancelled the incomplete PowerShell input using:

```text
Ctrl + C
```

Opened the intended Python source file:

```powershell
code .\02_invoice_audit\entity_validator.py
```

Pasted the Python implementation into the VS Code editor and saved the file.

Executed the Python module using the existing virtual environment:

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\entity_validator.py
```

### Verification

The corrected execution produced:

```text
Total cases: 7
Passed: 7
Failed: 0
Live API requests: 0
All multiple-entity checks passed.
```

### Recovery Metrics

| Metric | Result |
|---|---:|
| Multiple-entity test cases | 7 |
| Passed | 7 |
| Failed | 0 |
| Live API requests | 0 |

### Preventive Action

Clearly distinguish between:

- Python source code intended for the VS Code editor.
- PowerShell commands intended for the terminal.
- Markdown documentation intended for documentation files.

Use the following implementation workflow:

```text
Open intended file
        |
        v
Paste source code into editor
        |
        v
Save source file
        |
        v
Execute Python command in terminal
        |
        v
Inspect actual execution output
```

Cancel unexpected PowerShell continuation prompts before entering additional commands.

### STAR-L

**Situation:** Python implementation code was accidentally entered into PowerShell during validator development.

**Task:** Restore the intended development workflow without introducing unnecessary environment changes.

**Action:** Cancelled incomplete terminal input, opened the correct Python file, saved the implementation and executed the validator.

**Result:** All seven multiple-entity validation cases passed without live API requests.

**Learning:** Clearly separating source-code editing from command execution improves development reliability and reduces avoidable workflow interruptions.

---

## 7. INV-OBS-002 - API Connectivity and Authentication Diagnostics

### Observation Details

- Date: 2026-12-19
- Checkpoint: INVOICE-AUDIT-02E.3
- Component: ScaleDown API connectivity
- Category: API integration
- Severity: Informational
- Status: Resolved

### Objective

Verify HTTPS connectivity, endpoint behavior and API authentication before executing live extraction requests.

### Initial Connectivity Check

Executed an unauthenticated HEAD request:

```powershell
curl.exe --head --connect-timeout 10 --max-time 20 https://api.scaledown.ai/v1/models
```

Observed response:

```text
HTTP 403
MissingAuthenticationTokenException
```

The response established that an HTTPS response was received from the target host.

The exact reason for the HEAD request rejection was not independently confirmed.

### Second Connectivity Check

Executed an unauthenticated GET request:

```powershell
curl.exe --include --connect-timeout 10 --max-time 20 https://api.scaledown.ai/v1/models
```

Observed response:

```text
HTTP 401
```

Response body:

```json
{
  "detail": "x-api-key header is required"
}
```

### Root Cause Assessment

The GET request was rejected because the required API authentication header was not supplied.

The HEAD response may have been related to unsupported method or authentication behavior, but this was not conclusively established.

Both requests were intentionally unauthenticated diagnostic probes.

They were not failed live extraction requests.

### Impact

- API authentication remained unverified until the authenticated diagnostic was executed.
- No live extraction request was required to investigate connectivity.
- No API credentials were included in the terminal commands.
- No financial documents were submitted during these probes.

### Corrective Action

Implemented a dedicated authentication diagnostic:

```text
02_invoice_audit/check_api_connection.py
```

The diagnostic:

- Loads the locally configured environment credential.
- Checks whether the credential is configured.
- Sends an authenticated GET request.
- Uses an explicit request timeout.
- Disables automatic redirects.
- Validates the JSON response.
- Checks available extraction models.
- Avoids printing the API credential.

Executed:

```powershell
.\.venv\Scripts\python.exe .\02_invoice_audit\check_api_connection.py
```

### Verification

Observed authenticated diagnostic output:

```text
=== SCALEDOWN API AUTHENTICATION CHECK ===
Environment file: FOUND
API credential: CONFIGURED
API host: https://api.scaledown.ai
HTTP method: GET
HTTP status: 200
Authenticated request: PASSED
Response JSON: VALID
Available model count: 11
Extract model available: True
Extract-1 model available: True
Extraction requests: 0
Credentials printed: No
Status: API AUTHENTICATION CHECK PASSED
```

### Diagnostic Results

| Request | HTTP Status | Outcome |
|---|---:|---|
| Unauthenticated HEAD | 403 | HTTPS response received |
| Unauthenticated GET | 401 | Authentication header requirement confirmed |
| Authenticated GET | 200 | Authentication successful |

### Preventive Action

- Verify the documented API host before live inference.
- Use the appropriate HTTP method.
- Separate connectivity testing from authentication testing.
- Verify authentication before submitting documents.
- Keep credentials in environment variables.
- Never print API keys.
- Use explicit HTTP timeouts.
- Do not disable HTTPS certificate verification.
- Avoid unnecessary live inference requests during diagnostics.

### STAR-L

**Situation:** API connectivity diagnostics returned HTTP 403 and HTTP 401 before live extraction.

**Task:** Establish whether the endpoint was reachable and whether authentication could succeed.

**Action:** Separated unauthenticated connectivity probes from an authenticated model discovery request.

**Result:** Authentication succeeded with HTTP 200, and both Extract model identifiers were available.

**Learning:** Separating network connectivity, HTTP method behavior, authentication and inference simplifies API troubleshooting.

---

## 8. INV-OBS-003 - API Host Compatibility Concern

### Observation Details

- Date: 2026-12-19
- Checkpoint: INVOICE-AUDIT-02A.5 through INVOICE-AUDIT-02E.4B
- Component: Repository-level `sd_client.py`
- Category: API compatibility and regression protection
- Severity: Medium
- Status: Mitigated

### Observed Configuration

The existing shared client contained:

```python
BASE = "https://api.scaledown.xyz"
```

The API host verified through Project 02 authenticated diagnostics was:

```text
https://api.scaledown.ai
```

### Technical Concern

The existing shared client is also used by Project 01.

Changing its base URL directly could introduce compatibility changes affecting an already completed project.

The original host was not independently established to be defective or unavailable.

### Root Cause Assessment

A difference existed between the shared client's configured base URL and the API host verified during Project 02 testing.

The historical reason for the different host configurations was not established.

### Impact

- Project 02 required explicit host verification before live extraction.
- Direct modification of the shared client could create regression risk.
- Live testing was deferred until authentication against the intended host succeeded.

### Corrective Action

Preserved the existing shared client source.

Implemented a temporary process-local host override in:

```text
02_invoice_audit/run_live_extraction.py
```

The implementation follows this pattern:

```python
original_base = sd_client.BASE

try:
    sd_client.BASE = VERIFIED_BASE_URL
    extracted = extract_document(
        document_type,
        sd_client.extract
    )
finally:
    sd_client.BASE = original_base
```

The original base URL is restored after execution, including when an exception occurs inside the protected block.

This approach enabled controlled Project 02 testing without modifying the shared client source.

### Verification

Authenticated API diagnostics returned HTTP 200.

Two controlled live extraction requests were successfully completed.

| Metric | Purchase Order | Invoice |
|---|---:|---:|
| Correctly extracted fields | 6/6 | 7/7 |
| Workflow duration | 10.978 s | 8.710 s |
| Validation issues | 0 | 0 |
| Payment authorized | False | False |

Combined results:

- Successful live extractions: 2/2.
- Correctly extracted fields: 13/13.
- Mean observed workflow duration: 9.844 seconds.
- Shared client source modified: No.
- Credentials printed: No.

Protected-path comparison:

```powershell
git diff --name-status 208d11e -- 01_email_router/ sd_client.py
```

No differences were reported during Day 02 quality inspection.

### Remaining Technical Limitation

The temporary override modifies a module-level variable within the running Python process.

Although the original value is restored, this pattern is not designed for concurrent execution where multiple workflows could access the shared client simultaneously.

The current mitigation is intended only for controlled single-process diagnostics.

### Preventive Action

- Verify API host configuration before integration.
- Avoid unreviewed changes to shared components.
- Maintain compatibility with completed projects.
- Use dependency injection where appropriate.
- Consider configurable client instances for future production-oriented development.
- Execute regression tests before changing shared API configuration.
- Document compatibility decisions and technical debt.

### STAR-L

**Situation:** The existing shared client used a different API host from the host verified during Project 02 testing.

**Task:** Enable live extraction while preserving the completed Project 01 implementation.

**Action:** Verified authentication against the intended host and introduced a temporary process-local host override with restoration.

**Result:** Both live extraction tests succeeded, thirteen required fields were correctly extracted and no protected-path source differences were reported.

**Learning:** Shared-component compatibility should be protected through controlled configuration, explicit verification and regression testing.

---

## 9. Incident and Observation Summary

### Record Counts

| Metric | Count |
|---|---:|
| Total engineering records | 5 |
| Engineering incidents | 2 |
| Technical observations | 3 |
| Critical records | 0 |
| High-severity records | 0 |
| Medium-severity records | 1 |
| Low-severity records | 2 |
| Informational records | 2 |
| Resolved records | 3 |
| Mitigated records | 1 |
| Non-blocking records | 1 |

### Engineering Incident Resolution

Both development workflow incidents were resolved.

No critical or high-severity incidents were reported.

No unresolved incident currently blocks the implemented extraction foundation.

The API host configuration remains a documented technical limitation requiring a more robust configuration approach before concurrent or production-oriented execution.

---

## 10. Quality and Recovery Evidence

| Engineering Control | Observed Result |
|---|---|
| Python compilation | Exit code 0 |
| Offline automated tests | 67/67 reported passed |
| Multiple-entity recovery tests | 7/7 passed |
| API authentication | HTTP 200 |
| Successful live extraction tests | 2/2 |
| Correctly extracted fields | 13/13 |
| Extraction validation issues | 0 |
| Project 01 protected-path differences | None reported |
| Shared client source differences | None reported |
| Tracked environment files | None reported |
| README whitespace errors | None reported |
| Payments authorized | 0 |

The seven multiple-entity recovery tests are included within the cumulative 67 offline test cases and must not be counted again.

Final consolidated regression testing and configured secret-content scanning passed.

---

## 11. Security and Financial Safety Assessment

During the recorded development activities:

- Synthetic financial documents were used.
- No real customer financial records were reported processed.
- API credentials were not reported printed.
- Environment files were confirmed as ignored.
- No tracked environment files were detected.
- No payment authorization occurred.
- No protected Project 01 source differences were reported.
- No shared-client source differences were reported.

These observations do not replace a comprehensive security audit.

A configured secret-content scan inspected 15 project files and detected zero credential matches.

---

## 12. Lessons Learned

### Development Workflow

Clearly distinguish executable shell commands, Python source code and Markdown documentation.

### API Integration

Investigate connectivity, authentication, HTTP method behavior and inference separately.

### Version Control

Understand informational Git warnings before changing repository or global configuration.

### Shared Component Management

Preserve existing project functionality when introducing new API integration requirements.

### AI Reliability

Validate AI-generated responses independently and preserve original extracted values and evidence.

### Financial Safety

Separate extraction readiness from financial correctness and payment authorization.

### Engineering Documentation

Record actual execution evidence, distinguish confirmed root causes from assumptions and document unresolved technical limitations.

---

## 13. Outstanding Engineering Actions

- [x] Execute final consolidated offline regression tests.
- [x] Perform secret-content scanning.
- [x] Complete Day 02 documentation verification.
- [ ] Selectively stage approved Project 02 files.
- [ ] Commit Day 02 changes.
- [ ] Push changes to the remote repository.
- [ ] Verify local and remote commit synchronization.
- [ ] Consider a consistent repository-level line-ending policy.
- [ ] Improve shared API host configuration before concurrent execution.
- [ ] Validate exact source-offset alignment in a future milestone.
- [ ] Implement deterministic financial reconciliation.

---

## 14. Record Maintenance Policy

Future incidents and observations should include:

- Unique record identifier.
- Date and development checkpoint.
- Affected component.
- Severity and status.
- Observed error or warning.
- Confirmed root cause or clearly identified hypothesis.
- Business or technical impact.
- Corrective action.
- Actual verification evidence.
- Preventive action.
- Remaining technical limitations.
- STAR-L learning summary where applicable.

Incident resolution must be supported by actual verification rather than assumed successful execution.

Sensitive credentials and real financial information must never be included in this document.

---

## 15. Author

**Nikhila**

AICONIC - ScaleDown AI Build Cast

GitHub: https://github.com/morthanikhila

Project repository: https://github.com/morthanikhila/scaledown-video-lab

---

**Engineering principle:** Identify the problem, establish the root cause, implement a controlled correction, verify the result and document the learning.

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

## INV-INC-003 - Git Pager Input Interruption

- Date: 2026-12-19
- Checkpoint: INVOICE-AUDIT-02G.2
- Severity: Low
- Status: Resolved
- Category: Developer tooling

### Context

Git displayed staged change statistics through its pager.
Subsequent command input occurred while the pager was active.

### Root Cause

The original Git verification command omitted --no-pager.
Accidental pager input is the suspected cause of an
unexpected untracked file. The exact pager operation
was not independently verified.

### Impact

One unexpected untracked file of 1007 bytes appeared.
The file was not included in the staged commit.

### Corrective Action

- Exited the Git pager.
- Used --no-pager for subsequent verification.
- Inspected the unexpected file metadata.
- Executed guarded, non-destructive file relocation.
- Verified the resulting Git status.

### Verification

- Intended staged files: 13
- Visible unexpected untracked files: 0
- Unstaged modifications: None reported
- Protected components: Previously verified unchanged

### Preventive Action

Use git --no-pager for automated verification commands.
Confirm the PowerShell prompt before pasting commands.
Inspect unexpected files before performing remediation.
Avoid broad destructive Git cleanup commands.

### STAR-L

Situation: Git pager interaction interrupted repository
verification and an unexpected file appeared.

Task: Restore repository cleanliness while preserving
the intended staged changes.

Action: Inspected file metadata, used guarded relocation
and verified Git status.

Result: All 13 intended staged files remained present,
with no unexpected untracked files visible.

Learning: Terminal execution context must be verified
before entering commands.



---

## Day 03 - Engineering Observations and Quality Gate

### Scope

Deterministic financial reconciliation, business
validation, extraction integration, source evidence
preservation, and offline acceptance verification.

Development baseline:

    8f836a362ea1e6fdca7b532aa470fb7cb69e986d

### Observation D03-OBS-001 - Regression Count Interpretation

**Classification:** Engineering measurement observation

**Status:** Resolved

#### Context

The initial Day 03 regression estimate assumed that
the previously reported 67 offline validation cases
represented 67 independently discovered unittest
test methods.

The first financial normalization regression instead
reported 29 discovered test methods.

#### Root Cause

The initial estimate used a previous validation
case count without confirming that its counting
method matched unittest discovery.

Individual validation cases, parameterized subtests,
standalone validation scripts, and discovered test
methods are not necessarily equivalent measurement units.

The exact composition of the earlier case count
was not independently re-established during Day 03.

#### Impact

The anticipated regression count was inaccurate.

No regression failure was observed in the supplied
financial normalization verification output.

#### Corrective Action

- Record discovered unittest test methods separately.
- Distinguish expected counts from observed counts.
- Avoid combining incompatible testing metrics.
- Use actual terminal summaries as documentation evidence.

#### Verification

| Checkpoint | Verified Test Methods |
|---|---:|
| Day 03B | 29 |
| Day 03E.1 | 56 |
| Day 03G.1 | 67 |

Final observed regression result:

    Ran 67 tests in 0.197s

    OK

#### Preventive Action

Every reported test metric must identify its counting
method, execution scope, and verification source.

---

### Observation D03-OBS-002 - Financial Precision Control

**Classification:** Preventive engineering control

**Status:** Implemented and verified

#### Context

Financial calculations require exact decimal
representation and predictable arithmetic behavior.

Binary floating-point representation can introduce
precision differences in currency calculations.

#### Corrective Action

- Normalize financial inputs using Decimal.
- Reject unsupported financial formats.
- Reject float inputs for financial normalization.
- Reject non-finite financial values.
- Prevent silent currency rounding.
- Establish explicit local arithmetic precision.
- Serialize Decimal values as JSON strings.

#### Verification

The regression suite includes financial normalization,
exact decimal arithmetic, independent arithmetic
precision, and JSON serialization tests.

The synthetic invoice discrepancy was correctly
identified as USD 20.00.

#### Preventive Action

Do not introduce floating-point conversion into
financial normalization, reconciliation, or
financial JSON serialization.

---

### Observation D03-OBS-003 - Duplicate Discrepancy Interpretation

**Classification:** Financial reporting safeguard

**Status:** Implemented and documented

#### Context

The synthetic invoice contains a stated total of
USD 380.00 against a calculated total and purchase
order total of USD 360.00.

Two independent validation controls identify
the discrepancy.

#### Risk

Summing both exception differences would incorrectly
represent the underlying discrepancy as USD 40.00.

#### Corrective Action

Preserve separate exception codes for arithmetic
validation and purchase order comparison.

Document that both exception codes refer to the
same USD 20.00 discrepancy in this synthetic scenario.

#### Verification

Acceptance scenario S02 verifies:

- Calculated invoice total: USD 360.00.
- Financial exception count: 2.
- Difference per exception: USD 20.00.
- Human review required: True.
- Payment authorized: False.

#### Preventive Action

Do not aggregate exception amounts without
establishing whether they represent independent
financial exposures.

---

### Observation D03-OBS-004 - Extraction Safety Gate

**Classification:** AI reliability and financial safety

**Status:** Implemented and verified

#### Context

Financial reconciliation must not operate on
missing, conflicting, unsupported, or low-confidence
extracted values.

#### Corrective Action

Reuse the existing Day 02 validate_document()
pipeline as the mandatory integrated entry gate.

Execute reconciliation only when both documents
satisfy the extraction validation contract.

Preserve extraction issues and original source
evidence when reconciliation is blocked.

#### Verification

Three acceptance scenarios were correctly blocked:

- Missing unit price.
- Low-confidence extraction.
- Conflicting extracted totals.

The integrated regression suite also verifies
that the audit function is not called when selected
extraction validation failures occur.

#### Preventive Action

Do not bypass the extraction validation pipeline
when integrating the future dashboard.

---

### Observation D03-OBS-005 - Duplicate Invoice History Reliability

**Classification:** Business control safeguard

**Status:** Implemented and verified

#### Context

Invoice identifiers may be reused by different
suppliers.

An unavailable invoice history does not establish
that an invoice is unique.

#### Corrective Action

Use a supplier-scoped normalized invoice identity.

Distinguish the following duplicate outcomes:

- DUPLICATE_CANDIDATE
- NO_MATCH_IN_HISTORY
- NOT_VERIFIED

Preserve matching historical records as evidence.

Route unavailable or invalid history to human review.

#### Verification

Regression and acceptance coverage includes
duplicate invoice candidates, supplier-scoped
identity, invalid history records, and unavailable
invoice history.

#### Remaining Limitation

The current implementation uses caller-supplied
synthetic history rather than a persistent,
concurrency-safe invoice database.

---

### Day 03 - Final Offline Quality Gate

| Verification | Observed Result |
|---|---|
| Offline unittest regression | 67/67 passed |
| Regression execution duration | 0.197 seconds |
| Acceptance scenarios | 10/10 passed |
| Acceptance pass rate | 100.00% |
| Extraction blocked | 3 |
| Human-review routes | 10/10 |
| Automatic payment authorizations | 0 |
| Mean offline workflow duration | 4.169 ms |
| Median offline workflow duration | 4.119 ms |
| Maximum offline workflow duration | 5.450 ms |
| Live API requests during acceptance run | 0 |
| Existing tracked files before documentation | Unchanged |

### Measurement Limitations

The reported workflow durations represent one
observed local execution of ten synthetic acceptance
scenarios.

The measurements include validation, applicable
reconciliation, JSON serialization, and parsing.

They exclude live extraction, network latency,
and dashboard rendering.

The acceptance pass rate represents agreement with
predefined synthetic scenario expectations and
must not be presented as production model accuracy.

### STAR-L Engineering Summary

**Situation**

The Day 02 extraction pipeline could identify and
validate document fields but required deterministic
financial and business controls.

**Task**

Implement a reliable reconciliation layer that
detects invoice discrepancies without introducing
automatic financial authorization.

**Action**

Implemented Decimal normalization, arithmetic
validation, purchase order comparison, supplier
validation, duplicate detection, PO reference
validation, extraction integration, and
evidence-preserving JSON serialization.

**Result**

Verified 67 offline unittest test methods and
10 synthetic acceptance scenarios.

All acceptance scenarios required human review.

No automatic payment authorizations occurred.

**Learning**

AI extraction reliability and financial correctness
are separate engineering concerns.

Deterministic validation, explicit safety gates,
accurate measurement definitions, and traceable
source evidence are essential for reliable
AI-assisted financial workflows.

### Outstanding Engineering Actions

- Complete Day 03 documentation integrity checks.
- Verify Git staging scope and credential exclusion.
- Commit and push the Day 03 implementation.
- Integrate the audit pipeline with Streamlit.
- Validate dashboard presentation and review controls.
- Prepare the recorded technical demonstration.

<!-- DAY-04-INCIDENT-CLOSEOUT -->

---

## Day 04: Dashboard Engineering Incident Closeout

### INV-04A-001: Regression Import Resolution

Status: Resolved.

Context:

Running the backend regression suite from the repository root
produced import failures for project-local modules.

Root cause:

The project directory was not available in the module search
path for the selected test invocation.

Corrective action:

Temporarily configured PYTHONPATH to include the invoice audit
project directory and repository root.

Restored the original environment variable in a finally block.

Verification:

All 67 existing backend test methods passed after the correction.

Preventive control:

Use the documented PowerShell regression command with explicit
project paths and environment restoration.

### INV-04E-4-001: Audit Export Scope Error

Status: Resolved.

Context:

The export renderer was initially invoked from a function that
did not have access to the selected scenario variable.

Root cause:

The export call was placed in the audit result rendering scope
instead of the audit execution scope.

Corrective action:

Moved the export renderer invocation to the execution function,
where both the current scenario and audit result are available.

Verification:

Validated ten scenario exports, three blocked extraction reports,
unsafe export rejection, exact Decimal serialization, and stale
export cleanup.

Browser downloads were also verified for S01, S02, and S04.

Preventive control:

Keep scenario-dependent rendering within a scope that explicitly
receives the selected scenario and associated audit result.

### INV-04F-4C-001: Windows Network Interception Failure

Status: Resolved through test-boundary correction.

Environment:

- Windows
- Python 3.13.3
- Streamlit 1.68.0

Observed symptom:

The initial network interception test failed during Streamlit
AppTest execution.

The supplied traceback included an asyncio ProactorEventLoop
cleanup error reporting a missing `_ssock` attribute.

Probable root cause:

The test globally intercepted Python socket connection methods
while Streamlit reran the application.

This likely interfered with legitimate internal Windows
asyncio socket initialization.

The original initiating exception was not captured in the
supplied traceback, so the exact causal sequence remains
provisional.

The failure did not establish that the audit application
attempted an external API request.

Corrective action:

Restricted socket interception to direct execution of the
audit function.

Removed Streamlit widget interactions and reruns from the
network interception scope.

Retained separate UI-level failure recovery tests.

Intercepted methods:

- socket.socket.connect
- socket.socket.connect_ex
- socket.create_connection

Verification:

The corrected test executed all ten synthetic scenarios and
asserted that none of the intercepted methods were called.

The subsequent complete regression suite passed all 85 tests
in an observed 11.464 seconds.

The final expanded regression suite contains 91 test methods.

Preventive control:

Mock dependencies at the narrowest appropriate execution
boundary.

Avoid globally intercepting framework infrastructure during
application initialization or UI reruns.

Limitation:

This test does not establish operating-system-level network
isolation, browser network isolation, or interception of every
possible networking mechanism.

### Final Day 04 Verification Summary

Date: 2026-12-26.

| Control | Verified result |
|---|---|
| Backend regression inventory | 67 test methods |
| Dashboard regression inventory | 24 test methods |
| Complete regression inventory | 91 test methods |
| Unique synthetic scenarios | 10 |
| Measured audit executions | 100 |
| Expected outcomes matched | 100 |
| Mandatory human-review flags | 100 |
| Automatic payment authorizations | 0 |
| JSON reports validated | 100 |
| Median local audit latency | 3.644 ms |
| P95 local audit latency | 5.876 ms |
| Existing tracked files before documentation | Unchanged |
| Root .env protection | Ignored and untracked |
| PYTHONPATH restoration | Passed |

### Engineering Lessons

1. AI extraction must not be treated as verified financial truth.
2. Deterministic validation must precede reconciliation.
3. Monetary calculations require exact decimal arithmetic.
4. Human-review requirements must be enforced as invariants.
5. Failed execution must invalidate stale financial evidence.
6. Test infrastructure can introduce failures unrelated to
   application business logic.
7. Dependency mocking must respect runtime boundaries.
8. Synthetic measurements must disclose workload and timing scope.
9. Passing tests do not establish production readiness.
10. Financial evidence exports must not be represented as payment
    authorization or completed human review.

### INV-04G-001: Documentation EOF Whitespace

Status: Resolved.

Context:

The Day 04 documentation append operation introduced extra
blank lines at the end of README.md and INCIDENT_LOG.md.

Detection:

The git diff --check quality gate reported new blank lines
at EOF and stopped the documentation verification.

Corrective action:

Normalized the trailing whitespace using byte-level Python
file operations while preserving internal document content.

Verification:

The documentation marker checks and Git whitespace checks
passed. Protected backend components and the verified
Streamlit dashboard remained unchanged.

Preventive control:

Normalize appended documentation to exactly one final
newline before executing Git whitespace validation.

The LF-to-CRLF Git warnings were non-blocking and did not
require changes to repository configuration.
