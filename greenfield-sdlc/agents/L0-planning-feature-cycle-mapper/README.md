# L0-planning-feature-cycle-mapper

## Purpose

Assigns each plannable ranked feature from the Confluence `<ProductName>-prioritised-backlog` page to the 5-day cycle(s) of one Program Increment (PI). It enforces dependency order and cycle capacity without breaking backlog rank, splits features larger than one cycle into Story A and Story B, excludes unplannable items (including features with pending `effort_estimate` from upstream `COD` scoring) into `gaps[]` and Section 6, and writes `feature-cycle-plan.md` to S3 for independent evaluation before story decomposition.

## What does it do?

Accepts:
- `{{ProductName}}` from the user (required)
- `{{confluence-space-key}}` for reading `{{ProductName}}-prioritised-backlog` from Confluence (no S3 reads and no fallback sources)
- Document template (`template.md`) fetched from GitHub (`repo_name = "aava-skills"`, `branch = "main"`, `folder_location = "agent-skills/L0-planning-feature-cycle-mapper/templates"`)

Produces:
- Structured `AgentOutput` (`content.type = cycle_plan`, `schema_version = 3.1`) containing `feature_assignments[]`, `gaps[]`, `summary_table`, and `input_summary.parameters.ProductName`
- A rendered `feature-cycle-plan.md` document (from `template.md`) stored in S3 under `folder_name = "<workflow_execution_id>"` (never publishes to Confluence — the downstream evaluator owns verification and Confluence publishing)

## How does it work?

1. Validates `{{ProductName}}` and extracts `template.md` from GitHub (`agent-skills/L0-planning-feature-cycle-mapper/templates`).
2. Extracts `{{ProductName}}-prioritised-backlog` strictly from Confluence (`{ title = "{{ProductName}}-prioritised-backlog", space_key = "{{confluence-space-key}}" }`) and copies `<workflow_execution_id>` from its `Workflow Execution ID` field (generating `wf-<uuid>` only if absent) and a fresh `execution_id` (`exec-<uuid>`).
3. Parses ranked features verbatim from Section 4 `Prioritised Roadmap`, then excludes unplannable features before placement: missing/non-numeric `effort_estimate` (`missing_effort`), `epic_not_ready`, unknown or left-out dependencies (`unknown_dependency` / `blocked_by_unplanned`), and `effort > 2 × cycle_capacity_effort` (`feature_too_large`).
4. Places eligible features in rank order into `C-01` … `C-15` strictly after every dependency's `end_cycle_id` (`C-00` is reserved; fixed configuration: `pi_cycles = 16`, `cycle_capacity_effort = 8`).
5. Splits features with `cycle_capacity_effort < effort <= 2 × cycle_capacity_effort` into Story A (`ceil(effort/2)`) and Story B (`floor(effort/2)`, strictly after Story A); leaves out the whole feature (`capacity_overflow`) if Story B cannot fit.
6. Numbers stories `US-001, US-002 …` across the PI, renders `content.summary_table`, fills `template.md` verbatim into `feature-cycle-plan.md`, saves it to S3 under `<workflow_execution_id>`, and returns `AgentOutput`.

## Input

- **Source:** Confluence (`{{ProductName}}-prioritised-backlog`), GitHub (`aava-skills@main` for `template.md`) — no S3 reads and no fallback sources
- **Required:**
  - `{{ProductName}}` — product name used for document metadata and Confluence lookup
  - `{{confluence-space-key}}` — Confluence space key for `{{ProductName}}-prioritised-backlog`
- **Fixed configuration:**
  - Planning cadence: `pi_cycles = 16` (`C-00` reserved setup + `C-01`–`C-15` feature cycles), `cycle_capacity_effort = 8`
  - GitHub Reader: `repo_name = "aava-skills"`, `branch = "main"`, `folder_location = "agent-skills/L0-planning-feature-cycle-mapper/templates"`
  - Confluence Reader: `title = "{{ProductName}}-prioritised-backlog"`, `space_key = "{{confluence-space-key}}"`

## Output

- **Type:** `cycle_plan` (`schema_version = "3.1"`)
- **Items:** `feature_assignments[]`, `gaps[]` (`missing_effort`, `epic_not_ready`, `unknown_dependency`, `blocked_by_unplanned`, `feature_too_large`, `capacity_overflow`, `mvp_scope_unknown`)
- **Summary table:** `content.summary_table` markdown table restating all assignments plus a total row
- **Artifact:** `feature-cycle-plan.md` written to S3 (`folder_name = "<workflow_execution_id>"`)
- **Summary:** plain-text `execution_summary` bullets covering counts, splits, exclusions, reflection fixes, guardrails, tools invoked, and gaps

## Composition

```text
agents/L0-planning-feature-cycle-mapper/
├── spec.yaml
├── evaluation.md
└── README.md

prompts/L0-planning-feature-cycle-mapper/
├── instructions.md
└── template.md
```
