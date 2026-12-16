# L0-impact-assessor-evaluator

## Purpose
Sole quality gate between `L0-impact-assessor` and `L0-backlog-prioritizer`. Independently re-derives every impact finding and every graph result (DFS cycle check, longest-path critical path, mermaid 1:1) from freshly-fetched source data, fixes what the data mechanically supports, escalates what it doesn't, and publishes the final evaluated document to Confluence.

## What does it do?
- **Accepts:** `generator_output` (inline JSON from `L0-impact-assessor`, including `workflow_execution_id` and `ProductName`); `<ProductName>-impact-assessment.md` from S3.
- **Fetches independently:** PRD and target architecture from Confluence via `tool-L0-confluence-reader-using-page-title` (`space_key = {{confluence-space-key}}`); evaluation rubric (`evaluation.md`) from GitHub (`aava-skills@main`, `L0-impact-assessor/evaluation`).
- **Produces:**
  - `items.scores`, `overall_score`, `pass`
  - `items.findings[]` — one per gate, each citing an id and showing re-derived results
  - `items.fixes_applied[]` — before/after with reasoning
  - `items.final_decision` — `approved | fixed_and_approved | escalate_to_hitl`
  - `artifacts[0]` — evaluated `<ProductName>-impact-assessment.md` with `storage.confluence_page_id` (omitted if Confluence write fails) and `blob_storage_location`
  - `execution_summary` — plain-text bullets incl. the Confluence page id (or failure reason)

## How does it work?
1. Inherit `workflow_execution_id` and `<ProductName>` from `generator_output` (never create or modify them).
2. Generate a fresh `execution_id` (exec-\<uuid\>) for this agent run.
3. Fetch PRD from Confluence (`space_key = {{confluence-space-key}}`, `title = '<ProductName>-prd'`).
4. Fetch target architecture from Confluence (`space_key = {{confluence-space-key}}`, `title = '<ProductName>-target-architecture'`).
5. Read `<ProductName>-impact-assessment.md` from S3 using inherited `<workflow_execution_id>`.
6. Fetch evaluation rubric from GitHub (`folder_location = 'L0-impact-assessor/evaluation'`, `repo_name = 'aava-skills'`, `branch_name = 'main'`).
7. Re-run capability check and technical impact check; flag freshness/contamination.
8. Verify FR coverage, grounding, node-id uniqueness.
9. Re-run DFS cycle check; on PASS, longest-path with all ties; check edge directions.
10. Verify mermaid (counts, directions, shapes, styles, annotations) and distillation limits.
11. Fix mechanically-recoverable gaps; escalate ambiguity.
12. Persist every available evaluated document to Confluence via `tool-L0-confluence-writer-by-folder-name` (`title = <ProductName>-impact-assessment`, `space_key = {{confluence-impact-assessment-space-key}}`, `folder_name = <ProductName>`), even when escalated; record the literal returned `confluence_page_id` (or fail and omit `confluence_page_id` if write fails).

## Input
- **Source:** Inline `generator_output` from `L0-impact-assessor` + S3 (`<ProductName>-impact-assessment.md`) + Confluence (PRD, target arch) + GitHub (rubric in `aava-skills@main`)
- **Runtime variables:**
  - `{{confluence-space-key}}` — Confluence space key containing `<ProductName>-prd` and `<ProductName>-target-architecture`
  - `{{confluence-impact-assessment-space-key}}` — Confluence space for the writer (with `folder_name = <ProductName>`)

## Output
- **Type:** `evaluation_result`
- **Items:** `scores`, `overall_score`, `pass`, `findings`, `fixes_applied`, `final_decision`
- **Artifact:** `<ProductName>-impact-assessment.md` with `blob_storage_location` (S3) and `confluence_page_id` (literal from Confluence writer return; omitted on write failure)
- **IDs:** inherited `workflow_execution_id` and `<ProductName>`; fresh `execution_id` (exec-\<uuid\>)

## Workflow position
```
S3 (<workflow_execution_id>/) ──┐
Confluence (PRD, target arch)   ├──▶  L0-impact-assessor-evaluator  ──▶  Confluence (evaluated doc)
GitHub (evaluation rubric)     ──┘
```

## Composition
```
agents/L0-impact-assessor-evaluator/
├── spec.yaml
├── README.md
├── evaluation/
│   └── evaluation.md
└── prompt/
    └── instructions.md
```
