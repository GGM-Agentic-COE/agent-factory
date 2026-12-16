# L0-inception-task-generator-evaluator

## Purpose

The task generator's self-check is light: complete, no placeholders, ids valid. This evaluator does the deeper check against Jira itself: was each Feature real, each task type justified, each oversized task split, each dependency right. It fixes what is wrong in the generator's files in S3 and returns a verdict.

## What does it do?

1. Takes the run folder (`<product>/<workflow_execution_id>`) and ids from the generator's output.
2. Reads `tasks.json` and `task-breakdown.md` from that folder with `tool-L0-s3-files-reader`.
3. Re-reads the Epic and its children with `tool-L0-jira-reader` and decides on its own which children are valid Features.
4. Checks every task: valid Feature, justified type, effort within 16 hours (or the run's ceiling), correct two-way dependencies, citation that resolves in Jira, and in scope.
5. Checks every valid Feature is covered by tasks or a legitimate gap, and that the two files agree.
6. Applies every fix to both files, saves `task-evaluation.md` to the folder, and saves corrected `tasks.json` and `task-breakdown.md` over the originals when anything changed.
7. Returns `approved`, `fixed_and_approved` or `rejected` with scores.

It copies the generator's `workflow_execution_id`; it never makes a new one.

## Inputs

| Input | Placeholder | Required | Description |
|-------|-------------|----------|-------------|
| Generator output | none (passed by the workflow) | ✓ | The task generator's AgentOutput. Run on its own, paste the JSON or just the S3 folder, e.g. `HarvestLink/wf-…`, in the request. |
| Rubric repo | `{{rubric_repo}}` | ✓ | GitHub repository holding the rubric, e.g. `Schreiber-Foods/aava-skills`. |
| Rubric branch | `{{rubric_branch}}` | ✓ | Branch to read, e.g. `main`. |
| Rubric folder | `{{rubric_folder}}` | ✓ | Folder holding the rubric file (name ending in `evaluation.md`), e.g. `L0-inception-task-generator/evaluation`. |

Everything else is derived: the run folder from the generator's `artifacts[].storage.folder`, the Epic key and effort ceiling from `tasks.json`. If any rubric input is empty or the file can't be read, the run fails with `REFERENCE_UNAVAILABLE`.

## Tools

| AAVA tool | Calls | Purpose |
|-----------|-------|---------|
| `tool-L0-s3-files-reader` | 1 (retry 1) | Reads `tasks.json` and `task-breakdown.md` from the run folder |
| `tool-L0-github-reader-using-app` | 1 (retry 1) | Reads the rubric (`evaluation.md`) from the rubric repo, branch and folder |
| `tool-L0-jira-reader` | 1 (retry 1) | Re-reads the Epic and its children, `{"keys": ["<epic_key>"], "maxDepth": 2}` |
| `tool-L0-s3-writer` | 1 to 3 (retry 1 each) | Saves `task-evaluation.md`; saves corrected `tasks.json` and `task-breakdown.md` only when fixed |

## Rubric

Nothing is attached on AAVA. The rubric is read from GitHub: the file ending in `evaluation.md` in the given repo, branch and folder. It is a copy of this folder's `evaluation.md`; edit both together.

## Output

- **Type:** `task_breakdown_evaluation`
- **Items:** `verification_results[]`, `feature_coverage[]`, `children_skipped[]`, `file_consistency`, `fixes_applied[]`
- **Verdict:** `final_decision` with overall, faithfulness, hallucination, consistency and citation scores
- **Artifacts in S3 (same run folder):** `task-evaluation.md` always; corrected `tasks.json` and `task-breakdown.md` when fixed
- **Status:** `success`, `partial` (report not saved) or `failed` (`INSUFFICIENT_CONTEXT`, `SOURCE_UNAVAILABLE`, `UPSTREAM_FAILED`, `REFERENCE_UNAVAILABLE`)

## Composition

```
agents/L0-inception-task-generator-evaluator/
├── spec.yaml
├── evaluation.md      # this agent's own quality bar; copied to the rubric folder on GitHub
└── README.md

prompts/L0-inception-task-generator-evaluator/
└── instructions.md
```
