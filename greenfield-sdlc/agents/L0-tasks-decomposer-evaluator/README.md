# L0-tasks-decomposer-evaluator

## Purpose

The tasks decomposer's self-check is light. This evaluator does the deeper check against Jira and the solution architecture. It asks three questions:

- **Is each Feature real?**
- **Is each Feature's cycle complete?** The standard units are present, the conditional units appear exactly when they apply, there are no central-tier units, and the risk tier is right.
- **Is each Work Unit right?** It is under a Feature and never the Epic, right-sized, placed correctly, and gated by design approval when it is a build unit. It is consistent with the architecture and its criteria and testing are correct.

It fixes what is wrong in the generator's files in S3 and returns a verdict.

## What does it do?

1. Takes the run folder (`<product-name>/<workflow_execution_id>`) and ids from the generator's output.
2. Reads `tasks.json` and `task-breakdown.md` from that folder with `tool-L0-s3-files-reader`.
3. Reads its rubric from GitHub, at a fixed location.
4. Reads `<product-name>-solution-architecture` from Confluence with `tool-L0-confluence-reader-using-page-title`, using the product name and space key saved in `tasks.json`.
5. Re-reads the Epic and its children with `tool-L0-jira-reader` and decides on its own which children are valid Features. A Feature that repeats another's Feature ID is accepted as a legitimate gap, never a reason to reject.
6. Checks each Feature's cycle:
   - the standard units by day
   - the conditional units (data, integration, screen and platform design; contract verification)
   - no integration or regression + NFR units
   - the risk tier and design approver
   - the capacity gap
7. Checks every Work Unit:
   - belongs to a valid Feature, never the Epic
   - passes T1 to T5 and the 8-hour ceiling
   - kind, layer, owner, agents and day are valid
   - dependencies are right, and every build unit is blocked by design approval
   - the citation resolves, the unit is in scope and its id is valid
   - it is consistent with the solution architecture
   - its acceptance criteria, technical criteria, testing and verification_ref are right
8. Checks every valid Feature is covered, and that the two files agree.
9. Applies every fix to both files: it inserts missing units, splits oversized ones and renumbers ids. It saves `task-evaluation.md` to the folder, and saves corrected `tasks.json` and `task-breakdown.md` over the originals when anything changed.
10. Returns `approved`, `fixed_and_approved` or `rejected` with scores.

It copies the generator's `workflow_execution_id`; it never makes a new one.

## Inputs

| Input | Placeholder | Required | Description |
|-------|-------------|----------|-------------|
| Generator output | none (passed by the workflow) | ✓ | The tasks decomposer's AgentOutput. Run on its own, paste the JSON or just the S3 folder, e.g. `HarvestLink/wf-…`, in the request. |

Everything else is derived:

- The run folder comes from the generator's `artifacts[].storage.folder`.
- The Epic key, product name, Confluence space key and unit effort ceiling come from `tasks.json`. The ceiling defaults to 8 hours.
- The rubric is read from a fixed GitHub location.

If the solution architecture page or the rubric can't be read, the run fails with `REFERENCE_UNAVAILABLE`.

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

- **Type:** `task_breakdown_evaluation` (schema 2.0)
- **Items:**
  - `cycle_checks[]`
  - `verification_results[]`
  - `feature_coverage[]`
  - `children_skipped[]`
  - `file_consistency`
  - `fixes_applied[]`
- **Verdict:** `final_decision`, with these scores:
  - overall
  - faithfulness
  - hallucination
  - consistency
  - citation
  - architecture alignment
  - cycle completeness
- **Artifacts in S3 (same run folder):** `task-evaluation.md` always; corrected `tasks.json` and `task-breakdown.md` when fixed.
- **Status:** `success`, `partial` or `failed`.
  - `partial`: the report was not saved.
  - `failed` reasons: `INSUFFICIENT_CONTEXT`, `SOURCE_UNAVAILABLE`, `UPSTREAM_FAILED`, `REFERENCE_UNAVAILABLE`.

## Composition

```
agents/L0-tasks-decomposer-evaluator/
├── spec.yaml
├── evaluation.md      # this agent's own quality bar; copied to aava-skills agents/L0-tasks-decomposer-evaluator/evaluation
└── README.md

prompts/L0-tasks-decomposer-evaluator/
└── instructions.md
```
