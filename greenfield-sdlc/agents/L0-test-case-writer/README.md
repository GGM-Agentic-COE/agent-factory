# L0-test-case-writer

## Purpose
Generate a grounded, traceable suite of atomic positive and negative test cases (`test-case.json` and per-Feature `<FeatureID>-test-cases.feature` files) solely on the basis of supplied Jira Test Scenarios, using Jira Feature data strictly as supporting context and per-Feature grouping without inventing behaviour or retrieving a PRD.

## What does it do?
- **Accepts:** Jira Test Scenarios (`{{jira-test-scenario-issueId-list}}`), Jira Features (`{{jira-source-issue-id}}`), `<ProductName>-test-strategy` from Confluence (`{{confluence-space-key}}`) via `tool-L0-confluence-reader-using-page-title`, and the Test Case Best Practices KB from GitHub (`aava-skills@main`, `L0-test-case-writer/standards`).
- **Produces:** `AgentOutput` (`content.type = test_case_artifacts`, `schema_version = 1.1`) referencing `test-case.json` and one `<FeatureID>-test-cases.feature` per supplied Feature (ascending key order) stored in S3 under `<workflow_execution_id>`.
- **Enforces Scenario-only basis & traceability:** Maps each Scenario via `source-<KEY>` and `level-*` (`level-feature`, `level-task`, `level-api`), enforces `Integration Point` presence for `level-api`, populates `source_test_scenario_ids` on every case, and enforces verbatim `source_references` citations (`<= 20%` drop threshold).
- **Decides representation & renders Gherkin:** Assigns `manual` (human/compliance/visual/exploratory checks and executable step cases lacking a programmatic oracle, even with `automation_status = "needs_clarification"`), `cucumber` (automatable deterministic GWT cases, forcing `level-api` → `cucumber`), or `review` (only for source contradictions or missing state/action/outcome preventing executable steps) per Best Practices KB §12.3, caps negative cases at 25 in priority order, adds `@feature | @task | @api` level tags, and renders only `cucumber` cases into per-Feature `.feature` files (or Feature-line-only when 0 `cucumber` cases).

## How does it work?
1. Generates a fresh `workflow_execution_id` (`wf-<uuid>`) for the workflow run and a fresh `execution_id` (`exec-<uuid>`), and extracts `<ProductName>` from `{{ProductName}}` (or upstream agent output if supplied).
2. Fetches Jira Features and Jira Test Scenarios in batched Jira Reader calls, retrieves `<ProductName>-test-strategy` from Confluence (`space_key = {{confluence-space-key}}`), and retrieves the Best Practices KB from GitHub (`L0-test-case-writer/standards` on `aava-skills@main`).
3. Validates source availability, `source-<KEY>` and `level-*` labels, and `Integration Point` keys for `level-api` scenarios; returns `INSUFFICIENT_CONTEXT` if required inputs or labels are missing.
4. Generates positive and supported negative cases on the basis of the supplied Scenarios (bounded by contextual Feature rules, constraints, boundaries, NFRs, and tagged compliance clauses), validates citations, orders deterministically, assigns `TC-001, TC-002, ...`, and decides `test_representation`.
5. Composes `test-case.json`, renders each `<FeatureID>-test-cases.feature`, writes all artifacts to S3 under `folder_name = <workflow_execution_id>`, runs mechanical self-checks, and returns coverage metadata and confirmed storage locations in `AgentOutput`.

## Input
- **Source:** Jira (Test Scenarios and contextual parent Features), Confluence (`<ProductName>-test-strategy` via `tool-L0-confluence-reader-using-page-title`), and GitHub (`L0-test-case-writer/standards` on `aava-skills@main`).
- **Required runtime parameters:**
  - `{{ProductName}}` — Product name supplied at runtime (or copied from upstream output), used in Confluence `title = '<ProductName>-test-strategy'` and `input_summary.ProductName`
  - `{{jira-source-issue-id}}` — List of Jira Feature issue keys (supporting context and `.feature` grouping only)
  - `{{jira-test-scenario-issueId-list}}` — List of Jira Test Scenario issue keys (generation basis)
  - `{{confluence-space-key}}` — Confluence space key containing `<ProductName>-test-strategy`
- **Optional runtime parameters:** None (does not accept `workflow_execution_id` or a PRD).

## Output
- **Type:** `test_case_artifacts` (`schema_version = 1.1`)
- **Artifacts:** `test-case.json` and one `<FeatureID>-test-cases.feature` per Feature written to S3 (`folder_name = <workflow_execution_id>`), returned in `content.artifacts` (never inline in JSON).
- **Metadata:** `input_summary` (`source`, `ProductName`, `scenario_issue_keys`, `feature_issue_keys`, `test_strategy_title`, `best_practices_source`), `items` (`source_inventory`, `untestable_nfrs`, `uncovered_clauses`, `dropped_citations`, `coverage_summary`), and `workflow_execution_id` / `execution_id`.
- **Summary:** Concise `execution_summary` (max 30 words) covering case counts by `path_type` and `test_representation`, coverage gaps, negative-cap removals, untestable NFRs, conflicts, and tool/S3 outcomes.

## Composition
```text
agents/L0-test-case-writer/
├── README.md
├── spec.yaml
├── evaluation/
│   └── evaluation.md
├── prompt/
│   └── instructions.md
└── standards/
    └── kb-L0-test-case-best-practices.md
```
