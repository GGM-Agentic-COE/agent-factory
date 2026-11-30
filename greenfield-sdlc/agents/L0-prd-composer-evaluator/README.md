# L0-prd-composer-evaluator

## Purpose

The PRD is the single source of truth that `L0-impact-assessor` and
`L0-dependency-mapper` read from Confluence, so a requirement dropped or
attached to the wrong FR during composition propagates into every plan
built on it. This agent is the independent check (S6) on the composition,
and the only agent permitted to publish the PRD. Nothing is published until
it approves.

## What does it do?

Reads the draft PRD and both evaluated files from S3, checks the PRD against
them, the vision, the rubric and the template, fixes grounded gaps in the
in-memory PRD and in `items`, and publishes the corrected PRD to Confluence.
It never writes to S3. The JSON output carries:
- The **corrected PRD meta points** in exactly the composer's `items`
  structure
- An **evaluation block**:
  - `scores` — faithfulness, hallucination, consistency, relevance,
    reasoning quality, citation completeness
  - `overall_score` (0-10) and `pass`
  - `findings[]` — pass/fail per gate, each naming the FR-id, key or
    section involved
  - `fixes_applied[]` — each patch with the key or section touched,
    `before`/`after` excerpts (<=150 chars each) and the reasoning
  - `final_decision` — approved, fixed_and_approved, or escalate_to_hitl
- The **publication record** — the Confluence page location (null when not
  published) and the S3 source path of the draft

## How does it work?

Tool calls happen in a fixed order, stated at the top of the prompt's
INSTRUCTIONS:
1. Takes `workflow_execution_id`, `status`, `items` and `items.product_name`
   from the composer's JSON output — no tool call. A legitimate
   INSUFFICIENT_CONTEXT is approved as-is; no tool is called and nothing
   published
2. Reads `{product_name}-prd.md`, `{product_name}-requirements.json` and
   `{product_name}-nfr-classification.json` with `tool-L0-s3-files-reader`
   in one call (never lists the folder). If the PRD is empty or not the
   template filled, records a fail and escalates rather than rebuilding it
3. Reads the vision document with `tool-L0-confluence-reader`
4. Reads the composer's evaluation file with the GitHub reader
5. Reads `kb-L0-prd-template` with the GitHub reader
6. Generates a fresh `execution_id`; copies `workflow_execution_id`
7. **Zero-drop FRs:** every evaluated FR-id is present in Section 6 and in
   `items.requirements` with its statement and citation unchanged
8. **Zero-drop NFRs:** every boundary condition appears once under the same
   FR it belongs to — as an NFR-NN row, or an NQ-NN row if TBD — dropped,
   misattached or misfiled all fail
9. **Release tags:** every FR and NFR/NQ row has a release with a stated
   basis; Section 4 and Appendix A agree with Section 6
10. **Citation:** every AS/CON/DP/OR row names real FR-ids or
    "program-level" and maps to an obligation, risk or roadmap entry the
    vision states, or a specific FR; every vision risk is present verbatim;
    every NSM/LI metric is a success metric the vision states
11. **Template structure:** every section, callout and column of
    `kb-L0-prd-template` present, callouts in the fixed shape, keys
    two-digit and sequential, `short_title` prefixes (AS-, CON-, OR-)
    matching; compound splits carried verbatim
12. Fixes grounded gaps in both the PRD markdown and `items` so they never
    diverge; escalates anything needing new scope judgment
13. On approved or fixed_and_approved, publishes the corrected PRD once with
    `tool-L0-confluence-writer` (title `{product_name}-prd.md`); never
    publishes on escalate_to_hitl

## Input

- **Source:** agent_output from `L0-prd-composer`; draft PRD and both
  evaluated files from S3; vision document from Confluence; evaluation file
  and template from GitHub
- **Required:** `generator_output` — the composer's JSON output (supplies
  `workflow_execution_id`, `status`, `product_name`, `items`)
- **Required:** `confluence_vision_page_id` — Confluence page_id of the
  vision document
- **Required:** `github-prd-evaluator-folder-location`,
  `github-prd-evaluator-repo-name`, `github-prd-evaluator-branch` — where the
  composer's evaluation file lives
- **Required:** `prd-template-github-folder-location`, `agent-github-repo-name`,
  `agent-github-repo-branch` — where `kb-L0-prd-template` lives
- **Required:** `prd-upload-confluence-location` — Confluence space_key to
  publish to

## Output

- **Type:** `prd` (same meta structure as the composer) plus `evaluation`
- **Items:** corrected `product_name`, `document_id`, `counts`,
  `executive_summary`, `requirements[]`, `assumptions[]`, `constraints[]`,
  `risks[]`, `open_questions[]`
- **Evaluation:** `scores`, `overall_score`, `pass`, `findings[]`,
  `fixes_applied[]`, `final_decision`
- **Artifacts:** `{product_name}-prd.md` with `storage.provider: confluence`,
  the page location (or null when not published) and `source_blob`
  `<workflow_execution_id>/{product_name}-prd.md`
- **Summary:** overall score and decision, zero-drop results, release-tag /
  citation / success-metrics / template-structure findings, what was
  patched, whether the PRD was published (and where, or why not), KBs,
  tools, guardrails, gaps flagged

## Composition

```
prompts/L0-prd-composer-evaluator/instructions.md
agents/L0-prd-composer-evaluator/
├── evaluation.md
├── spec.yaml
└── README.md
```

Upstream: `L0-prd-composer`.
Downstream: `L0-impact-assessor`, `L0-dependency-mapper` (read the published
PRD from Confluence).
