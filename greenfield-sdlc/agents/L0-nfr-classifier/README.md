# L0-nfr-classifier

## Purpose

A plausible-sounding NFR number with no source becomes a fake commitment
once it reaches the PRD. This agent classifies the non-functional boundary
conditions for every evaluated functional requirement so that each one is
either grounded in a real, citable source or honestly marked TBD. It also
closes TBDs that the vision document already answers, so open questions
aren't raised for things that are already decided.

## What does it do?

Reads the evaluated requirements file from S3 and the vision document from
Confluence, and writes the full classification to S3 as
`<workflow_execution_id>/{product_name}-nfr-classification.json`:
- **product_name**
- **nfr_classifications[]** — one entry per FR, same ids and order as the
  evaluated requirements:
  - `id`, `title`
  - `boundary_conditions[]` — only the genuinely applicable categories out of
    Performance, Security, Scalability, Availability, Compliance, Usability;
    each with a `boundary_condition` (an explicit number/rule, or the literal
    "TBD — needs stakeholder input"), a `rationale`, and a `source`
    (the FR's statement, the vision document, or "—" for TBD)
  - `confidence` and `reasoning` ("No NFR categories apply" when the list is
    empty — the FR's entry is never omitted)

The S3 file is the artifact of record. The JSON output carries meta points
only (counts, per-FR category and TBD-category lists) and the S3 location —
never boundary-condition text.

## How does it work?

Tool calls happen in a fixed order, stated at the top of the prompt's
INSTRUCTIONS:
1. Takes `workflow_execution_id`, `status` and `items.product_name` from
   `L0-requirements-elicitor-evaluator`'s JSON output — no tool call. If the
   status is not success, returns INSUFFICIENT_CONTEXT and writes nothing
2. Reads `{product_name}-requirements.json` with `tool-L0-s3-files-reader`
   (never lists the folder)
3. Reads the vision document with `tool-L0-confluence-reader`. If this read
   fails, the run continues and every Compliance condition is marked TBD
4. Reads `kb-L0-nfr-classification-taxonomy` with the GitHub reader
5. Generates a fresh `execution_id`; copies `workflow_execution_id`
6. For each FR, asks each of the six taxonomy questions against its
   statement and keeps only the categories that genuinely apply
7. For each applicable category, looks for a number/rule in this order: the
   FR's statement, then the vision document; writes it with its citation,
   or "TBD — needs stakeholder input" if no source answers it
8. Runs a mechanical self-check (one entry per FR, every non-TBD cited,
   every TBD checked against the vision first). Judging whether a TBD was
   actually resolvable is left to `L0-nfr-classifier-evaluator`
9. Writes the classification file once with `tool-L0-s3-writer`

## Input

- **Source:** agent_output from `L0-requirements-elicitor-evaluator`;
  requirements file from S3; vision document from Confluence
- **Required:** `requirements_output` — the elicitor evaluator's JSON output
  (supplies `workflow_execution_id`, `status`, `product_name`)
- **Required:** `confluence_vision_page_id` — Confluence page_id of the
  vision document
- **Required:** `github-nfr-classifier-kb-folder-location`,
  `github-nfr-classifier-kb-repo-name`, `github-nfr-classifier-kb-branch` —
  where `kb-L0-nfr-classification-taxonomy` lives

## Output

- **Type:** `nfr_classification`
- **Items:** `product_name`, `counts` (requirements covered, boundary
  conditions defined, boundary conditions TBD), `nfr_classifications[]`
  (`id`, `categories`, `tbd_categories`), `summary`
- **Artifacts:** `{product_name}-nfr-classification.json`,
  `storage.provider: s3`, folder `<workflow_execution_id>`, location
  `<bucket>/<key>` or null
- **Summary:** FRs classified, category and TBD counts, which TBDs were
  resolved via the vision, self-check changes, the S3 location, KBs
  consulted, guardrails, gaps flagged

## Composition

```
agents/L0-nfr-classifier/
├── README.md
├── spec.yaml
├── prompt/
│   └── instructions.md
└── standards/
    └── nfr-classification-taxonomy.md
```

Upstream: `L0-requirements-elicitor-evaluator`.
Downstream: `L0-nfr-classifier-evaluator` (reads the classification file
from S3).
