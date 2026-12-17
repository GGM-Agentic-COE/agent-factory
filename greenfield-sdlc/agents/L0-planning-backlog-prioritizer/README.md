# L0-planning-backlog-prioritizer

## Purpose

Feature decomposition and impact assessment identify *what* capabilities are needed and *which* components or requirements they touch — but not *the deterministic build order*. This agent closes that gap: it reads decomposed features directly from Jira (their `Value scoring` block and `Dependencies` section), computes Cost of Delay (`COD`) priority scores, weights sequencing by release scope and downstream dependency unblocking (`PR-01`–`PR-05`), optionally cross-checks FR coverage and component dependencies against Confluence `<ProductName>-impact-assessment`, and writes `prioritized-backlog.md` to S3 for independent evaluation.

## What does it do?

Accepts:
- `{{ProductName}}` from the user (required)
- Jira Epic key (`{{jira-epic-key}}`, preferred) or explicit feature keys (`{{jira-feature-keys}}`)
- Best practices (`standards`) and document template (`template.md`) read from GitHub (`repo_name = "aava-skills"`, `branch = "main"`)
- Optional `<ProductName>-impact-assessment` page from Confluence (`space_key = "AAVAKB"`)
- Optional `{{approver}}`

Produces:
- Structured `AgentOutput` (`content.type = prioritized_backlog`, `schema_version = 1.1`) containing `prioritized_features[]`, `gaps[]`, and `input_summary.parameters.ProductName`
- A rendered `prioritized-backlog.md` document (from `template.md`) stored in S3 under `folder_name = "<workflow_execution_id>"`
- Transparent gaps (`PR-05`) and Section 7 decisions (`BD-01`…) for missing numeric inputs, malformed `FR-\d{3}` IDs, proposed scores, pending job sizes, out-of-scope blockers, or advisory IA-suggested dependencies

## How does it work?

1. Generates a fresh `workflow_execution_id` (`wf-<uuid>`) for the workflow run and a fresh `execution_id` (`exec-<uuid>`).
2. Validates `{{ProductName}}` and Jira scope (`{{jira-epic-key}}` or `{{jira-feature-keys}}`); fetches Jira issues via `jira issue reader tool`.
3. Fetches shared best practices (`agent-skills/L0-planning-backlog-prioritizer/standards`) and `template.md` (`agent-skills/L0-planning-backlog-prioritizer/templates`) from GitHub (`repo_name = "aava-skills"`, `branch = "main"`).
4. Optionally fetches `{ "title": "{{ProductName}}-impact-assessment", "space_key": "AAVAKB" }` via `confluence reader tool` (continues cleanly with `[TO BE CONFIRMED]` coverage if unavailable).
5. Extracts verbatim `Value scoring`, `Dependencies`, `Requirements implemented`, and `Classification` / `Mvp rationale` from each feature's Jira description (no invented inputs; no `value_scoring_inputs` overrides; Jira `Rank` ignored).
6. Applies hardcoded `scoring_method = "COD"` (`BV + TC + RR`, regardless of `Model:` in Jira; `Job Size` is optional and reported as `N/A` if non-numeric). Features missing required numeric inputs or participating in dependency cycles are placed in `gaps[]` (`PR-05`).
7. Builds the Jira-only dependency graph (`unblocked_count` = direct + transitive reachable in-scope features) and runs the deterministic ranking loop (`PR-01` MVP first → `PR-02` blockers first → `PR-03` unblocks ≥ 3 → `PR-04` order key).
8. Populates `template.md` verbatim, writes `prioritized-backlog.md` to S3 under `<workflow_execution_id>`, runs silent reflection checks, and returns `AgentOutput` JSON (without inline document prose).

## Input

- **Source:** Jira (Epic `children[]` or feature issues), GitHub (`aava-skills@main`), Confluence (`AAVAKB`, optional)
- **Required:**
  - `{{ProductName}}` — product name used for document metadata and `<ProductName>-impact-assessment` lookup
  - `{{jira-epic-key}}` (preferred) or `{{jira-feature-keys}}` — in-scope Jira feature issues
- **Optional:**
  - `{{approver}}` — approver name (defaults to `[TO BE CONFIRMED]`)
- **Fixed configuration:**
  - `scoring_method = "COD"` (hardcoded while `Job Size` in Jira is pending)
  - GitHub Reader: `repo_name = "aava-skills"`, `branch = "main"`, `folder_location` = `agent-skills/L0-planning-backlog-prioritizer/standards` & `agent-skills/L0-planning-backlog-prioritizer/templates`
  - Confluence Reader: `title = "{{ProductName}}-impact-assessment"`, `space_key = "AAVAKB"`

## Output

- **Type:** `prioritized_backlog` (`schema_version = "1.1"`)
- **Items:** `prioritized_features[]` (rank, raw score rank, COD score, value/effort, unblocked count, dependency links, release tag, distilled `<= 150` char summary, Jira citations) and `gaps[]`
- **Artifact:** `prioritized-backlog.md` written to S3 (`folder_name = "<workflow_execution_id>"`)
- **Summary:** plain-text `execution_summary` bullets covering counts, rank adjustments, reflection fixes, guardrails, tools invoked, and gaps

## Composition

```text
agents/L0-planning-backlog-prioritizer/
├── spec.yaml
├── evaluation.md
└── README.md

prompts/L0-planning-backlog-prioritizer/
├── instructions.md
└── template.md

greenfield-sdlc-kbs/
└── kb-L0-backlog-prioritizer-best-practices.md
```
