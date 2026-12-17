# L0-idea-intake-evaluator

## Purpose

Letting a generator grade its own homework defeats the point of a quality
gate. This agent is the independent, different-prompt check the
Generator→Evaluator pattern (S6) requires. It scores the `idea-brief.json`
produced by `L0-idea-intake` against the evaluation rubric, applies only
corrections the document itself supports, and reports a finding for
everything else, rather than trusting the generator's own self-assessment or
filling gaps with invented content.

## What does it do?

Second agent of the `L0-WF-idea-vision` workflow. Reads `idea-brief.json`
from blob storage (the folder L0-idea-intake reported), checks it
against the rubric and the Idea Brief Template, and produces:
- Independent scores (0.0–1.0) on 8 thresholded dimensions: accuracy, fix
  quality, completeness, grounding, schema compliance, traceability, metric
  classification, and execution reporting, drawn from the dimensions defined
  in the rubric
- A status (pass, fail, not_evaluated, or not_applicable) for each of 23
  quality gates, including template conformance, the product name and the
  jurisdiction
- Findings, each with category, specific issue, affected content, rubric
  criterion, severity, and whether a fix was applied
- Grounded fixes applied directly to the brief and written back to the same
  blob folder, rather than triggering a full re-generation
- The evaluation result, saved as `idea-brief-evaluation.json` in the same
  blob folder
- A final decision: approved, fixed_and_approved, or escalate_to_hitl

A dimension or gate that wasn't actually evaluated is reported as
`not_evaluated` with a null score, never as 0.0 or fail.

## How does it work?

1. Copies the folder from L0-idea-intake's `content.document_reference.folder`.
   No folder there → input-failure result
2. Reads `idea-brief.json` from that folder with the blob reader. If it
   can't be read or isn't valid JSON, it stops and returns an input-failure
   result without reading the rubric, scoring or fixing
3. Takes the original idea from `idea-note`, plus the uploaded file when
   one is given, to check every `traced_to`
4. Reads the rubric and the template from GitHub in one call (fixed
   location below; the reader is recursive). No evaluation KB is attached;
   the rubric is the only source of dimensions, thresholds and gates. If it
   can't be read, it doesn't invent any, and returns a fail with all scores
   `not_evaluated`
5. Checks `product_name` and the folder against `product-name`, the keys
   against the template, validates the structure, evaluates every applicable quality gate,
   scores each dimension, and records a finding for every failed criterion
6. Applies a fix only when the document or its source evidence directly
   supports it. A gap that can't be safely corrected stays in place and is
   reported as a finding
7. If fixes were applied, writes the corrected `idea-brief.json` back to the
   same folder (never a second location)
8. Always writes `idea-brief-evaluation.json` to the same folder
9. Returns the evaluation result as raw JSON, never ending on a tool call
   and never returning the brief itself

`workflow_execution_id` is copied from L0-idea-intake's output when present,
otherwise from the folder's last segment when it starts with `wf-`,
otherwise `wf-` + the run id from the `/app/<run-id>/` path, otherwise null. It is never generated.

## Inputs

| Input | Required | Value | Used for |
|---|---|---|---|
| `product-name` | Yes (workflow input, shared with L0-idea-intake) | `HarvestLink` | `product_name` and the folder's first segment must equal it |
| `idea-note` | Yes, unless a file is uploaded (shared) | The idea as typed text | The original idea: every `traced_to` must be a verbatim quote of it |
| Uploaded idea file | No | `harvestlink-idea.md` | Part of the original idea |

Not inputs:
- Blob folder — L0-idea-intake's `content.document_reference.folder`
- Rubric and template — fixed in the prompt: repo `agentic-sdlc-knowledge-bases`,
  branch `architecture-kb`, folder `agent/agent-skills/L0-idea-intake`,
  files `evaluation/evaluation.md` and `templates/idea-brief-template.json`
- `workflow_execution_id` — copied from L0-idea-intake's output, or the
  folder's `wf-` segment
- Output file names — `idea-brief.json` (corrected brief) and
  `idea-brief-evaluation.json` (evaluation result), both in the input folder

## Tools (names as attached in AAVA)

| Tool | Calls per run | What each call does |
|---|---|---|
| Blob storage files reader | 1 (+1 retry) | `folder_name` = the resolved folder, `file_names` = `["idea-brief.json"]` |
| `tool-L1-github-reader-secrets-manager-using-app` | 1 (+1 retry) | `repo`, `branch`, `folder_location` as above; uses `evaluation/evaluation.md` and `templates/idea-brief-template.json` |
| Blob storage writer | up to 2 (+1 retry each) | Parameters `folder_name`, `file_name` and the content parameter (`content` or `contents`, as the attached writer names it). Writes the corrected `idea-brief.json` (only when fixes were applied), then `idea-brief-evaluation.json` (always), both to the resolved folder. Content is always one valid JSON object, no Markdown |

Knowledge bases attached: **none**. The rubric comes from GitHub.

## Output

- **Type:** `evaluation_result`
- **Items:** `source_folder`, `evaluation_kb` (GitHub path and retrieval
  status), `threshold_used`, scores per dimension, `overall_score`, `pass`,
  status for all 23 quality gates, `findings[]`, `fixes_applied[]`,
  `artifact_reupload` (corrected brief), `evaluation_output` (evaluation
  file), `tools_invoked`, `guardrails_evaluated`, `unresolved_gaps`,
  `final_decision`. See `output_schema.json`
- **Saved to blob storage:** `<folder>/idea-brief-evaluation.json` always;
  `<folder>/idea-brief.json` overwritten only when fixes were applied
- **Input-failure result:** verdict fail, every score null and
  `not_evaluated`, `input_content_sufficient` fail with all other gates
  `not_evaluated`, one critical finding stating the exact reason, and
  `artifact_reupload` `not_attempted`

## Composition

```
agents/L0-idea-intake-evaluator/
├── spec.yaml
├── evaluation.md
├── output_schema.json
├── README.md
├── examples/
│   ├── input-01-minor-fix.json
│   ├── output-01-minor-fix.json
│   ├── input-02-legitimate-failure.json
│   └── output-02-legitimate-failure.json
└── golden/v1.0.0/
    ├── input-golden-01-harvestlink.json
    ├── golden-01-harvestlink.json
    ├── input-golden-02-unfixable.json
    └── golden-02-unfixable.json

prompts/L0-idea-intake-evaluator/
└── instructions.md
```

`examples/` and `golden/` are reference files for people only. No agent reads
them: they are not attached as a KB, not in any GitHub folder an agent reads,
and no prompt points to them.
