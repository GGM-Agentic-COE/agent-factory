# L0-inception-task-generator

## Purpose

A Feature is still too coarse to hand to an engineer. This agent reads an Epic from Jira, finds the Features under it, and breaks each one into typed tasks (frontend, backend, qa, infra, data, design, devops, documentation). Each task is sized under an effort ceiling and linked by dependency where one task's output gates another. The result is saved to S3.

## What does it do?

1. Reads the Epic and its children from Jira with `tool-L0-jira-reader`.
2. Keeps only children with real Feature content (Feature ID, parent Epic, description or Acceptance Criteria). Being a child is not enough.
3. For each Feature, infers the task types it needs, drafts tasks, estimates effort and splits any task over the ceiling (16 hours).
4. Links tasks: QA after implementation, frontend after the backend contract it uses, provisioning before its users, cross-Feature links from Jira.
5. Runs a self-check, then saves `task-breakdown.md` and `tasks.json` to `<product>/<workflow_execution_id>` in S3 with `tool-L0-s3-writer`.
6. Returns the tasks, gaps and both S3 locations in `artifacts[].storage`.

This agent starts the run: it generates a new `workflow_execution_id`.

## Inputs

| Input | Placeholder | Required | Description |
|-------|-------------|----------|-------------|
| Epic key | `{{epic_key}}` | ✓ | Jira key of the Epic, e.g. `HL-12`. Only the first key is used. |

Everything else is derived: the effort ceiling is 16 hours unless the request text states another number; the S3 folder is `<product>/<workflow_execution_id>`, where `<product>` is the product named in the Epic, or else the Jira project key.

## Tools

| AAVA tool | Calls | Purpose |
|-----------|-------|---------|
| `tool-L0-jira-reader` | 1 (retry 1) | Reads the Epic and its children, `{"keys": ["<epic_key>"], "maxDepth": 2}` |
| `tool-L0-s3-writer` | 2 (retry 1 each) | Saves `task-breakdown.md` and `tasks.json` to `<product>/<workflow_execution_id>` |

## Output

- **Type:** `task_breakdown`
- **Items:** `tasks[]` (task_id, feature_key, type, effort, blocks/blocked_by, summary, confidence, citation) and `gaps[]`
- **Artifacts in S3:**
  - `task-breakdown.md`: per-Feature task tables and task detail
  - `tasks.json`: the tasks and gaps, for the evaluator and the Jira writer step
- **Status:** `success`, `partial` (an S3 save failed) or `failed` (`INSUFFICIENT_CONTEXT`: no valid Epic key or no valid Feature; `SOURCE_UNAVAILABLE`: Jira read failed)
- **Summary:** plain-text `execution_summary`

## Composition

```
agents/L0-inception-task-generator/
├── spec.yaml
├── evaluation.md
└── README.md

prompts/L0-inception-task-generator/
└── instructions.md
```
