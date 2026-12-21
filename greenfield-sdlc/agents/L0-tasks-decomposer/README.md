# L0-tasks-decomposer

## Purpose

A Feature is still too coarse to hand to an engineer. This agent reads an Epic from Jira, finds the Features under it, and breaks each one into typed tasks (frontend, backend, qa, infra, data, design, devops, documentation). It grounds the tasks in the product's solution architecture page in Confluence. Every task belongs to one Feature, never to the Epic. Each task is sized under an effort ceiling and linked by dependency where one task's output gates another. The result is saved to S3.

## What does it do?

1. Checks the three inputs. If any is missing, it fails with `INSUFFICIENT_CONTEXT`.
2. Reads the page titled `<product-name>-solution-architecture` from the given Confluence space with `tool-L0-confluence-reader-using-page-title`. Without it the run fails with `REFERENCE_UNAVAILABLE`.
3. Reads the Epic and its children from Jira with `tool-L0-jira-reader`.
4. Keeps only children with real Feature content (Feature ID, parent Epic, description or Acceptance Criteria). Being a child is not enough. When two Features share a Feature ID, it decomposes only the one the Epic's Feature list names (else the highest Jira key) and reports the other as a "Duplicate Feature" gap.
5. For each Feature, infers the task types it needs from the Feature and the solution architecture, drafts tasks, estimates effort and splits any task over the ceiling (16 hours). Each task gets its Feature's Jira key; Epic-level work goes to the Feature it serves, or becomes a gap.
6. Gives each task 2 to 5 testable acceptance criteria, each tagged with the Feature criterion it serves, and 1 to 5 technical criteria taken from the solution architecture page, each tagged with its section. The uploader copies both into the Jira Task.
7. Links tasks: QA after implementation, frontend after the backend contract it uses, provisioning before its users, cross-Feature links from Jira.
8. Runs a self-check, then saves `task-breakdown.md` and `tasks.json` to `<product-name>/<workflow_execution_id>` in S3 with `tool-L0-s3-writer`.
9. Returns the tasks, gaps and both S3 locations in `artifacts[].storage`.

This agent starts the run: it generates a new `workflow_execution_id`.

## Inputs

These three are the only inputs.

| Input | Placeholder | Required | Description |
|-------|-------------|----------|-------------|
| Confluence space key | `{{confluence-space-key}}` | ✓ | Space that holds the `<product-name>-solution-architecture` page. |
| Jira Epic id | `{{jira-epic-id}}` | ✓ | Jira key of the Epic, e.g. `AS-626`. Only the first key is used. |
| Product name | `{{product-name}}` | ✓ | The product's name exactly as used in Confluence page titles and S3 folders, e.g. `HarvestLink`. |

Everything else is derived: the page title is `<product-name>-solution-architecture`; the S3 folder is `<product-name>/<workflow_execution_id>`; the effort ceiling is 16 hours unless the request text states another number.

## Tools

| AAVA tool | Calls | Purpose |
|-----------|-------|---------|
| `tool-L0-confluence-reader-using-page-title` | 1 (retry 1) | Reads `<product-name>-solution-architecture` from the given space |
| `tool-L0-jira-reader` | 1 (retry 1) | Reads the Epic and its children, `{"keys": ["<epic_key>"], "maxDepth": 2}` |
| `tool-L0-s3-writer` | 2 (retry 1 each) | Saves `task-breakdown.md` and `tasks.json` to `<product-name>/<workflow_execution_id>` |

## Output

- **Type:** `task_breakdown`
- **Items:** `tasks[]` (task_id `T-<feature ref>.<seq>`, feature_key, type, effort, blocks/blocked_by, summary, confidence, citation) and `gaps[]`
- **Artifacts in S3:**
  - `task-breakdown.md`: per-Feature task tables and task detail
  - `tasks.json`: the tasks and gaps, with product name, space key and Epic key, for the evaluator and the Jira uploader
- **Status:** `success`, `partial` (an S3 save failed) or `failed` (`INSUFFICIENT_CONTEXT`: an input missing or no valid Feature; `REFERENCE_UNAVAILABLE`: solution architecture page not read; `SOURCE_UNAVAILABLE`: Jira read failed)
- **Summary:** plain-text `execution_summary`

## Composition

```
agents/L0-tasks-decomposer/
├── spec.yaml
├── evaluation.md
└── README.md

prompts/L0-tasks-decomposer/
└── instructions.md
```
