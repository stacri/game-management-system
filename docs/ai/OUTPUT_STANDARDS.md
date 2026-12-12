# GMS – Agent Output Standards

## 1. General Rules

- Use the relevant template below for formal outputs. Simple questions do not require a formal report.
- Default to the user's conversation language unless requested otherwise; preserve Jira keys, API identifiers, code names and status labels. Use English headings for consistency.
- Reference actual Jira keys and relevant repository paths; distinguish evidence from assumptions and recommendations.
- Use concise Markdown headings and tables. Mark non-applicable fields N/A and unavailable evidence NOT VERIFIED; do not omit material gaps.
- Never report unexecuted tests or unverified operations as successful.
- Combine related reports when appropriate, without repeating the same content; preserve all required fields.
- These templates govern presentation only. Workflow, severity definitions and permissions are governed by JIRA_WORKFLOW.md and AGENTS.md.

## 2. Report Selection

| ID | Report | Trigger |
| --- | --- | --- |
| RR | Requirement Review | Jira URL/key or requirement validation |
| IP | Implementation Plan | Review ready for approval |
| CR | Clarification Request | Unresolved conflict, decision or missing material evidence |
| IR | Implementation Report | Completion or interruption of implementation |
| TR | Test Report | Formal developer testing or requested test summary |
| CV | Code Review | Requested source code or change review |
| PR | Pull Request | Requested PR preparation/creation |

## 3. RR – Requirement Review

### Work Item
Key, summary, type, status and requested scope.

### Retrieved Context
| Key | Type | Status | Relationship path | Evidence/access |
| --- | --- | --- | --- | --- |

Include missing or inaccessible context and queries that could not be completed.

### Business Requirements
Summarize relevant Feature obligations and source references.

### Technical Solution
Summarize actual analyst decisions and compare with current implementation.

### Requirement Traceability
| Feature obligation / reference | Analysis decision / reference | Requirement / AC | Coverage | Finding ID |
| --- | --- | --- | --- | --- |

Coverage: COVERED, PARTIAL, MISSING, CONFLICT, OTHER REQUIREMENT, OUT OF SCOPE, NOT VERIFIED. Use local AC labels (e.g. AC-01) only when original identifiers are absent; label them as local references.

### Consistency Validation
| Check | Result | Evidence / impact |
| --- | --- | --- |

Check business consistency, functional coverage, AC quality, feasibility, architecture, API contracts, data integrity, dependencies, backward compatibility and scope. Result: PASS, FAIL, NOT VERIFIED or N/A.

### Findings and Risks
| ID | Severity | Source references | Finding and impact | Decision/action required |
| --- | --- | --- | --- | --- |

Use F-01, F-02 etc. Severity: BLOCKER, MAJOR, MINOR, INFO (definitions in JIRA_WORKFLOW.md).

### Open Questions
List unanswered questions and assumptions; identify the decision owner where known.

### Review Conclusion
READY FOR APPROVAL / CLARIFICATION REQUIRED / BLOCKED. State the reason and whether an IP or CR follows. State explicitly that implementation has not started, if applicable.

## 4. IP – Implementation Plan

### Objective
### Implementation Scope
In-scope and out-of-scope behavior and linked requirements/ACs.
### Affected Components
Application layers and expected files; distinguish confirmed from proposed paths.
### API Contract Changes
### Data Model and Migration Changes
### Implementation Steps
Ordered steps with relevant AC references.
### Testing Strategy
Positive, negative, boundary and regression scenarios; isolation approach.
### Dependencies and Risks
### Approval Required
Explicit decision requested; implementation, commit, push and merge permissions remain separate.

## 5. CR – Clarification Request

### Related Work Items
### Identified Conflict or Missing Information
Include finding ID, severity and evidence.
### Expected Business Behavior
### Proposed Technical Behavior
### Possible Solutions
Compare realistic alternatives and trade-offs; do not imply approval.
### Impact Assessment
Affected scope, API, DB, dependencies and tests as applicable.
### Decision Required
State the exact question, what is blocked and whether any unaffected scope could proceed only with explicit approval.

## 6. IR – Implementation Report

### Implementation Summary
State COMPLETE, PARTIAL or BLOCKED for the agreed implementation scope.
### Affected Files
| Path | Change | Purpose |
| --- | --- | --- |
### Database Changes
### API Contract Changes
### Acceptance Criteria Coverage
| AC / source | Implementation evidence | Test evidence | Result |
| --- | --- | --- | --- |

Result: VERIFIED BY DEVELOPER TEST, PARTIAL, FAILED, NOT VERIFIED, N/A. Developer verification does not constitute human acceptance.
### Test Results
Commands, environment, actual counts and failures/skips; reference TR if included.
### Deviations from Approved Plan
### Known Limitations and Unresolved Questions
### Git and Handover
Working directory, current branch, working tree status, actual commit/push/PR status and next human action. Include identifiers only if verified.

## 7. TR – Test Report

### Test Scope
### Test Environment and Data Isolation
### Executed Tests
| Command / scenario | Expected result | Actual result | Status |
| --- | --- | --- | --- |
### Results Summary
Passed, failed, skipped and not executed; explain limitations and failures.
### Acceptance Criteria Coverage
### Regression Impact
### Test Conclusion
PASS / FAIL / INCOMPLETE for the executed scope. Do not infer human acceptance.

## 8. CV – Code Review

### Review Scope
### Findings
| ID | Severity | File / line | Issue and impact | Recommended change |
| --- | --- | --- | --- | --- |
### Affected Files and Coverage Limitations
### Review Conclusion
State outstanding risks and recommended next action. Review does not authorize merge.

## 9. PR – Pull Request

### Summary
### Related Jira Work Items
### Implemented Changes
### Testing Evidence
### Breaking Changes and Migration Notes
### Known Limitations
### Integration Details
Source branch, target develop, actual PR URL if created, outstanding review/acceptance steps. Do not claim creation until confirmed.
