# L0-planning-backlog-prioritizer-evaluator

## Purpose

The generator's own reflection pass is a light self-check; it does not act as an independent audit gate or publish to Confluence. This agent is the paired evaluator: it reads `workflow_execution_id` and `ProductName` from `generator_output`, reads `prioritized-backlog.md` from S3, independently re-fetches the source Jira issues (and optional `<ProductName>-impact-assessment` from Confluence space `AAVAKB`), loads `evaluation.md`, `standards`, and `template.md` from GitHub (`aava-skills@main`), recomputes every `COD` score, dependency edge, rank, adjustment count, and coverage figure from scratch, fixes any Fixable defects in `prioritized-backlog.md`, and publishes the evaluated document directly to Confluence (without writing back to S3).

## What does it do?

Accepts:
- `generator_output` — the full `AgentOutput` JSON from `L0-planning-backlog-prioritizer` (supplies `workflow_execution_id` and `input_summary.parameters.ProductName`)
- Same Jira scope (`{{jira-epic-key}}` or `{{jira-feature-keys}}`)
- Draft `<workflow_execution_id>/prioritized-backlog.md` from S3
- Rubric (`evaluation.md`), best practices (`standards`), and template (`template.md`) from GitHub (`repo_name = "aava-skills"`, `branch = "main"`)
- Optional `<ProductName>-impact-assessment` from Confluence (`space_key = "AAVAKB"`)
- Optional `{{approver}}` and `{{confluence-space-key}}` (default `"647495681"`)

Produces:
- `AgentOutput` (`content.type = prioritized_backlog_evaluation`, `schema_version = 1.1`) with:
  - `decision` (`approved | fixed_and_approved | escalate_to_hitl | not_evaluated`)
  - `total_score` (0–100) and `checks[]` (`C-01`–`C-23`)
  - `fixes_applied[]` (check ID, location, before → after)
  - `escalation_reasons[]` and `recomputed_ranking[]`
- Evaluated `prioritized-backlog.md` (with top `EVALUATION STATUS` callout, applied fixes, and closing `## Evaluator Record`) published directly to Confluence (`{{confluence-space-key}}`, no S3 writeback)

## How does it work?

1. Copies `<workflow_execution_id>` and `<ProductName>` from `generator_output` and generates a fresh `exec-<uuid>` (`<execution_id>`). (If `generator_output.status == "failed"`, returns `status: "failed"` and `decision: "not_evaluated"` without writing or publishing.)
2. Reads `<workflow_execution_id>/prioritized-backlog.md` from S3.
3. Fetches `evaluation`, `standards`, and `templates` folders from GitHub (`repo_name = "aava-skills"`, `branch = "main"`).
4. Fetches the same Jira Epic/feature scope via `jira issue reader tool`, and optionally fetches `{ "title": "<ProductName>-impact-assessment", "space_key": "AAVAKB" }` via `confluence reader tool`.
5. Independently recomputes `COD` scores (`BV + TC + RR`), Jira-only dependency edges, `unblocked_count`, `raw_score_rank`, `PR-01`–`PR-05` final ranks, adjustment counts, FR coverage, and advisory IA cross-checks.
6. Evaluates every check (`C-01`–`C-23`) from `evaluation.md`, classifies failures as Fixable vs Not fixable, applies Fixable corrections cleanly while leaving `Status: Draft` and approval signatures blank, and determines `decision`.
7. Prepends `> **EVALUATION STATUS · ...**`, appends `## Evaluator Record`, and publishes the evaluated document directly to Confluence unconditionally (including `escalate_to_hitl` runs for human review; never writes back to S3), recording only the tool-confirmed Confluence page location.

## Input

- **Source:** `generator_output` (JSON from `L0-planning-backlog-prioritizer`) + S3 (`prioritized-backlog.md`) + GitHub (`aava-skills@main`) + Jira + Confluence (`AAVAKB`, optional)
- **Required:**
  - `generator_output` (provides `workflow_execution_id` and `input_summary.parameters.ProductName`)
  - `{{jira-epic-key}}` or `{{jira-feature-keys}}` (same scope as generator)
- **Optional:**
  - `{{approver}}`
  - `{{confluence-space-key}}` (default `"647495681"`)
- **Fixed configuration:**
  - `scoring_method = "COD"` (hardcoded while `Job Size` in Jira is pending)
  - GitHub Reader: `repo_name = "aava-skills"`, `branch = "main"`, `github_folder` = `L0-planning-backlog-prioritizer/evaluation`, `L0-planning-backlog-prioritizer/standards`, and `L0-planning-backlog-prioritizer/templates`
  - Confluence Reader: `title = "<ProductName>-impact-assessment"`, `space_key = "AAVAKB"`

## Output

- **Type:** `prioritized_backlog_evaluation` (`schema_version = "1.1"`)
- **Items:** `decision`, `total_score`, `checks[]`, `fixes_applied[]`, `escalation_reasons[]`, `recomputed_ranking[]`
- **Artifacts:**
  - Confluence: `<document H1>` in `{{confluence-space-key}}` (S3 is read-only for the evaluator; nothing is written back to S3)
- **Summary:** plain-text `execution_summary` bullets covering decision/score, recomputation diffs, fixes, escalation actions, tools invoked, and errors

## Composition

```text
agents/L0-planning-backlog-prioritizer-evaluator/
├── spec.yaml
├── evaluation.md          # this agent's own meta-quality bar — NOT the generator's rubric
└── README.md

prompts/L0-planning-backlog-prioritizer-evaluator/
└── instructions.md
```

Wired against: [agents/L0-planning-backlog-prioritizer/evaluation.md](../L0-planning-backlog-prioritizer/evaluation.md), [greenfield-sdlc-kbs/kb-L0-backlog-prioritizer-best-practices.md](../../greenfield-sdlc-kbs/kb-L0-backlog-prioritizer-best-practices.md), and [prompts/L0-planning-backlog-prioritizer/template.md](../../prompts/L0-planning-backlog-prioritizer/template.md) (fetched at runtime from GitHub `aava-skills@main`).
