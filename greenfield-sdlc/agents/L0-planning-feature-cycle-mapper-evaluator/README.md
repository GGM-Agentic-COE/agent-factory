# L0-planning-feature-cycle-mapper-evaluator

## Purpose

Paired evaluator for `L0-planning-feature-cycle-mapper`. The mapper performs a light self-check and saves `feature-cycle-plan.md` to S3; this agent reads `workflow_execution_id` and `ProductName` from `generator_output`, reads `feature-cycle-plan.md` from S3 (read-only), fetches `evaluation.md` and `template.md` from GitHub (`aava-skills@main`), extracts `<ProductName>-prioritised-backlog` directly from Confluence (`{{confluence-space-key}}`, with no S3 prioritized-backlog reads or fallbacks), independently re-derives the cycle plan, fixes Fixable defects in both `corrected_output` and `feature-cycle-plan.md`, and publishes the evaluated document directly to Confluence unconditionally (including `escalate_to_hitl`).

## What does it do?

Accepts:
- `generator_output` — the mapper's `AgentOutput` JSON (supplies `workflow_execution_id` and `input_summary.parameters.ProductName`)
- `{{confluence-space-key}}` for reading `<ProductName>-prioritised-backlog` and publishing the evaluated cycle plan
- Draft `<workflow_execution_id>/feature-cycle-plan.md` from S3 (read-only)
- Rubric (`evaluation.md`) and template (`template.md`) from GitHub (`repo_name = "aava-skills"`, `branch = "main"`)

Produces:
- `AgentOutput` (`content.type = cycle_plan_evaluation`, `schema_version = 1.1`) with:
  - `final_decision` (`approved | fixed_and_approved | escalate_to_hitl | not_evaluated`)
  - `overall_score` (0–10) and six metric scores before/after fixes
  - `quality_gates[]`, `findings[]`, `escalation_reasons[]`, `corrected_output` (only for `fixed_and_approved`), and `gaps[]`
- Evaluated `feature-cycle-plan.md` (with top `EVALUATION STATUS` callout, applied fixes, and closing `## Evaluator Record`) published directly to Confluence (`{{confluence-space-key}}`, no S3 writeback)

## How does it work?

1. Copies `<workflow_execution_id>` and `<ProductName>` from `generator_output` and generates a fresh `exec-<uuid>` (`<execution_id>`).
2. Reads `<workflow_execution_id>/feature-cycle-plan.md` from S3 (read-only).
3. Fetches `evaluation.md` (`agent-skills/L0-planning-feature-cycle-mapper/evaluation`) and `template.md` (`agent-skills/L0-planning-feature-cycle-mapper/templates`) from GitHub (`repo_name = "aava-skills"`, `branch = "main"`).
4. Extracts `<ProductName>-prioritised-backlog` directly from Confluence (`{ title = "<ProductName>-prioritised-backlog", space_key = "{{confluence-space-key}}" }`) — never reads `prioritized-backlog.md` from S3 and never uses fallback sources.
5. Re-derives the cycle plan solely from `<ProductName>-prioritised-backlog` Section 4 using fixed planning constants (`pi_cycles = 16`: `C-00` setup + `C-01`–`C-15`; `cycle_capacity_effort = 8`) (exclusions including `missing_effort`, rank-order placement, capacity, Story A/B splits, sequential `US-001…` numbering, `summary_table`, and Section 2–8 counts).
6. Evaluates all quality gates (`QG-01`–`QG-10`) and metric thresholds from `evaluation.md`, verifies `feature-cycle-plan.md` against `template.md`, and classifies findings as Fixable vs Not fixable (`fail_unfixed`).
7. Fixes Fixable defects in `corrected_output` and `feature-cycle-plan.md` (keeping `Status: Draft` and approval signatures blank), scores before/after, and determines `final_decision`:
   - **approved** — zero findings
   - **fixed_and_approved** — all findings Fixable and fixed, post-fix check passes every gate and threshold
   - **escalate_to_hitl** — any unfixable finding, invented effort/dependency/plan, missed post-fix threshold, or failed mapper on valid input
8. Prepends `> **EVALUATION STATUS · ...**`, appends `## Evaluator Record`, and publishes the evaluated document directly to Confluence unconditionally (including `escalate_to_hitl` runs for human review; never writes back to S3), recording only the tool-confirmed Confluence page location.

## Input

- **Source:** `generator_output` + S3 (`feature-cycle-plan.md`) + GitHub (`aava-skills@main`) + Confluence (`<ProductName>-prioritised-backlog`)
- **Required:**
  - `generator_output` (provides `workflow_execution_id` and `input_summary.parameters.ProductName`)
  - `{{confluence-space-key}}` (Confluence space key for `<ProductName>-prioritised-backlog` and output publish)
- **Fixed configuration:**
  - Planning cadence: `pi_cycles = 16` (`C-00` reserved + `C-01`–`C-15`), `cycle_capacity_effort = 8`, `max_fix_rounds = 1`
  - GitHub Reader: `repo_name = "aava-skills"`, `branch = "main"`, `folder_location` = `agent-skills/L0-planning-feature-cycle-mapper/evaluation` & `agent-skills/L0-planning-feature-cycle-mapper/templates`

## Output

- **Type:** `cycle_plan_evaluation` (`schema_version = "1.1"`)
- **Items:** `evaluated`, `final_decision`, `overall_score`, `scores`, `quality_gates`, `findings`, `escalation_reasons`, `corrected_output`, `gaps`
- **Artifacts:**
  - Confluence: `<document H1>` in `{{confluence-space-key}}` (S3 is read-only for `feature-cycle-plan.md`; nothing is written back to S3)
- **Summary:** plain-text `execution_summary` bullets covering decision/score, findings/fixes, gates, escalation guidance, tools invoked, and gaps

## Composition

```text
agents/L0-planning-feature-cycle-mapper-evaluator/
├── spec.yaml
└── README.md

prompts/L0-planning-feature-cycle-mapper-evaluator/
└── instructions.md
```

Wired against: [agents/L0-planning-feature-cycle-mapper/evaluation.md](../L0-planning-feature-cycle-mapper/evaluation.md) and [prompts/L0-planning-feature-cycle-mapper/template.md](../../prompts/L0-planning-feature-cycle-mapper/template.md) (fetched at runtime from GitHub `aava-skills@main`).
