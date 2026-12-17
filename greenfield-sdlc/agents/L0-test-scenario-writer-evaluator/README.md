# L0-test-scenario-writer-evaluator

## Purpose
Independently evaluate drafted test scenarios (`test_scenarios.json`) produced by `L0-test-scenario-writer` against freshly retrieved Jira Epic/Story Acceptance Criteria, the Confluence Test Strategy, the Test Scenario Writer Best Practices KB, and the GitHub evaluation rubric (`evaluation.md`), applying permitted mechanical fixes and publishing approved scenarios to Jira as linked Tasks.

## What does it do?
- **Accepts:** Writer JSON output from `L0-test-scenario-writer` (`workflow_execution_id`, `input_summary.product-name`, `status`, `input_summary.sources.jira.epic_read`) plus `test_scenarios.json` read from S3 via `tool-L0-s3-files-reader` under `<product-name>/<workflow_execution_id>`.
- **Fetches independently:** Source Epic and valid child Stories/ACs from Jira via `tool-L0-jira-reader` (never trusting `stories_read`), `<product-name>-test-strategy` from Confluence via `tool-L0-confluence-reader-using-page-title` (`space_key = {{confluence-space-key}}`), and both `kb-L0-test-scenario-best-practices.md` and `evaluation.md` (`kb-L0-test-scenario-eval`) from GitHub via `tool-L0-github-reader-using-PAT` (`aava-skills@main`, `agent-skills/L0-test-scenario-writer/standards` and `agent-skills/L0-test-scenario-writer/evaluation`).
- **Evaluates & corrects:** Runs gates `G1`–`G9` in order per `evaluation.md` (including `G9` 7-label verification with `level-feature | level-task | level-api | level-e2e` matching the re-fetched Jira issue type and rejecting `level-story` / `level-nfr`, `interface-ui | interface-api | interface-unresolved` pairing against the Test Strategy `§4` interface label table and Story AC wording, plus `level-api` `Integration Point` and `level-e2e` checks), scores 9 dimensions (`0.0–1.0`) and `overall_score`, applies only fixes allowed by the Mechanical Fix Policy (such as unambiguous `source-<KEY>`, `level-*`, or `level-api` `interface-api` repairs), and flags escalations where human judgment is required.
- **Publishes:** Filters duplicates via JQL fingerprint (`labels = "{SourceIssueId}-{acceptance_criteria_id}-{test_scenario_id}"` using `tool-L0-jira-reader`), publishes non-skipped scenarios as `Task` issues linked (`Relates`) to each scenario's Story `SourceIssueId` via `tool-L0-jira-linked-issue-writer`, and records literal `jira_key` values.

## How does it work?
1. Validates writer JSON output, inherits `workflow_execution_id` (`wf-<uuid>`) and `<product-name>` (`input_summary.product-name`), and generates a fresh `execution_id` (`exec-<uuid>`).
2. Reads `test_scenarios.json` from S3 via `tool-L0-s3-files-reader` (`folder_name = <product-name>/<workflow_execution_id>`, `file_name = test_scenarios.json`), re-fetches the source Epic and child hierarchy from Jira via `tool-L0-jira-reader` to rebuild the Story and AC inventories independently, reads `<product-name>-test-strategy` from Confluence via `tool-L0-confluence-reader-using-page-title` (`space_key = {{confluence-space-key}}`), and retrieves `kb-L0-test-scenario-best-practices.md` and `evaluation.md` from GitHub via `tool-L0-github-reader-using-PAT` (`aava-skills@main`).
3. Validates source completeness (and re-verifies any upstream `INSUFFICIENT_CONTEXT` halt), returning `INSUFFICIENT_CONTEXT` if required sources or tools fail after a retry.
4. Evaluates gates `G1`–`G9` against `evaluation.md`, records findings (`FND-xx`), applies permitted mechanical fixes (`FIX-xx`) without fabricating scenarios or behaviour, and computes scores, `pass`, and `final_decision` (`approved | fixed_and_approved | escalate_to_hitl`).
5. Checks Jira idempotency by trace-ID fingerprint label via `tool-L0-jira-reader`, invokes `tool-L0-jira-linked-issue-writer` once for remaining scenarios when `final_decision` is `approved`, `fixed_and_approved`, or `escalate_to_hitl` (except genuine `INSUFFICIENT_CONTEXT` halts), parses created keys line-by-line, and returns `AgentOutput`.

## Input
- **Source:** Writer JSON output from `L0-test-scenario-writer` + `test_scenarios.json` from S3 (`tool-L0-s3-files-reader`) + Jira (source Epic and Stories via `tool-L0-jira-reader`) + Confluence (`<product-name>-test-strategy` via `tool-L0-confluence-reader-using-page-title`) + GitHub (`agent-skills/L0-test-scenario-writer/standards` and `agent-skills/L0-test-scenario-writer/evaluation` via `tool-L0-github-reader-using-PAT` on `aava-skills@main`).
- **Required runtime parameters:**
  - `writer_output` — Writer JSON output containing `workflow_execution_id`, `input_summary.product-name`, `status`, and `input_summary.sources.jira.epic_read`
  - `{{confluence-space-key}}` — Confluence space key containing `<product-name>-test-strategy`
- **Optional runtime parameters:** None (`<product-name>` and `<workflow_execution_id>` are inherited from `writer_output`; GitHub coordinates are fixed in instructions).

## Output
- **Type:** `evaluation_result` (`agent_id = L0-test-scenario-writer-evaluator`, `agent_version = 1.2.0`, `schema_version = 1.2`)
- **Items:** `scores` across 9 dimensions (`input_verification`, `traceability`, `ac_coverage`, `ac_fidelity_grounding`, `scope_compliance`, `testing_level_accuracy`, `abstraction_and_data_safety`, `format_and_determinism`, `scenario_labels`), `overall_score`, `pass`, `final_decision`, `gates_passed`, `gates_failed`, `findings` (`FND-xx`), `fixes_applied` (`FIX-xx`), `escalations`, `created_tasks` (`test_scenario_id`, literal `jira_key`, `SourceIssueId`, `summary`), and `publish_stats` (`created`, `failed`, `skipped`).
- **Metadata:** `input_summary` (`product-name`, `sources.s3.location`, `sources.jira` with `stories_read`, `sources.confluence.pages_read`, `parameters` with `stories_processed`, `acs_processed`, `scenarios_received`) and inherited `workflow_execution_id` / fresh `execution_id`.
- **Summary:** Concise `execution_summary` (under 20 characters, e.g., `17 created, 1 fix`).

## Composition
```text
agents/L0-test-scenario-writer-evaluator/
├── spec.yaml
└── README.md
prompts/L0-test-scenario-writer-evaluator/
└── instructions.md
```
