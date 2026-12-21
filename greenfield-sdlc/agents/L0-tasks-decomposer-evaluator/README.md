# L0-tasks-decomposer-evaluator

## Purpose

The tasks decomposer's self-check is light: complete, no placeholders, ids valid. This evaluator does the deeper check against Jira and the solution architecture: was each Feature real, each task under a Feature and never the Epic, each task type justified, each oversized task split, each dependency right, each task consistent with the architecture, and its acceptance and technical criteria right. It fixes what is wrong in the generator's files in S3 and returns a verdict.

## What does it do?

1. Takes the run folder (`<product-name>/<workflow_execution_id>`) and ids from the generator's output.
2. Reads `tasks.json` and `task-breakdown.md` from that folder with `tool-L0-s3-files-reader`.
3. Reads `<product-name>-solution-architecture` from Confluence with `tool-L0-confluence-reader-using-page-title`, using the product name and space key saved in `tasks.json`.
4. Re-reads the Epic and its children with `tool-L0-jira-reader` and decides on its own which children are valid Features. A Feature that repeats another's Feature ID is accepted as a legitimate gap, never a reason to reject.
5. Checks every task: it belongs to a valid Feature and never the Epic, justified type, effort within 16 hours (or the run's ceiling), correct two-way dependencies, citation that resolves, in scope, task id `T-<feature ref>.<seq>`, consistent with the solution architecture, testable acceptance criteria traced to the Feature, and technical criteria that match the architecture page.
6. Checks every valid Feature is covered by tasks or a legitimate gap, and that the two files agree.
7. Applies every fix to both files, saves `task-evaluation.md` to the folder, and saves corrected `tasks.json` and `task-breakdown.md` over the originals when anything changed.
8. Returns `approved`, `fixed_and_approved` or `rejected` with scores.

It copies the generator's `workflow_execution_id`; it never makes a new one.

## Inputs

| Input | Placeholder | Required | Description |
|-------|-------------|----------|-------------|
| Generator output | none (passed by the workflow) | ✓ | The tasks decomposer's AgentOutput. Run on its own, paste the JSON or just the S3 folder, e.g. `HarvestLink/wf-…`, in the request. |

Everything else is derived: the run folder from the generator's `artifacts[].storage.folder`; the Epic key, product name, Confluence space key and effort ceiling from `tasks.json`. The rubric is read from a fixed GitHub location. If the solution architecture page or the rubric can't be read, the run fails with `REFERENCE_UNAVAILABLE`.

## Tools

| AAVA tool | Calls | Purpose |
|-----------|-------|---------|
| `tool-L0-s3-files-reader` | 1 (retry 1) | Reads `tasks.json` and `task-breakdown.md` from the run folder |
| `tool-L0-github-reader-using-app` | 1 (retry 1) | Reads the rubric (`evaluation.md`) from `aava-skills`, branch `main`, `agents/L0-tasks-decomposer-evaluator/evaluation` |
| `tool-L0-confluence-reader-using-page-title` | 1 (retry 1) | Reads `<product-name>-solution-architecture` from the space in `tasks.json` |
| `tool-L0-jira-reader` | 1 (retry 1) | Re-reads the Epic and its children, `{"keys": ["<epic_key>"], "maxDepth": 2}` |
| `tool-L0-s3-writer` | 1 to 3 (retry 1 each) | Saves `task-evaluation.md`; saves corrected `tasks.json` and `task-breakdown.md` only when fixed |

## Rubric

Nothing is attached on AAVA. The rubric is read from GitHub at a fixed location: `aava-skills`, branch `main`, `agents/L0-tasks-decomposer-evaluator/evaluation/evaluation.md`. It is a copy of this folder's `evaluation.md`; edit both together.

## Output

- **Type:** `task_breakdown_evaluation`
- **Items:** `verification_results[]`, `feature_coverage[]`, `children_skipped[]`, `file_consistency`, `fixes_applied[]`
- **Verdict:** `final_decision` with overall, faithfulness, hallucination, consistency, citation and architecture-alignment scores
- **Artifacts in S3 (same run folder):** `task-evaluation.md` always; corrected `tasks.json` and `task-breakdown.md` when fixed
- **Status:** `success`, `partial` (report not saved) or `failed` (`INSUFFICIENT_CONTEXT`, `SOURCE_UNAVAILABLE`, `UPSTREAM_FAILED`, `REFERENCE_UNAVAILABLE`)

## Composition

```
agents/L0-tasks-decomposer-evaluator/
├── spec.yaml
├── evaluation.md      # this agent's own quality bar; copied to aava-skills agents/L0-tasks-decomposer-evaluator/evaluation
└── README.md

prompts/L0-tasks-decomposer-evaluator/
└── instructions.md
```
