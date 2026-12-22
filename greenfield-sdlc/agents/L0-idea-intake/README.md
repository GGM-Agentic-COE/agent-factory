# L0-idea-intake

## Purpose

Every Phase 0 agent downstream (market analysis, regulatory feasibility,
vision synthesis) needs the same structured starting facts about an idea.
Without this agent, each would re-read and re-interpret a raw, inconsistently-
written idea brief independently, and drift from each other on basic facts
like who the target user actually is. This agent is the single point where a
raw idea becomes a structured, traceable brief. It is the first agent of
`L0-WF-idea-vision`; nothing sits upstream of it.

## What does it do?

First agent of the `L0-WF-idea-vision` workflow. Takes the idea note
(typed text, an uploaded file, or both) and produces, in the shape of the
Idea Brief Template read from GitHub:
- `product_name`: the `product-name` input, verbatim
- A problem statement (1-3 sentences, grounded in the idea note)
- One or more target user segments (`TU-01`, `TU-02`, ...)
- A value proposition
- Jurisdiction: the one country whose law governs the idea (name + ISO code),
  `stated` when the text names it, `inferred` from a single-country signal
  such as a national regulator, or `null` + an open question when the text
  gives none
- Success metrics (`SM-01`, ...), each explicitly marked `stated` (in the
  idea note) or `suggested` (inferred, never presented as if the idea note
  said it)
- Open questions the idea note left unresolved (`OQ-01`, ...)

It never invents a fact the idea note doesn't support. If the idea note is
too vague to ground a problem statement, at least one target user, and a
value proposition, it fails explicitly (`INSUFFICIENT_CONTEXT`) rather than
filling gaps with plausible-sounding guesses. On success it stores the brief
as `idea-brief.json` in blob storage for the evaluator and the Vision
agents.

## How does it work?

1. Reads the two inputs. The idea note is the `idea-note` text; when a file
   is uploaded, it is used as the
   idea note, or added to the typed text
2. Takes the run id from the `/app/<run-id>/` path of the run's uploaded files
   (AAVA passes no workflow id variable; every agent in the run sees the
   same id): `workflow_execution_id` = `wf-<run-id>`
3. Fails fast with `INSUFFICIENT_CONTEXT` when `product-name` or the idea
   note is missing, or the idea note can't ground all three core fields
4. Reads the Idea Brief Template from GitHub (one call)
5. Extracts problem, users, value proposition, jurisdiction and metrics,
   each tagged with the exact idea-note excerpt it's grounded in
   (`traced_to`, max 50 words); suggested metrics always score below 0.90
6. Surfaces anything unresolved as an open question rather than guessing
7. Self-checks grounding, classification, IDs, template keys and order,
   and the product name (internal only, not output)
8. Stores `idea-brief.json` with the attached blob storage writer at
   `<product-name>/wf-<run-id>/idea-brief.json`. The stored file contains
   exactly `content.items`, with no envelope or runtime metadata

The guardrails are attached in AAVA and run automatically on the final
answer; the agent does not invoke them. A storage write is never claimed
unless the writer's reply confirms it.

## Inputs

| Input | Required | Value | Used for |
|---|---|---|---|
| `product-name` | Yes | `HarvestLink` | `product_name` in the brief, and the first segment of the blob folder `<product-name>/wf-<run-id>` |
| `idea-note` | Yes, unless a file is uploaded | The idea as typed text | The idea note: the only evidence any brief item may rest on |
| Uploaded idea file | No | `harvestlink-idea.md` | Used as the idea note, or added to the typed text |

Not inputs:
- Template — fixed in the prompt: repo `aava-skills`,
  branch `main`, folder `agent/agent-skills/L0-idea-intake/templates`,
  file `idea-brief-template.json`
- Run id — the `/app/<run-id>/` path → `wf-<run-id>`
- Blob folder — `<product-name>/wf-<run-id>`

## Tools (names as attached in AAVA)

| Tool | Calls per run | What each call does |
|---|---|---|
| `tool-L1-github-reader-secrets-manager-using-app` | 1 (+1 retry) | `repo`, `branch`, `folder_location` as above; only `idea-brief-template.json` is used |
| Blob storage writer | 1 (+1 retry) | `folder_name` = `<product-name>/wf-<run-id>`, `file_name` = `idea-brief.json`, and the content parameter (`content` or `contents`, as the attached writer names it) = `content.items` as one JSON object. After the self-check |

Knowledge bases attached: none.

## Output

- **Type:** `idea_brief`
- **Items:** `product_name`, `problem_statement`, `target_users[]`,
  `value_proposition`, `jurisdiction`, `success_metrics[]`,
  `open_questions[]`, in the template's order. The narrative fields
  (`text`) carry the full statement directly
- **Metadata:** every narrative item carries `confidence` and `traced_to`.
  Open questions carry only `id` and `question`
- **Document reference:** on success, the confirmed blob storage location
  (`store`, `url`, `folder`, `file_name`, `key`, `workflow_id`) from the
  writer reply. `null` on any failure
- **Summary:** counts produced, the idea note source, the template read,
  the run id, the jurisdiction basis, and the blob write result
- **Failures:** `status: failed` with `INSUFFICIENT_CONTEXT`,
  `REFERENCE_UNAVAILABLE` (template not read) or `STORAGE_FAILED`

## Evaluation and template

`evaluation.md` and `idea-brief-template.json` here are the copies to put
in `aava-skills` (branch `main`) at
`agent/agent-skills/L0-idea-intake/evaluation/evaluation.md` and
`agent/agent-skills/L0-idea-intake/templates/idea-brief-template.json`.
The agents read the aava-skills copies, so edit those.

## Composition

```
agents/L0-idea-intake/
├── spec.yaml
├── evaluation.md
├── output_schema.json
├── README.md
├── examples/
│   ├── input-01-internal-tool.json
│   ├── output-01-internal-tool.json
│   ├── input-02-vague.json
│   └── output-02-vague.json
└── golden/v1.0.0/
    ├── input-golden-01-harvestlink.json
    ├── golden-01-harvestlink.json
    ├── input-golden-02-insufficient.json
    └── golden-02-insufficient.json

prompts/L0-idea-intake/
└── instructions.md
```

`examples/` and `golden/` are reference files for people only. No agent reads
them: they are not attached as a KB, not in any GitHub folder an agent reads,
and no prompt points to them.
