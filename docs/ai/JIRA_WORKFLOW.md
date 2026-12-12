# GMS – Jira Workflow and Requirement Traceability

## 1. Purpose and Scope

Use this workflow for Jira-driven requirements, from initial context discovery to implementation approval. AGENTS.md governs permissions and implementation rules. OUTPUT_STANDARDS.md governs formal output.

## 2. Logical Work Item Model

| Work item | Role |
| --- | --- |
| Epic | Product or initiative context |
| Feature | Business need, expected behavior and scope supplied by the Product Owner |
| Analysis Task | Analyst's technical analysis and solution design |
| Requirement | Implementation scope and acceptance criteria |
| Subtask | A narrower piece of work, where applicable |

This is a logical model, not an assumption about Jira's native hierarchy. Tasks and Requirements may share an Epic and be associated with a Feature using custom issue links. Identify analysis Tasks by their content and relationship, not merely by their issue type.

## 3. Trigger and Access

- Accept a Jira work item URL or key. A URL or key alone starts read-only analysis, not implementation.
- Use Atlassian MCP and its actually available read tools. Resolve the Jira site and issue key; do not guess the site if ambiguous.
- Do not request credentials in chat, bypass permissions or write to Jira as part of retrieval.
- If MCP is unavailable or access is denied, report the exact limitation. Do not substitute invented issue content.

## 4. Context Discovery

1. Retrieve the entry work item, including key, type, summary, description, status, acceptance criteria, parent, issue links, relevant comments and accessible attachments where available.
2. Follow parent links to relevant ancestors. Identify the associated Feature and Epic from actual hierarchy or issue links.
3. Follow relevant issue links in both directions. Recognize `related to feature` and `belongs to feature`, including the configured inverse descriptions; inspect actual link types and directions rather than assuming these labels are exact or interchangeable.
4. From the associated Feature, discover relevant Analysis Tasks and Requirements, including items not directly linked to the entry item. Check relevant child items and dependency links. Retrieve full content of each relevant item, not just its summary.
5. Where default results omit parent, links or comments, request the supported fields or use available search/JQL and comment retrieval tools. Use the actual configured link type in queries. An absent field is not evidence that no relationship exists.
6. Identify prerequisites, dependency statuses and other related requirements that could affect the approved scope. Do not traverse unrelated Features or every issue under an Epic.
7. Track visited issue keys, deduplicate results and avoid circular traversal. If several Features or analysis variants are plausible, report the ambiguity rather than selecting silently.
8. Record retrieved keys, types, statuses, relationship paths and missing or inaccessible context. Distinguish an empty relationship confirmed by a successful query from an unverified relationship.

Do not declare context complete if relevant queries failed, were truncated or required fields were unavailable. Request missing material context before implementation.

## 5. Requirement Validation

Compare the Feature's business intent, Analysis Task's proposed solution, implementation Requirement and acceptance criteria with the existing architecture, source code, API contracts and data model.

- Map relevant Feature obligations to the analysis decisions and implementation requirements/ACs. Distinguish obligations allocated to other Requirements from genuinely missing coverage; do not expand the current scope to the entire Feature.
- Identify contradictory requirements, missing business rules, incomplete coverage, untestable or inconsistent ACs, unrequested functionality, feasibility and architectural issues, dependency risks and backward compatibility risks.
- Check API methods, paths, request/response schemas, status codes and error behavior where relevant; inspect persistence, constraints, migrations and data integrity where relevant.
- Identify affected components, application layers and regression risks.
- Cite concrete Jira keys and relevant source sections or repository paths. Distinguish confirmed facts, assumptions, unknowns and recommendations.
- Comments and issue statuses may provide context but do not by themselves establish approved business requirements or authorize implementation.

## 6. Findings and Decision Gates

- BLOCKER: conflicting business behavior, missing essential decision, inaccessible essential context or an infeasible solution. Stop the affected implementation.
- MAJOR: material risk or specification gap requiring analyst decision before the affected scope can proceed.
- MINOR: non-blocking deficiency that does not change required behavior.
- INFO: observation or optional improvement.

Do not silently resolve conflicting requirements or automatically prioritize technical analysis over business intent. Describe alternatives, consequences and the decision required. Never invent business rules. If a finding affects the whole requirement, block the whole requirement; partial implementation requires explicit approval of the reduced scope.

Use the following review conclusions:

- READY FOR APPROVAL: sufficient verified context, no unresolved blocking or major decision affecting the proposed scope, plan available. This is not implementation approval.
- CLARIFICATION REQUIRED: unresolved decision or missing evidence prevents approval of the affected scope.
- BLOCKED: implementation cannot proceed because of a blocking inconsistency, missing essential access/context or technical obstacle.

## 7. Pre-implementation Workflow

1. Retrieve and validate Jira context (sections 3–5).
2. Inspect the repository read-only and assess impacts and compatibility.
3. Produce the Requirement Review (RR). Include traceability and findings.
4. If clarification is needed, produce a Clarification Request (CR). A tentative plan may be shown as conditional, never as approved.
5. If ready, produce an Implementation Plan (IP) covering scope, affected layers, API/data changes, steps, dependencies and testing strategy.
6. Await explicit human approval. Do not change files, branches or data during the review.
7. On approval, implement only the agreed scope under AGENTS.md. Revalidate material changes to requirements before proceeding.
8. Execute developer tests and produce an Implementation Report (IR), with Test Report (TR) detail when appropriate. Keep human acceptance separate from developer testing.
9. Commit, push, create PR or merge only under the distinct authorization rules in AGENTS.md.

## 8. Jira Write Policy

Read by default. Jira comments, transitions, links and edits require explicit human approval for the relevant action. Do not close a requirement based solely on implementation or developer test success.
