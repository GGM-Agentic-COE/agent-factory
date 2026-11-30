# L0-testing-case-writer-evaluator

## Purpose
Independently evaluate generated test case artifacts (`test-case.json` and per-Feature `<FeatureID>-test-cases.feature` files) produced by `L0-testing-case-writer` against freshly retrieved Jira Test Scenarios (generation basis), contextual Jira Features, Confluence Test Strategy, `kb-test-case-authoring-standards.md`, and `evaluation.md`, applying only permitted deterministic fixes and re-uploading synchronized artifacts to S3 before Xray publication.

## What does it do?
- **Accepts:** `generator_output` from `L0-testing-case-writer` plus `test-case.json` and `<FeatureID>-test-cases.feature` files read from S3 under the inherited `<workflow_execution_id>`.
- **Fetches independently:** `evaluation.md` rubric and `kb-test-case-authoring-standards.md` from GitHub, Jira Scenarios and contextual Features from Jira, and Test Strategy from Confluence (never trusting `source_inventory` or self-assessments).
- **Evaluates & scores:** Re-derives expected Scenario coverage, grounding, citations, abstraction, `test_representation` compliance (without altering `test_representation`), `@feature | @task | @api` level tags, `level-api` rules, and synchronization across gates `QG-01`–`QG-10`, computing `initial` and `final` scores (`0.00–10.00` components, `0.0–10.0` `overall_score`).
- **Fixes & syncs:** When no unresolved `blocker` remains, applies permitted deterministic fixes (`evaluation.md` Mechanical Fix Policy), overwrites affected stored S3 artifacts in the same `<workflow_execution_id>` folder, and sets `corrected_generator_output` and `final_decision` (`approved | fixed_and_approved | needs_clarification | rejected`).

## How does it work?
1. Validates `generator_output` (`agent_id`, `execution_id`, inherited `workflow_execution_id`, and `content.artifacts`), returning `INSUFFICIENT_CONTEXT` (`rejected`) before any S3 read if invalid.
2. Reads `test-case.json` and every `<FeatureID>-test-cases.feature` listed in `generator_output.input_summary.feature_issue_keys` from S3 under `<workflow_execution_id>`.
3. Retrieves `evaluation.md` from GitHub, Jira Scenarios and contextual Features from Jira, Test Strategy from Confluence, and the Best Practices KB from GitHub.
4. Evaluates gates `QG-01`–`QG-10` against `evaluation.md`, records findings (`F-001, ...`) by severity (`blocker | major | minor`), and computes `scores.initial`.
5. Applies permitted deterministic fixes (recomputing counts/status, canonical TC renumbering, nulling negative fields on positive cases, `needs_clarification` updates, deterministic `test_environment`, and `@feature | @task | @api` level tags), overwrites modified S3 artifacts, computes `scores.final` and `final_decision`, and returns `AgentOutput`.

## Input
- **Source:** `generator_output` from `L0-testing-case-writer` + S3 (`test-case.json` and `<FeatureID>-test-cases.feature`) + Jira (Scenarios and contextual Features) + Confluence (Test Strategy) + GitHub (`evaluation.md` and `kb-test-case-authoring-standards.md`).
- **Required runtime parameters:**
  - `generator_output` — Complete AgentOutput JSON from `L0-testing-case-writer`
  - `{{test_case_evaluation_rubric_github_folder_name_string_true}}` — GitHub folder location containing `evaluation.md`
  - `{{test_case_evaluation_rubric_github_repository_name_string_true}}` — GitHub repository containing `evaluation.md`
  - `{{test_case_evaluation_rubric_github_branch_name_string_true}}` — GitHub branch containing `evaluation.md`
  - `{{ira-test-scenario-issueId-list}}` — List of Jira Test Scenario issue keys (generation basis)
  - `{{jira-source-issue-id}}` — List of Jira Feature issue keys (supporting context and `.feature` grouping)
  - `{{confluence-test-strategy-page-id}}` — Confluence page ID of the Test Strategy document
  - `{{test_case_best_practices_github_folder_name_string_true}}` — GitHub folder location of the Test Case Best Practices KB
  - `{{test_case_best_practices_github_repository_name_string_true}}` — GitHub repository containing the Test Case Best Practices KB
  - `{{test_case_best_practices_github_branch_name_string_true}}` — GitHub branch containing the Test Case Best Practices KB
- **Optional runtime parameters:** None (never accepts `workflow_execution_id`, S3 location, inline test cases, or a PRD).

## Output
- **Type:** `test_case_evaluation` (`schema_version = 1.1`)
- **Items:** `evaluated_output`, `source_verification`, `quality_gates` (`QG-01`–`QG-10`), `scores` (`initial`, `final`, `thresholds_met`), `findings` (`F-001, ...`), `artifact_updates`, `final_decision` (`approved | fixed_and_approved | needs_clarification | rejected`), and `corrected_generator_output` (`null` if no fixes applied).
- **Metadata:** `input_summary` (`upstream_agent_id`, `scenario_issue_keys`, `feature_issue_keys`, `test_strategy_page_id`, `rubric_source`, `best_practices_source`) and inherited `workflow_execution_id` / fresh `execution_id`.
- **Summary:** Concise `execution_summary` (max 30 words) covering `final_decision`, `overall_score` (`initial→final`), gate pass/fail/not_applicable counts, findings by severity, fixed vs. unresolved counts, unavailable sources, and S3 read/overwrite outcomes.

## Composition
```text
agents/L0-testing-case-writer-evaluator/
├── spec.yaml
└── README.md
prompts/L0-testing-case-writer-evaluator/
└── instructions.md
```
