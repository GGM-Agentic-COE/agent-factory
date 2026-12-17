# L0-testing-scenario-writer-evaluator

## Purpose
Independently evaluate drafted test scenarios (`test_scenarios.json`) produced by `L0-testing-scenario-writer` against freshly retrieved Jira Epic/Story Acceptance Criteria, the Confluence Test Strategy, the Test Scenario Writer Best Practices KB, and the GitHub evaluation rubric (`evaluation.md`), applying permitted mechanical fixes and publishing approved scenarios to Jira as linked Tasks.

## What does it do?
- **Accepts:** Writer JSON output from `L0-testing-scenario-writer` (`workflow_execution_id`, `input_summary.ProductName`, `status`, `input_summary.sources.jira.epic_read`) plus `test_scenarios.json` read from S3 under `<workflow_execution_id>`.
- **Fetches independently:** Source Epic and valid child Stories/ACs from Jira (never trusting `stories_read`), `<ProductName>-test-strategy` from Confluence via `tool-L0-confluence-reader-using-page-title` (`space_key = {{confluence-space-key}}`), and both `kb-L0-testing-scenario-best-practices.md` and `evaluation.md` (`kb-L0-test-scenario-eval`) from GitHub (`aava-skills@main`, `L0-testing-scenario-writer/standards` and `L0-testing-scenario-writer/evaluation`).
- **Evaluates & corrects:** Runs gates `G1`–`G8` in order per `evaluation.md` (including `G8` 6-label verification with `level-story | level-task | level-api | level-e2e` matching the re-fetched Jira issue type and rejecting reserved `level-nfr`, plus `level-api` and `level-e2e` checks), scores 8 dimensions (`0.0–1.0`) and `overall_score`, applies only fixes allowed by the Mechanical Fix Policy (such as unambiguous `source-<KEY>` or `level-*` label repairs), and flags escalations where human judgment is required.
- **Publishes:** Filters duplicates via JQL fingerprint (`labels = "{SourceIssueId}-{acceptance_criteria_id}-{test_scenario_id}"`), publishes non-skipped scenarios as `Task` issues linked (`Relates`) to each scenario's Story `SourceIssueId` via `tool-L0-jira-linked-issue-writer`, and records literal `jira_key` values.

## How does it work?
1. Validates writer JSON output, inherits `workflow_execution_id` (`wf-<uuid>`) and `<ProductName>` (`input_summary.ProductName`), and generates a fresh `execution_id` (`exec-<uuid>`).
2. Reads `test_scenarios.json` from S3, re-fetches the source Epic and child hierarchy from Jira to rebuild the Story and AC inventories independently, reads `<ProductName>-test-strategy` from Confluence (`space_key = {{confluence-space-key}}`), and retrieves the Best Practices KB and `evaluation.md` rubric from GitHub (`aava-skills@main`).
3. Validates source completeness (and re-verifies any upstream `INSUFFICIENT_CONTEXT` halt), returning `INSUFFICIENT_CONTEXT` if required sources or tools fail after a retry.
4. Evaluates gates `G1`–`G8` against `evaluation.md`, records findings (`FND-xx`), applies permitted mechanical fixes (`FIX-xx`) without fabricating scenarios or behaviour, and computes scores, `pass`, and `final_decision` (`approved | fixed_and_approved | escalate_to_hitl`).
5. Checks Jira idempotency by trace-ID fingerprint label, invokes `tool-L0-jira-linked-issue-writer` once for remaining scenarios when `final_decision` is `approved`, `fixed_and_approved`, or `escalate_to_hitl` (except genuine `INSUFFICIENT_CONTEXT` halts), parses created keys line-by-line, and returns `AgentOutput`.

## Input
- **Source:** Writer JSON output from `L0-testing-scenario-writer` + `test_scenarios.json` from S3 + Jira (source Epic and Stories) + Confluence (`<ProductName>-test-strategy` via `tool-L0-confluence-reader-using-page-title`) + GitHub (`L0-testing-scenario-writer/standards` and `L0-testing-scenario-writer/evaluation` on `aava-skills@main`).
- **Required runtime parameters:**
  - `writer_output` — Writer JSON output containing `workflow_execution_id`, `input_summary.ProductName`, `status`, and `input_summary.sources.jira.epic_read`
  - `{{confluence-space-key}}` — Confluence space key containing `<ProductName>-test-strategy`
- **Optional runtime parameters:** None (`<ProductName>` and `<workflow_execution_id>` are inherited from `writer_output`; GitHub coordinates are fixed in instructions).

## Output
- **Type:** `evaluation_result` (`agent_id = L0-test-scenario-evaluator`, `agent_version = 1.2.0`, `schema_version = 1.2`)
- **Items:** `scores` across 8 dimensions (`input_verification`, `traceability`, `ac_coverage`, `ac_fidelity_grounding`, `scope_compliance`, `testing_level_accuracy`, `abstraction_and_data_safety`, `format_and_determinism`), `overall_score`, `pass`, `final_decision`, `gates_passed`, `gates_failed`, `findings` (`FND-xx`), `fixes_applied` (`FIX-xx`), `escalations`, `created_tasks` (`test_scenario_id`, literal `jira_key`, `SourceIssueId`, `summary`), and `publish_stats` (`created`, `failed`, `skipped`).
- **Metadata:** `input_summary` (`ProductName`, `sources.s3.location`, `sources.jira` with `stories_read`, `sources.confluence.pages_read`, `parameters` with `stories_processed`, `acs_processed`, `scenarios_received`) and inherited `workflow_execution_id` / fresh `execution_id`.
- **Summary:** Concise `execution_summary` (under 20 characters, e.g., `17 created, 1 fix`).

## Composition
```text
agents/L0-testing-scenario-writer-evaluator/
├── spec.yaml
└── README.md
prompts/L0-testing-scenario-writer-evaluator/
└── instructions.md
```
