# L0-requirements-elicitor-evaluator

## Purpose

The elicitor's own self-check only confirms each requirement is Singular and
Unambiguous. This agent is the independent check (S6) for the rest: are the
requirements Complete against the vision, Verifiable by a tester, and
Consistent with each other? Its corrected file, not the raw elicitor file,
is what `L0-nfr-classifier` and `L0-prd-composer` build on.

## What does it do?

Reads the elicitor's requirements file from S3, checks it against the vision
and the rubric, and overwrites the same file
(`<workflow_execution_id>/{product_name}-requirements.json`) with the
corrected version, in exactly the elicitor's structure. No new
"-evaluated" file is created. The JSON output carries:
- **Meta points** of the corrected set — `product_name`, `counts`, FR ids
  and titles, a short summary
- An **evaluation block**:
  - `scores` — faithfulness, hallucination, consistency, relevance,
    reasoning quality, citation completeness
  - `overall_score` (0-10) and `pass`
  - `findings[]` — pass/fail per gate, each citing an ISO/IEC/IEEE 29148
    characteristic
  - `fixes_applied[]` — each patch with the FR key, `before`/`after`
    excerpts (<=150 chars each) and the reasoning
  - `final_decision` — approved, fixed_and_approved, or escalate_to_hitl
- The **S3 location** of the corrected file

## How does it work?

Tool calls happen in a fixed order, stated at the top of the prompt's
INSTRUCTIONS:
1. Takes `workflow_execution_id`, `status` and `items.product_name` from the
   elicitor's JSON output — no tool call. A legitimate INSUFFICIENT_CONTEXT
   (status: failed) is approved as-is; no tool is called and nothing written
2. Reads `{product_name}-requirements.json` with `tool-L0-s3-files-reader`
   (never lists the folder)
3. Reads the vision document with `tool-L0-confluence-reader`
4. Reads the elicitor's evaluation file with the GitHub reader
5. Reads `kb-L0-requirements-quality-standard` with the GitHub reader
6. Generates a fresh `execution_id`; copies `workflow_execution_id`
7. **Complete:** builds the set of vision sections/clauses and the set
   covered by FR citations; any uncovered section is a gap
8. **Verifiable:** checks a tester could write one pass/fail test from each
   statement alone
9. **Consistent:** compares FRs touching the same entity/state for
   contradictions or terminology mismatches
10. **Singular/Unambiguous:** spot-checks the elicitor's mechanical
    self-check rather than re-running it
11. Fixes grounded gaps in the in-memory file (e.g. adds an FR from a vision
    clause the elicitor missed); escalates anything needing new scope
    judgment
12. Overwrites the requirements file once with `tool-L0-s3-writer`

## Input

- **Source:** agent_output from `L0-requirements-elicitor`; requirements file
  from S3; vision document from Confluence
- **Required:** `generator_output` — the elicitor's JSON output
  (supplies `workflow_execution_id`, `status`, `product_name`)
- **Required:** `confluence_vision_page_id` — Confluence page_id of the
  vision document
- **Required:** `github-requirements-evaluator-folder-location`,
  `github-requirements-evaluator-repo-name`,
  `github-requirements-evaluator-branch` — where the elicitor's evaluation
  file lives
- **Required:** `github-requirements-elicitor-kb-folder-location`,
  `github-requirements-elicitor-kb-repo-name`,
  `github-requirements-elicitor-kb-branch` — where
  `kb-L0-requirements-quality-standard` lives

## Output

- **Type:** `requirements` (same meta structure as the elicitor) plus
  `evaluation`
- **Items:** `product_name`, `counts`, `functional_requirements[]`
  (`id`, `title`), `summary`
- **Evaluation:** `scores`, `overall_score`, `pass`, `findings[]`,
  `fixes_applied[]`, `final_decision`
- **Artifacts:** `{product_name}-requirements.json`, `storage.provider: s3`,
  folder `<workflow_execution_id>`, location `<bucket>/<key>` or null
- **Summary:** overall score and decision, coverage-check result,
  verifiable/consistent findings, what was patched and why, the S3
  location, KBs consulted, guardrails, gaps flagged

## Composition

```
prompts/L0-requirements-elicitor-evaluator/instructions.md
agents/L0-requirements-elicitor-evaluator/
├── evaluation.md
├── spec.yaml
└── README.md
```

Upstream: `L0-requirements-elicitor`.
Downstream: `L0-nfr-classifier`, `L0-prd-composer` (read the corrected
requirements file from S3).
