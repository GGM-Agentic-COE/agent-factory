# L0-test-scenario-writer

## Purpose
Produce a baseline suite of requirement-grounded test scenarios (`test_scenarios.json`) covering every observable Acceptance Criterion across valid Jira Stories under a source Epic, assigning each scenario the lowest appropriate testing level and exactly one interface label per the Test Strategy without inventing behaviour or expanding into test-case variations.

## What does it do?
- **Accepts:** Source Epic and valid child Stories from Jira (`EpicSourceIssueId` via `tool-L0-jira-reader`), the Test Strategy document (`<product-name>-test-strategy`) from Confluence (`{{confluence-space-key}}`) via `tool-L0-confluence-reader-using-page-title`, and the Test Scenario Writer Best Practices KB (`kb-L0-test-scenario-best-practices.md`) from GitHub via `tool-L0-github-reader-using-PAT` (`aava-skills@main`, `agent-skills/L0-test-scenario-writer/standards`).
- **Produces:** `AgentOutput` (`agent_id = L0-test-scenario-writer`, `content.type = test_scenarios`, `schema_version = 1.6`) referencing `test_scenarios.json` written to S3 via `tool-L0-s3-writer` under `<product-name>/<workflow_execution_id>`.
- **Preserves traceability:** Anchors every scenario (`SourceIssueId`, `acceptance_criteria_id`, `test_scenario_id`, optional `Integration Point` for `level-api`, and the 7-element `label` array including `ai-generated`, `L0-test-scenario-writer`, hyphenated `testing_level`, `[SourceIssueId]-[acceptance_criteria_id]-[test_scenario_id]`, `source-<SourceIssueId>`, `level-feature | level-task | level-api`, and `interface-ui | interface-api | interface-unresolved`) strictly to valid Jira Stories (or Tasks) and their Acceptance Criteria.
- **Enforces boundaries & determinism:** Filters out non-Story Jira children and existing Test Scenario Tasks, treats Story ACs as sole behavioural authority, avoids path expansion or technical implementation details (never reading HLD, LLD, API specs, wireframes, or code), and orders Stories, ACs, and `TS-XXX` IDs deterministically.

## How does it work?
1. Generates a fresh `workflow_execution_id` (`wf-<uuid>`) as phase 1 and a fresh `execution_id` (`exec-<uuid>`), and extracts `<product-name>` from `{{product-name}}` (or upstream agent output if supplied).
2. Retrieves the source Epic and its child hierarchy from Jira via `tool-L0-jira-reader` (`EpicSourceIssueId`), `<product-name>-test-strategy` from Confluence via `tool-L0-confluence-reader-using-page-title` (`space_key = {{confluence-space-key}}`), and `kb-L0-test-scenario-best-practices.md` from GitHub via `tool-L0-github-reader-using-PAT` (`agent-skills/L0-test-scenario-writer/standards` on `aava-skills@main`).
3. Validates Epic, valid Stories, Story ACs, source Jira key and issue type for `label[5]`, Test Strategy (`Test Levels` table, `Functional acceptance` row, `TP-04`, `§4` interface label table), and GitHub KB availability; returns `INSUFFICIENT_CONTEXT` if required inputs are missing or inaccessible.
4. Derives deterministic business-level scenarios (`TS-001`, `TS-002`, ... per Story in ascending Jira key order and AC source order; splitting ACs with both an actor-facing outcome and a named-component hand-off), assigns `testing_level` via `TP-04`, and populates `summary`, `description` (`Pre-condition`, `Test Data`, `Navigable Path`, `Expected Result`, plus `Integration Point` for `level-api`), `issueType = Task`, and all 7 required `label` entries.
5. Writes `test_scenarios.json` to S3 via `tool-L0-s3-writer` under `folder_name = <product-name>/<workflow_execution_id>` (retrying once on write failure) and returns coverage counts, source summary, and storage artifact metadata in `AgentOutput` (never inline scenarios).

## Input
- **Source:** Jira (source Epic and valid child Stories via `tool-L0-jira-reader`), Confluence (`<product-name>-test-strategy` via `tool-L0-confluence-reader-using-page-title`), and GitHub (`agent-skills/L0-test-scenario-writer/standards` via `tool-L0-github-reader-using-PAT` on `aava-skills@main`).
- **Required runtime parameters:**
  - `{{product-name}}` — Product name supplied at runtime (or copied from upstream output), used in Confluence `title = '<product-name>-test-strategy'`, S3 folder path, and `input_summary.product-name`
  - `EpicSourceIssueId` — Jira key of the source Epic passed to `tool-L0-jira-reader`
  - `{{confluence-space-key}}` — Confluence space key containing `<product-name>-test-strategy`
- **Optional runtime parameters:** None.

## Output
- **Type:** `test_scenarios` (`agent_id = L0-test-scenario-writer`, `agent_version = 1.6.0`, `schema_version = 1.6`)
- **Artifact:** `test_scenarios.json` written to S3 via `tool-L0-s3-writer` (`folder_name = <product-name>/<workflow_execution_id>`), returned in `content.artifacts` (never inline in JSON).
- **Metadata:** `input_summary` (`product-name`; `sources.jira` with `project_key`, `epic_read`, `stories_read`; `sources.confluence.pages_read`; `parameters` with `stories_processed`, `acs_processed`, `allowed_levels`), `content.coverage` (`total_acs`, `acs_covered`, `scenarios_generated`), and `workflow_execution_id` / `execution_id`.
- **Summary:** Concise `execution_summary` (under 20 characters, e.g., `18 TS, 18/18 ACs`).

## Composition
```text
agents/L0-test-scenario-writer/
├── evaluation.md
├── spec.yaml
└── README.md
prompts/L0-test-scenario-writer/
└── instructions.md
```
