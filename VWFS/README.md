# VWFS QE Studio agents — prompts and evaluation rubrics

Four Copilot Studio agents (two generator/evaluator pairs). Delivered in this pass: `prompts/*/instructions.md` for all four agents and `agents/*/evaluation.md` for the two evaluators. spec.yaml, output_schema.json, README.md, examples/ and golden/ per the agent-creator file structure are still to come. The Playwright script generator pair is parked until the flow below is signed off.

## Flow

| # | Agent | Reads | Knowledge sources (attach in Copilot Studio) | Writes |
|---|---|---|---|---|
| 1 | `L1-testing-scenario-generator` | User Story / any Jira issue with AC (`tool-L1-jira-get-issue`) | kb-L0-testing-scenario-best-practices, kb-L0-testing-standards | nothing |
| 2 | `L1-testing-scenario-evaluator` | Agent 1 output + re-fetches the issue | its own `agents/L1-testing-scenario-evaluator/evaluation.md` (rubric), both KBs above | approved scenarios as standalone Jira issues, type `{{scenario_issue_type}}` (default Task), in the source project (`tool-L1-jira-create-issue`) |
| 3 | `L1-testing-case-writer` | Approved scenarios (agent 2 output or scenario issue keys) + parent AC | kb-L0-test-case-best-practices, kb-L0-testing-standards | nothing |
| 4 | `L1-testing-case-evaluator` | Agent 3 output + re-fetches scenarios and AC | its own `agents/L1-testing-case-evaluator/evaluation.md` (rubric), both KBs above | nothing — hands `approved_test_cases` + `feature_files` to a publisher |

Every prompt has the same five sections: INPUT INGESTION (where inputs come from, tools, knowledge sources, upstream/downstream) → SUCCESS CRITERIA → INPUT INSTRUCTIONS → PROCESSING INSTRUCTIONS → EXPECTED OUTPUT (a JSON Schema 2020-12 the output must validate against). No ROLE/GOAL/BACK STORY. Each is under Copilot Studio's 8,000-character instructions limit.

## Decisions

- **All test cases are Cucumber/Gherkin.** The test-case KB's `manual` representation is not used; a case that cannot be written faithfully as Given/When/Then is `review` (Gherkin null, gap recorded) and the publisher skips it. `level-api` cases follow KB §12.6.
- **Only evaluators carry an evaluation.md.** Each evaluator's `evaluation.md` is the rubric it applies to its generator's output (gates, weights, thresholds, mechanical-fix and escalation lists) plus a short evaluator self-check. Attach it to the evaluator as a knowledge source; the prompt names the gate IDs, the file defines them. Generators and the writer have only a light mechanical reflection in their prompt.
- **Writes sit in the scenario evaluator only.** Generator and writer are read-only. The scenario evaluator creates one standalone Jira issue per approved scenario — not a Sub-task — in the source issue's project, traced back via the `source-<key>` label, the fingerprint label and a `Source: <key> / <ac_id>` line in the description (idempotent on summary). The case evaluator has no write tool; Xray/test-management publishing is a separate downstream publisher so the writer and evaluator stay tool-neutral.
- **Scenario template follows the scenario KB §8:** summary `[TS-XXX] Verify that …`, pre_condition, test_data, navigable_path, expected_result, optional integration_point, four labels incl. the `<issue>-<ac_id>-<ts_id>` fingerprint. `testing_level` is `review` unless a test strategy is supplied (none today).
- **Test case template follows the test-case KB §4, §12:** title `<behaviour> when <condition>`, objective, source, test_level/test_type/priority (controlled values, `review` when unsupported), preconditions as state, test_data as classification + constraints, steps with per-step expected results, 7-tag line in KB §12.5 order, Gherkin, per-issue feature files.
- **Two near-identical test-case KBs were supplied** (`kb-L0-test-case-best-practices` = Approved v1.1.0; `kb-test-case-authoring-standards` = Draft). The prompts reference the approved one.
- **IDs:** agent 1 generates `workflow_execution_id`; every later agent copies it. Drafts pass inline in JSON (no blob storage in this setup).

## Tool name mapping

| Copilot Studio action | Prompt reference |
|---|---|
| Jira — get issue / Get Issue by Key | `tool-L1-jira-get-issue` |
| Jira — create issue | `tool-L1-jira-create-issue` |

## Open points

1. Scenario `testing_level` needs a test strategy to be meaningful; until one is attached it is `review`.
2. Duplicate detection looks at the source issue's linked issues / Sub-tasks with a `[TS-` summary or `source-<key>` label, matching on summary (case-insensitive). If created scenario issues are not linked back to the source, add a `tool-L1-jira-search-issues` (JQL on label) tool to the evaluator so it can find them.
4. If you want each scenario issue linked to its source (e.g. "relates to"), add a `tool-L1-jira-link-issues` tool to the evaluator; `create issue` alone cannot create links.
3. Confirm the publisher contract: it should consume `approved_test_cases` / `feature_files` unchanged and skip `review` cases.
