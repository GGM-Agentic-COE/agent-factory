# L0-WF-idea-vision

Turns a product idea into a structured, checked idea brief
(`idea-brief.json`) in blob storage, ready for the Vision agents.

## Agents, in order

| Step | Agent | Does | Reads | Writes |
|---|---|---|---|---|
| 1 | [`L0-idea-intake`](../../agents/L0-idea-intake/README.md) | Extracts the problem, target users, value proposition, jurisdiction, success metrics and open questions from the idea note, shaped like the Idea Brief Template | `idea-note` and/or the uploaded idea file · GitHub: the template | Blob storage: `<product-name>/wf-<run-id>/idea-brief.json` |
| 2 | [`L0-idea-intake-evaluator`](../../agents/L0-idea-intake-evaluator/README.md) | Checks the brief against the rubric, the template, `product-name` and the idea note, fixes what it can, escalates the rest | Blob storage: step 1's file · `idea-note` and/or the uploaded file · GitHub: the rubric and the template | Blob storage: the same `idea-brief.json`, only when it corrected it · `idea-brief-evaluation.json`, always |

```
product-name, idea-note (text and/or uploaded file), template (GitHub)
        │
        ▼
L0-idea-intake ──► Blob storage: <product-name>/wf-<run-id>/idea-brief.json
        │
        │   idea-note, rubric + template (GitHub)
        ▼
L0-idea-intake-evaluator ──► Blob storage: same folder
                               idea-brief.json (re-saved only when corrected)
                               idea-brief-evaluation.json (always)
```

The evaluator finds the brief through the intake's
`content.document_reference.folder`; nobody passes the blob folder.

## Inputs

These are all the inputs the workflow asks for. Both agents use the same
names, so AAVA asks for each once.

| Input | Agents | Required | Value | Used for |
|---|---|---|---|---|
| `product-name` | Both | Yes | `HarvestLink` | `product_name` in the brief; the first segment of the blob folder `<product-name>/wf-<run-id>`; the evaluator checks both |
| `idea-note` | Both | Yes, unless a file is uploaded | The idea as typed text | The idea note: the only evidence a brief item may rest on; the evaluator checks every `traced_to` against it |
| Uploaded idea file | Both | No | `harvestlink-idea.md` (`.md` or `.txt`) | Used as the idea note when `idea-note` is empty, or added to it |

Not inputs:

| Item | Where it comes from |
|---|---|
| Run id | The `/app/<run-id>/` path of the run's uploaded files; the same for both agents. `workflow_execution_id` = `wf-<run-id>` |
| Blob folder | `<product-name>/wf-<run-id>`, passed to the evaluator in `content.document_reference` |
| Idea Brief Template | GitHub, fixed: `agentic-sdlc-knowledge-bases`, branch `architecture-kb`, `agent/agent-skills/L0-idea-intake/templates/idea-brief-template.json` |
| Rubric | GitHub, fixed: `agentic-sdlc-knowledge-bases`, branch `architecture-kb`, `agent/agent-skills/L0-idea-intake/evaluation/evaluation.md` |
| Jurisdiction | Decided by the intake from the idea note only: a stated or inferred country, else null with an open question |

## Tools (names as attached in AAVA)

| Tool | Agent | Calls per run | What it does here |
|---|---|---|---|
| `tool-L1-github-reader-secrets-manager-using-app` | Both | 1 each (+1 retry) | `repo`, `branch`, `folder_location`. Intake: the `templates` folder. Evaluator: the `L0-idea-intake` folder, which returns the rubric and the template in one recursive read |
| Blob storage writer | Both | Intake 1, evaluator up to 2 (+1 retry each) | `folder_name`, `file_name`, and `content` or `contents` as the attached writer names it. JSON only |
| Blob storage files reader | Evaluator | 1 (+1 retry) | `folder_name` = the intake folder, `file_names` = `["idea-brief.json"]` |

## Knowledge bases

None attached to either agent. The template and the rubric are read from
GitHub.

## Outputs

| Output | Where |
|---|---|
| Idea brief | Blob storage: `<product-name>/wf-<run-id>/idea-brief.json`, overwritten by the evaluator only when it corrected it |
| Evaluation | Blob storage: `<product-name>/wf-<run-id>/idea-brief-evaluation.json`, and the evaluator JSON: scores, 23 quality gates, findings, fixes and `final_decision` (`approved`, `fixed_and_approved` or `escalate_to_hitl`) |

## Before a run

1. **Inputs:** give `product-name` exactly as later agents should use it (it becomes the folder name), and either type the idea into `idea-note` or upload it.
2. **GitHub:** check that `agentic-sdlc-knowledge-bases` (branch `architecture-kb`) has `agent/agent-skills/L0-idea-intake/templates/idea-brief-template.json` and `agent/agent-skills/L0-idea-intake/evaluation/evaluation.md`, and that the GitHub App is installed on that repo.
3. **Tools:** attach the GitHub reader and the blob storage writer to both agents, and the blob storage files reader to the evaluator. Use the same storage as the Vision agents, so they find the brief.
