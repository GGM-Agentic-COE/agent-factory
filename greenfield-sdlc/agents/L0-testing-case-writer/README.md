# L0-testing-case-writer

## Purpose
Generate a grounded, traceable suite of atomic positive and negative test cases (`test-case.json` and per-Feature `<FeatureID>-test-cases.feature` files) solely on the basis of supplied Jira Test Scenarios, using Jira Feature data strictly as supporting context and per-Feature grouping without inventing behaviour or retrieving a PRD.

## What does it do?
- **Accepts:** Jira Test Scenarios (`{{ira-test-scenario-issueId-list}}`), Jira Features (`{{jira-source-issue-id}}`), the Test Strategy document from Confluence, and the Test Case Best Practices KB (`kb-test-case-authoring-standards.md`) from GitHub.
- **Produces:** `AgentOutput` (`content.type = test_case_artifacts`, `schema_version = 1.1`) referencing `test-case.json` and one `<FeatureID>-test-cases.feature` per supplied Feature (ascending key order) stored in S3 under `<workflow_execution_id>`.
- **Enforces Scenario-only basis & traceability:** Maps each Scenario via `source-<KEY>` and `level-*` (`level-feature`, `level-task`, `level-api`), enforces `Integration Point` presence for `level-api`, populates `source_test_scenario_ids` on every case, and enforces verbatim `source_references` citations (`<= 20%` drop threshold).
- **Decides representation & renders Gherkin:** Assigns `manual` (human/compliance/visual/exploratory checks and executable step cases lacking a programmatic oracle, even with `automation_status = "needs_clarification"`), `cucumber` (automatable deterministic GWT cases, forcing `level-api` → `cucumber`), or `review` (only for source contradictions or missing state/action/outcome preventing executable steps) per Best Practices KB §12.3, caps negative cases at 25 in priority order, adds `@feature | @task | @api` level tags, and renders only `cucumber` cases into per-Feature `.feature` files (or Feature-line-only when 0 `cucumber` cases).

## How does it work?
1. Generates a fresh `workflow_execution_id` (`wf-<uuid>`) for the workflow run and a fresh `execution_id` (`exec-<uuid>`).
2. Fetches Jira Features and Jira Test Scenarios in batched Jira Reader calls, retrieves the Test Strategy from Confluence, and retrieves the Best Practices KB from GitHub.
3. Validates source availability, `source-<KEY>` and `level-*` labels, and `Integration Point` keys for `level-api` scenarios; returns `INSUFFICIENT_CONTEXT` if required inputs or labels are missing.
4. Generates positive and supported negative cases on the basis of the supplied Scenarios (bounded by contextual Feature rules, constraints, boundaries, NFRs, and tagged compliance clauses), validates citations, orders deterministically, assigns `TC-001, TC-002, ...`, and decides `test_representation`.
5. Composes `test-case.json`, renders each `<FeatureID>-test-cases.feature`, writes all artifacts to S3 under `folder_name = <workflow_execution_id>`, runs mechanical self-checks, and returns coverage metadata and confirmed storage locations in `AgentOutput`.

## Input
- **Source:** Jira (Test Scenarios and contextual parent Features), Confluence (Test Strategy document), and GitHub (`kb-test-case-authoring-standards.md`).
- **Required runtime parameters:**
  - `{{jira-source-issue-id}}` — List of Jira Feature issue keys (supporting context and `.feature` grouping only)
  - `{{ira-test-scenario-issueId-list}}` — List of Jira Test Scenario issue keys (generation basis)
  - `{{confluence-test-strategy-page-id}}` — Confluence page ID of the Test Strategy document
  - `{{test_case_best_practices_github_folder_name_string_true}}` — GitHub folder location of the Test Case Best Practices KB
  - `{{test_case_best_practices_github_repository_name_string_true}}` — GitHub repository containing the Test Case Best Practices KB
  - `{{test_case_best_practices_github_branch_name_string_true}}` — GitHub branch containing the Test Case Best Practices KB
- **Optional runtime parameters:** None (does not accept `workflow_execution_id` or a PRD).

## Output
- **Type:** `test_case_artifacts` (`schema_version = 1.1`)
- **Artifacts:** `test-case.json` and one `<FeatureID>-test-cases.feature` per Feature written to S3 (`folder_name = <workflow_execution_id>`), returned in `content.artifacts` (never inline in JSON).
- **Metadata:** `input_summary` (`scenario_issue_keys`, `feature_issue_keys`, `test_strategy_page_id`, `best_practices_source`), `items` (`source_inventory`, `untestable_nfrs`, `uncovered_clauses`, `dropped_citations`, `coverage_summary`), and `workflow_execution_id` / `execution_id`.
- **Summary:** Concise `execution_summary` (max 30 words) covering case counts by `path_type` and `test_representation`, coverage gaps, negative-cap removals, untestable NFRs, conflicts, and tool/S3 outcomes.

## Composition
```text
agents/L0-testing-case-writer/
├── evaluation.md
├── spec.yaml
└── README.md
prompts/L0-testing-case-writer/
└── instructions.md
```
