# L0-tasks-decomposer

## Purpose

A Feature is still too coarse to hand to a team. This agent reads an Epic from Jira, finds the Features under it, and breaks each Feature into typed engineering tasks: frontend, backend, data, infra, devops, qa, design and documentation. Each task is right-sized, estimated and carries its own tests. Tasks are grounded in the product's solution architecture page in Confluence. Every task belongs to one Feature, never to the Epic. The result is saved to S3.

## What does it do?

1. Checks the three inputs. If any is missing, it fails with `INSUFFICIENT_CONTEXT`.
2. Reads one example task breakdown from `aava-skills` (branch `main`, `agents/L0-tasks-decomposer/examples`) with `tool-L0-github-reader-using-app`. It uses the example only to match format, level of detail and wording, and never copies its content. If the example can't be read, the run carries on without it.
3. Reads the page titled `<product-name>-solution-architecture` from the given Confluence space with `tool-L0-confluence-reader-using-page-title`. Without it the run fails with `REFERENCE_UNAVAILABLE`.
4. Reads the Epic and its children from Jira with `tool-L0-jira-reader`.
5. Keeps only children with real Feature content (Feature ID, parent Epic, description or Acceptance Criteria). Being a child is not enough. When two Features share a Feature ID, it decomposes only the one the Epic's Feature list names (else the highest Jira key) and reports the other as a "Duplicate Feature" gap.
6. For each Feature, picks only the task types it needs. It writes one task per coherent change on one layer, for example one migration set, one group of endpoints, one screen flow or one Terraform change.
7. Checks every task against five sizing checks:
   - T1: one coherent thing.
   - T2: needs only the components it changes.
   - T3: independently verifiable.
   - T4: one layer.
   - T5: at most 2 sibling dependencies.

   A task over 16 hours, tests included, is split.
8. Adds at most one qa task per Feature: its integration and NFR suite. It does this only when the Feature has a cross-service flow or a non-functional target on the page. Acceptance scenarios belong to the testing agents, not to these tasks.
9. Gives each task:
   - **Acceptance criteria:**
     - Build tasks: 3 to 6 in Given/when/then form, naming the endpoint, screen, field, entity or event and the result, with at least one failure or boundary case.
     - qa, design and documentation: 2 to 4.
     - Every criterion is tagged `(<feature_key> AC-n)`.
   - **Technical criteria:** 1 to 6 taken from the page, each `<Area>: …` (Component, Interface, Data, Security, Performance, Observability or Platform), tagged `(SA: <section>)`.
   - **Testing lines** (build tasks only): 1 to 4, each with its tier, which is `feature`, `contract` or `integration`.
10. Runs a self-check. Then it saves `task-breakdown.md` and `tasks.json` to `<product-name>/<workflow_execution_id>` in S3 with `tool-L0-s3-writer`. Every call carries the complete file.
11. Returns a short task index, totals, gaps and both S3 locations in `artifacts[].storage`. The full tasks live only in the two files, which keeps the response small.

This agent starts the run: it generates a new `workflow_execution_id`.

## Inputs

These three are the only inputs.

| Input | Placeholder | Required | Description |
|-------|-------------|----------|-------------|
| Confluence space key | `{{confluence-space-key}}` | ✓ | Space that holds the `<product-name>-solution-architecture` page. |
| Jira Epic id | `{{jira-epic-id}}` | ✓ | Jira key of the Epic, e.g. `AS-626`. Only the first key is used. |
| Product name | `{{product-name}}` | ✓ | The product's name exactly as used in Confluence page titles and S3 folders, e.g. `HarvestLink`. |

Everything else is derived:

- The page title is `<product-name>-solution-architecture`.
- The example is read from a fixed GitHub location: `aava-skills`, branch `main`, `agents/L0-tasks-decomposer/examples`. It is a copy of `Document/tasks-decomposer-example/aava-skills-examples/task-breakdown-example.md`; edit both together.
- The S3 folder is `<product-name>/<workflow_execution_id>`.
- The task effort ceiling is 16 hours, unless the request text states another number.

## Tools

| AAVA tool | Calls | Purpose |
|-----------|-------|---------|
| `tool-L0-github-reader-using-app` | 1 (retry 1) | Reads the example task breakdown from `aava-skills`, branch `main`, `agents/L0-tasks-decomposer/examples` |
| `tool-L0-confluence-reader-using-page-title` | 1 (retry 1) | Reads `<product-name>-solution-architecture` from the given space |
| `tool-L0-jira-reader` | 1 (retry 1) | Reads the Epic and its children, `{"keys": ["<epic_key>"], "maxDepth": 2}` |
| `tool-L0-s3-writer` | 2 (retry 1 each) | Saves `task-breakdown.md` and `tasks.json` to `<product-name>/<workflow_execution_id>` |

## Output

- **Type:** `task_breakdown` (schema 3.0)
- **Items** (an index only):
  - `totals`: Features, tasks, effort, gaps and counts by type.
  - `tasks[]`: `task_id`, `feature_key`, `title`, `task_type`, `effort_hours`, `blocked_by`.
  - `gaps[]`.
- **Artifacts in S3:**
  - `task-breakdown.md`: one section per Feature, with a task table and a detail section per task (description, acceptance criteria, technical criteria, testing).
  - `tasks.json`: every task with all its fields, plus the gaps, product name, space key and Epic key. Each task has:
    - `task_id` (`T-<feature ref>.<task seq>`) and `feature_key`
    - `task_type`, `effort_hours`, `blocks` and `blocked_by`
    - `acceptance_criteria`, `technical_criteria` and `testing`
    - `confidence` and `citation`

    The evaluator and the Jira uploader read this file.
- **Status:** `success`, `partial` or `failed`.
  - `partial`: an S3 save failed.
  - `failed`, with one of these reasons:
    - `INSUFFICIENT_CONTEXT`: an input is missing or there is no valid Feature.
    - `REFERENCE_UNAVAILABLE`: the solution architecture page was not read.
    - `SOURCE_UNAVAILABLE`: the Jira read failed.
- **Summary:** plain-text `execution_summary`.

## Composition

```
agents/L0-tasks-decomposer/
├── spec.yaml
├── evaluation.md
└── README.md

prompts/L0-tasks-decomposer/
└── instructions.md
```
