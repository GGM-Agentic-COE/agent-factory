# L0-nfr-classifier-evaluator

## Purpose

The classifier's self-check is mechanical; it can't judge whether a TBD was
actually resolvable or whether a cited source really supports its number.
This agent is the independent check (S6) that re-derives the classification
and catches both. Its corrected file, not the raw classifier file, is what
`L0-prd-composer` composes into the PRD.

## What does it do?

Reads the classifier's file from S3, checks it against the requirements,
the vision, the rubric and the taxonomy, and overwrites the same file
(`<workflow_execution_id>/{product_name}-nfr-classification.json`) with the
corrected version, in exactly the classifier's structure. No new
"-evaluated" file is created. The JSON output carries:
- **Meta points** of the corrected set — `product_name`, `counts`, per-FR
  category and TBD-category lists, a short summary
- An **evaluation block**:
  - `scores` — faithfulness, hallucination, consistency, relevance,
    reasoning quality, citation completeness
  - `overall_score` (0-10) and `pass`
  - `findings[]` — pass/fail per gate, each naming a taxonomy category or
    generator gate
  - `fixes_applied[]` — each patch with the FR id and category,
    `before`/`after` excerpts (<=150 chars each) and the reasoning
  - `final_decision` — approved, fixed_and_approved, or escalate_to_hitl
- The **S3 location** of the corrected file

## How does it work?

Tool calls happen in a fixed order, stated at the top of the prompt's
INSTRUCTIONS:
1. Takes `workflow_execution_id`, `status` and `items.product_name` from the
   classifier's JSON output — no tool call. A legitimate INSUFFICIENT_CONTEXT
   is approved as-is; no tool is called and nothing written
2. Reads `{product_name}-nfr-classification.json` and
   `{product_name}-requirements.json` with `tool-L0-s3-files-reader` in one
   call (never lists the folder)
3. Reads the vision document with `tool-L0-confluence-reader`
4. Reads the classifier's evaluation file with the GitHub reader
5. Reads `kb-L0-nfr-classification-taxonomy` with the GitHub reader
6. Generates a fresh `execution_id`; copies `workflow_execution_id`
7. **Category coverage:** re-asks all six taxonomy questions against each
   FR's statement; a missing applicable category is a fail finding
8. **Citation integrity:** confirms every non-TBD boundary condition's
   source actually states or directly implies the value
9. **TBD resolvability:** checks every TBD against the vision document — a
   TBD a real source already answers is the highest-value finding
10. Fixes grounded gaps in the in-memory file (a resolvable TBD, a mis-cited
    source); never invents a number — escalates gaps that need stakeholder
    input
11. Overwrites the classification file once with `tool-L0-s3-writer`

## Input

- **Source:** agent_output from `L0-nfr-classifier`; classification and
  requirements files from S3; vision document from Confluence
- **Required:** `generator_output` — the classifier's JSON output
  (supplies `workflow_execution_id`, `status`, `product_name`)
- **Required:** `confluence_vision_page_id` — Confluence page_id of the
  vision document
- **Required:** `github-nfr-evaluator-folder-location`,
  `github-nfr-evaluator-repo-name`, `github-nfr-evaluator-branch` — where
  the classifier's evaluation file lives
- **Required:** `github-nfr-classifier-kb-folder-location`,
  `github-nfr-classifier-kb-repo-name`, `github-nfr-classifier-kb-branch` —
  where `kb-L0-nfr-classification-taxonomy` lives

## Output

- **Type:** `nfr_classification` (same meta structure as the classifier)
  plus `evaluation`
- **Items:** `product_name`, `counts`, `nfr_classifications[]`
  (`id`, `categories`, `tbd_categories`), `summary`
- **Evaluation:** `scores`, `overall_score`, `pass`, `findings[]`,
  `fixes_applied[]`, `final_decision`
- **Artifacts:** `{product_name}-nfr-classification.json`,
  `storage.provider: s3`, folder `<workflow_execution_id>`, location
  `<bucket>/<key>` or null
- **Summary:** overall score and decision, category-coverage result,
  TBD-resolvability result, what was patched and why, the S3 location, KBs
  consulted, guardrails, gaps flagged

## Composition

```
agents/L0-nfr-classifier-evaluator/
├── README.md
├── spec.yaml
├── prompt/
│   └── instructions.md
└── evaluation/
    └── evaluation.md
```

Upstream: `L0-nfr-classifier`.
Downstream: `L0-prd-composer` (reads the corrected classification file
from S3).
