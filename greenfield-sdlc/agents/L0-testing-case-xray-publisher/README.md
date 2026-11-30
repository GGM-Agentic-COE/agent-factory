# L0-testing-case-xray-publisher

## Purpose
Validate evaluator-approved test case artifacts (`test-case.json` and per-Feature `<FeatureID>-test-cases.feature` files from S3), preserve canonical ordering, Scenario linkage, and upstream `test_representation` without creating, editing, merging, splitting, or reclassifying cases, block `rejected` or unpublishable batches, skip any unresolved `review` cases with warnings, publish all validated `manual` and `cucumber` cases to Xray in a single `XrayJiraCompleteTraceabilityTool` pass linked to their grounded Scenario keys, and return strictly tool-confirmed keys, links, and counts.

## What does it do?
- **Accepts:** Preceding `L0-testing-case-writer-evaluator` `AgentOutput` (`evaluator_output`), approved S3 artifacts (`test-case.json` and `<FeatureID>-test-cases.feature` per Feature in `evaluator_output.input_summary.feature_issue_keys`), and runtime inputs `{{project_key_string_true}}` (`project_key`) and `{{jira-test-scenario-issueId-list}}` (`scenario_issue_keys`).
- **Produces:** `AgentOutput` (`content.type = xray_publish_report`, `schema_version = 1.1`) reporting `publish_context`, `published_tests`, `preconditions`, `tool_messages`, `validation_warnings`, and `publish_summary` (`feature_file_published = false`; never exposes `tests_json`, complete cases, steps, test data, expected results, descriptions, or Gherkin).
- **Enforces approval & readiness gates:** Permits publication when `evaluator_output.content.items.final_decision` is `approved`, `fixed_and_approved`, or `needs_clarification` (blocking `rejected` and `upstream_insufficient_context_approved`), inherits `workflow_execution_id` (`wf-<uuid>`) unchanged, skips any `test_representation = "review"` cases with a `validation_warnings` entry (blocking only if zero `manual` or `cucumber` cases remain), and rejects canonical step or `.feature` alignment mismatches.
- **Maps & publishes in a single pass:** Maps `manual` cases to Xray `Manual` tests (verbatim preconditions and `{ step_number, action, test_data, expected_result }` steps) and `cucumber` cases to Xray `Cucumber` tests (verbatim `Scenario:` / `Scenario Outline:` block isolated from Feature/Rule wrappers and leading `@tag` lines while preserving tags including `@feature`, `@task`, and `@api` in description `Labels`), formats plain-text descriptions per `DESCRIPTION TEMPLATE`, targets supplied Scenario keys via `story_key` (never Feature key or Scenario parent), and calls `XrayJiraCompleteTraceabilityTool` at most once with no retry or batch splitting.

## How does it work?
1. Reads and validates `evaluator_output` from upstream workflow context (`agent_id = "L0-testing-case-writer-evaluator"`, valid `execution_id` and `workflow_execution_id`, non-rejected `final_decision`, and not an `upstream_insufficient_context_approved` halt), inherits `workflow_execution_id` unchanged, and generates a fresh `execution_id` (`exec-<uuid>`).
2. Calls the S3 reader once with `{ folder_name = <workflow_execution_id> }` and extracts `test-case.json` and each `<FeatureID>-test-cases.feature` listed in `evaluator_output.input_summary.feature_issue_keys` from the returned `===== FILE: <key> =====` sections (no retry).
3. Validates non-empty runtime `project_key` and `scenario_issue_keys`, parseable non-empty `test_cases`, per-case `test_case_id`, `title`, grounded `source_test_scenario_ids`, `test_representation` (`manual | cucumber | review`), manual step uniqueness/order, and exact 1-to-1 matching between `cucumber` JSON cases and `.feature` Scenarios; skips `review` cases into `validation_warnings` (failing only if zero `manual`/`cucumber` cases remain).
4. Maps all publishable `manual` and `cucumber` cases in exact canonical relative order into `tests_json`, builds plain-text descriptions from canonical metadata, sets `story_key` (top-level for a single Scenario key, or `""` with per-test `story_key` for multiple Scenarios), performs mechanical pre-Xray validation, and invokes `XrayJiraCompleteTraceabilityTool` at most once.
5. Parses the structured writer JSON response (matching by `test_case_id` or 1-to-1 submission position without inferring missing results or retrying), computes status (`success | partial | failed` — `partial` whenever `review` cases were skipped, `final_decision = "needs_clarification"`, or any test/link had issues), and returns confirmed keys, links, preconditions, warnings, counts, and `execution_summary`.

## Input
- **Source:** Upstream `L0-testing-case-writer-evaluator` `AgentOutput` (`evaluator_output`), S3 (`test-case.json` and `<FeatureID>-test-cases.feature` under `<workflow_execution_id>`), and runtime parameters (never fetches Jira, Confluence, GitHub, or Xray before publication).
- **Required runtime parameters:**
  - `{{project_key_string_true}}` — Target Jira `project_key` for Xray test creation
  - `{{jira-test-scenario-issueId-list}}` — List of grounded Jira Test Scenario issue keys (`scenario_issue_keys`) used to validate `source_test_scenario_ids` and populate `story_key`
- **Upstream context input:**
  - `evaluator_output` — Complete `AgentOutput` JSON from `L0-testing-case-writer-evaluator` (provides `workflow_execution_id`, `final_decision`, and `input_summary.feature_issue_keys`)
- **Optional runtime parameters:** None (never accepts `workflow_execution_id`, S3 folder, artifact location, test content, Feature keys, Writer `execution_id`, or Evaluator `execution_id`).

## Output
- **Type:** `xray_publish_report` (`schema_version = 1.1`)
- **Items:** `publish_context` (`evaluator_agent_id`, `evaluator_execution_id`, `evaluator_status`, `evaluator_final_decision`, `project_key`, `story_key`, `submitted_count`, `representation_counts`, `tool_invoked`, `tool_name`, `feature_file_published`), `published_tests`, `preconditions`, `tool_messages`, `validation_warnings`, and `publish_summary` (`created_count`, `failed_count`, `unknown_count`, `manual_created_count`, `cucumber_created_count`, `story_linked_count`, `precondition_created_count`, `precondition_reused_count`, `blocked_reason`). Physical `.feature` files are never attached to Jira (`feature_file_published = false`).
- **Metadata:** `agent_id`, `agent_version`, `execution_id` (`exec-<uuid>`), inherited `workflow_execution_id` (`wf-<uuid>`), `status` (`success | partial | failed`), and `input_summary` (`source`, `upstream_agent_id`, `project_key`, `scenario_issue_keys`).
- **Summary:** Concise `execution_summary` (max 30 words) covering evaluator decision, tests read, manual, cucumber, and skipped `review` counts, created/failed/unknown counts, Scenario link outcomes, Xray outcome, or `blocked_reason`.

## Composition
```text
agents/L0-testing-case-xray-publisher/
├── spec.yaml
└── README.md
prompts/L0-testing-case-xray-publisher/
└── instructions.md
```
