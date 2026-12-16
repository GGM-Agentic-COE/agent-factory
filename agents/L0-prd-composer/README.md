# L0-prd-composer

## Purpose

Evaluated requirements and an evaluated NFR set sitting in two separate
files aren't something a team can review, approve, or plan from. This agent
composes them into one Product Requirements Document, the Phase 1 artifact
that the planning agents read as their single source of truth. Its job is
to compose, not analyse: no requirement or boundary condition may be
dropped, re-classified, or re-derived along the way.

## What does it do?

Reads both evaluated files from S3 and the vision document from Confluence,
fills the fixed template `kb-L0-prd-template` (read from GitHub), and writes
the draft to S3 as `<workflow_execution_id>/{product_name}-prd.md`, with:
- **Purpose and Scope**, and **Document Control** (document ID
  `{document_code}-PRD-001`, where `document_code` is the upper-case
  initials of `product_name`) naming the three sources (requirements, NFRs,
  `{product_name}-vision.md`) and the approval fields left for a human
- **Product Overview** (goals G-NN, capabilities CAP-NN), **Users and Roles**
  with a permissions matrix, and **Key User Journeys**
- **Release Plan and Scope**: each FR tagged to a release from the phases or
  releases the vision defines, plus Out of Scope
- **Functional Requirements**: every FR's statement, citation and acceptance
  criteria verbatim, and the compound-requirements split
- **Non-Functional Requirements**: every agreed boundary condition verbatim
  as an NFR-NN row, and every TBD as an NQ-NN target to be set
- **Data and Integration**: business entities and personal-data inventory
- **Regulatory and Compliance Mapping** (CON-NN) and **Success Metrics**
  (NSM-NN, LI-NN), carried from the vision only
- **Assumptions** (AS-NN), **Dependencies** (DP-NN) and **Risks** (OR-NN),
  each traced to FR(s) or "program-level"
- **Open Questions** (OQ-NN), including coverage gaps found reading FRs and
  NFRs side by side
- **Traceability Matrix** and **Glossary**

FR keys are carried from upstream; every key the PRD creates is two digits
and sequential per type. The S3 file is the draft of record. The JSON
output carries meta points only (keys, counts, per-FR release and NFR/NQ
ids, <=150 char summaries) and the S3 location — never document text. It
does not publish to Confluence.

## How does it work?

Tool calls happen in a fixed order, stated at the top of the prompt's
INSTRUCTIONS:
1. Takes `workflow_execution_id`, `status` and `items.product_name` from
   `L0-nfr-classifier-evaluator`'s JSON output — no tool call. If the status
   is not success, returns INSUFFICIENT_CONTEXT and writes nothing
2. Takes the optional vision Confluence link ("link NA" if empty) — no tool
   call
3. Reads `{product_name}-requirements.json` and
   `{product_name}-nfr-classification.json` with `tool-L0-s3-files-reader`
   in one call (never lists the folder)
4. Reads the vision document with `tool-L0-confluence-reader`
5. Reads `kb-L0-prd-template` with the GitHub reader
6. Generates a fresh `execution_id`; copies `workflow_execution_id`
7. Carries every FR and NFR boundary condition forward verbatim, in the same
   order; TBD conditions become NQ rows
8. Tags each FR's release from the vision's phases or releases (Priority as
   a secondary signal); NFR rows inherit their FR's release unless a source
   frames them as later-phase
9. Builds the context, compliance, metrics, assumption, dependency and risk
   sections from the vision, adding a row only when a specific FR reveals
   one; then Open Questions, the Traceability Matrix and Glossary, and the
   product summary last
10. Runs a mechanical self-check (FR count matches, no NFR row dropped,
    every tag and key present, nothing truncated)
11. Writes the PRD once with `tool-L0-s3-writer`

## Input

- **Source:** agent_output from `L0-nfr-classifier-evaluator`; both evaluated
  files from S3; vision document from Confluence; template from GitHub
- **Required:** `nfr_spec_output` — the NFR evaluator's JSON output
  (supplies `workflow_execution_id`, `status`, `product_name`)
- **Required:** `confluence_vision_page_id` — Confluence page_id of the
  vision document
- **Required:** `prd-template-github-folder-location`, `agent-github-repo-name`,
  `agent-github-repo-branch` — where the GitHub reader finds
  `kb-L0-prd-template`
- **Optional:** `OPTIONAL_vision_doc_confluence_link` — Confluence link to the
  vision document, shown in Document Control; "link NA" if empty

## Output

- **Type:** `prd`
- **Items:** `product_name`, `document_id`, `document_version`,
  `document_status`, `counts`, `executive_summary`, `requirements[]`
  (`id`, `release`, `release_basis`, `nfr_ids`), `assumptions[]`,
  `constraints[]`, `risks[]` (short_titles prefixed AS-, CON-, OR-),
  `open_questions[]`
- **Artifacts:** `{product_name}-prd.md`, `storage.provider: s3`, folder
  `<workflow_execution_id>`, location `<bucket>/<key>` or null
- **Summary:** plain-text execution summary of what was composed and the S3
  location

## Composition

```
agents/L0-prd-composer/
├── README.md
├── spec.yaml
├── prompt/
│   └── instructions.md
└── templates/
    └── prd-template.md
greenfield-sdlc-kbs/kb-L0-prd-template/content/prd-template.md
```

Upstream: `L0-nfr-classifier-evaluator` (and, through S3, the corrected
files of both Phase 1 evaluators).
Downstream: `L0-prd-composer-evaluator` (reads the draft PRD from S3 and is
the only agent that publishes it).
