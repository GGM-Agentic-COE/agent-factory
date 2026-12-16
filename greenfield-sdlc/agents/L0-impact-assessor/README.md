# L0-impact-assessor

## Purpose
Combines Impact Assessment and Dependency Graph construction into one execution. Grounds every PRD functional requirement against the enterprise estate via freshly-fetched source data; its components and external dependencies become the node set of a dependency graph whose cycle check and critical path are proven by traversal. A wrong finding here becomes a wrong build sequence downstream.

## What does it do?
- **Accepts:** PRD and target architecture from Confluence (two separate `tool-L0-confluence-reader-using-page-title` calls by `{{confluence-space-key}}` and page title); document template from GitHub (`aava-skills@main`, `L0-impact-assessor/templates`).
- **Produces:**
  - `items.impact_assessment` — `ProductName`, impact level, ≤20-word summary, FR→component map, counts, flags
  - `items.dependency_graph` — nodes, edges, DFS `cycle_check`, longest-path `critical_path` (all ties)
  - `artifacts[0]` — `<ProductName>-impact-assessment.md` uploaded to S3 under `<workflow_execution_id>/` (storage metadata populated strictly from S3 writer return: `bucket`, `folder_name`, `file_name`, `key`, `location`)
  - `execution_summary` — plain-text bullets
- **Does not** write to Confluence — the paired evaluator owns that step.

## How does it work?
1. Generate a fresh `workflow_execution_id` (wf-\<uuid\>) — this is the run identifier for all downstream agents — and a fresh `execution_id` (exec-\<uuid\>).
2. Extract `<ProductName>` from `{{ProductName}}` at runtime.
3. Fetch PRD from Confluence (`space_key = {{confluence-space-key}}`, `title = '<ProductName>-prd'`).
4. Fetch target architecture from Confluence (`space_key = {{confluence-space-key}}`, `title = '<ProductName>-target-architecture'`).
5. Fetch document template from GitHub (`folder_location = 'L0-impact-assessor/templates'`, `repo_name = 'aava-skills'`, `branch_name = 'main'`).
6. Validate usable PRD (returning `status: "failed"` with `INSUFFICIENT_CONTEXT` and skipping S3 upload if unusable), select one application baseline (confirmed greenfield, assumed greenfield, change to existing application, or current state unknown), and check estate evidence freshness/scope.
7. Capability check (every service) + technical impact check (every CI); flag CMDB/KB mismatches.
8. Map every FR to a component with blast radius; list external dependencies; write Executive Summary last, from findings only.
9. Build nodes (`component` / `external-dependency` / `existing-ci`) and directed edges.
10. Run DFS cycle check → PASS/FAIL; on PASS run longest-path over `blocks`/`depends-on` and report all ties.
11. Self-check coverage; render mermaid 1:1 from computed graph.
12. Populate the fetched template, append mermaid under `## Dependency Graph`, and upload verbatim to S3 under `folder_name = <workflow_execution_id>` (retrying once on write failure).

## Input
- **Source:** Confluence (PRD + target architecture via `tool-L0-confluence-reader-using-page-title`), GitHub (document template from `aava-skills@main`, `L0-impact-assessor/templates`)
- **Runtime variables:**
  - `{{ProductName}}` — Product name used in Confluence titles (`<ProductName>-prd`, `<ProductName>-target-architecture`) and artifact filename
  - `{{confluence-space-key}}` — Confluence space key containing the PRD and target architecture pages

## Output
- **Type:** `impact_assesment` (wire spelling retained)
- **Items:** `impact_assessment` + `dependency_graph`
- **Artifact:** `<ProductName>-impact-assessment.md` in S3 at `<workflow_execution_id>/<ProductName>-impact-assessment.md` (with `bucket`, `folder_name`, `file_name`, `key`, `location` from S3 writer return)
- **IDs:** fresh `workflow_execution_id` (wf-\<uuid\>); fresh `execution_id` (exec-\<uuid\>)

## Workflow position
```
Confluence (PRD, target arch) ──┐
GitHub (template)               ├──▶  L0-impact-assessor  ──▶  S3  ──▶  L0-impact-assessor-evaluator
```

## Composition
```
agents/L0-impact-assessor/
├── spec.yaml
├── README.md
├── evaluation/
│   └── evaluation.md
├── prompt/
│   └── instructions.md
└── templates/
    └── impact-assessment-template.md
```
