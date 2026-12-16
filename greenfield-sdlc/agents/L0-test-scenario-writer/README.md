# L0-test-scenario-writer

## Purpose
Produce a baseline suite of requirement-grounded test scenarios (`test_scenarios.json`) covering every observable Acceptance Criterion across valid Jira Stories under a source Epic, assigning each scenario the lowest appropriate testing level per the Test Strategy without inventing behaviour or expanding into test-case variations.

## What does it do?
- **Accepts:** Source Epic and valid child Stories from Jira (`EpicSourceIssueId`), the Test Strategy document (`<ProductName>-test-strategy`) from Confluence (`{{confluence-space-key}}`) via `tool-L0-confluence-reader-using-page-title`, and the Test Scenario Writer Best Practices KB from GitHub (`aava-skills@main`, `L0-test-scenario-writer/standards`).
- **Produces:** `AgentOutput` (`agent_id = L0-test-scenario-writer`, `content.type = test_scenarios`, `schema_version = 1.6`) referencing `test_scenarios.json` stored in S3 under `<workflow_execution_id>`.
- **Preserves traceability:** Anchors every scenario (`SourceIssueId`, `acceptance_criteria_id`, `test_scenario_id`, and the 6-element `label` array including `[SourceIssueId]-[acceptance_criteria_id]-[test_scenario_id]`, `source-<SourceIssueId>`, and `level-story | level-task`) strictly to valid Jira Stories (or Tasks) and their Acceptance Criteria.
- **Enforces boundaries & determinism:** Filters out non-Story Jira children and existing Test Scenario Tasks, treats Story ACs as sole behavioural authority, avoids path expansion or technical implementation details, and orders Stories, ACs, and `TS-XXX` IDs deterministically.

## How does it work?
1. Generates a fresh `workflow_execution_id` (`wf-<uuid>`) as phase 1 and a fresh `execution_id` (`exec-<uuid>`), and extracts `<ProductName>` from `{{ProductName}}` (or upstream agent output if supplied).
2. Retrieves the source Epic and its child hierarchy from Jira (`EpicSourceIssueId`), `<ProductName>-test-strategy` from Confluence (`space_key = {{confluence-space-key}}`), and the Test Scenario Writer Best Practices KB from GitHub (`L0-test-scenario-writer/standards` on `aava-skills@main`).
3. Validates Epic, valid Stories, Story ACs, source Jira key and issue type for `label[5]`, Test Strategy levels (`Test Levels` table, `Functional acceptance` row, `TP-04`), and GitHub KB availability; returns `INSUFFICIENT_CONTEXT` if required inputs are missing or inaccessible.
4. Derives deterministic business-level scenarios (`TS-001`, `TS-002`, ... per Story in ascending Jira key order and AC source order), assigning `testing_level` via `TP-04` and populating `summary`, `description` (`Pre-condition`, `Test Data`, `Navigable Path`, `Expected Result`), `issueType = Task`, and all 6 required `label` entries.
5. Writes `test_scenarios.json` to S3 under `folder_name = <workflow_execution_id>` (retrying once on write failure) and returns coverage counts, source summary, and storage artifact metadata in `AgentOutput` (never inline scenarios).

## Input
- **Source:** Jira (source Epic and valid child Stories), Confluence (`<ProductName>-test-strategy` via `tool-L0-confluence-reader-using-page-title`), and GitHub (`L0-test-scenario-writer/standards` on `aava-skills@main`).
- **Required runtime parameters:**
  - `{{ProductName}}` — Product name supplied at runtime (or copied from upstream output), used in Confluence `title = '<ProductName>-test-strategy'` and `input_summary.ProductName`
  - `EpicSourceIssueId` — Jira key of the source Epic passed to `tool-L0-jira-reader`
  - `{{confluence-space-key}}` — Confluence space key containing `<ProductName>-test-strategy`
- **Optional runtime parameters:** None.

## Output
- **Type:** `test_scenarios` (`agent_id = L0-test-scenario-writer`, `agent_version = 1.6.0`, `schema_version = 1.6`)
- **Artifact:** `test_scenarios.json` written to S3 (`folder_name = <workflow_execution_id>`), returned in `content.artifacts` (never inline in JSON).
- **Metadata:** `input_summary` (`ProductName`; `sources.jira` with `project_key`, `epic_read`, `stories_read`; `sources.confluence.pages_read`; `parameters` with `stories_processed`, `acs_processed`, `allowed_levels`), `content.coverage` (`total_acs`, `acs_covered`, `scenarios_generated`), and `workflow_execution_id` / `execution_id`.
- **Summary:** Concise `execution_summary` (under 20 characters, e.g., `18 TS, 18/18 ACs`).

## Composition
```text
agents/L0-test-scenario-writer/
├── README.md
├── spec.yaml
├── evaluation/
│   └── evaluation.md
├── prompt/
│   └── instructions.md
└── standards/
    └── kb-L0-testing-scenario-best-practices.md
```
