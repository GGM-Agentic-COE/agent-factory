# L0-test-strategy-generator

## Purpose
Establish the Programme Increment (PI) architecture-level testing strategy (`test-strategy.md`) from the Target Architecture and Solution Architecture documents (and optional PRD), defining testing rules, tiers, gates, environments, data policy, and regression pack governance without inventing thresholds or using a roadmap.

## What does it do?
- **Accepts:** Target Architecture (`<ProductName>-target-architecture`), Solution Architecture (`<ProductName>-solution-architecture`), and PRD (`<ProductName>-prd`) from Confluence via `tool-L0-confluence-reader-using-page-title` (`space_key = {{confluence-space-key}}`), and the Test Strategy document template from GitHub (`aava-skills@main`, `L0-test-strategy-generator/templates`).
- **Produces:** `AgentOutput` (`content.type = test_strategy`, `schema_version = 1.0`) referencing `test-strategy.md` stored in blob storage under `<workflow_execution_id>`.
- **Preserves traceability:** Links every derived policy (`traced_to`), open pending decision (`PEND-*`), and numeric budget/boolean control back to authoritative declaration IDs, marking absent/unbudgeted items explicitly as `[TO BE CONFIRMED]` / `Blocked`.
- **Performs validation & self-check:** Checks mandatory sections (`APP-2`, `DAT-1`, `DAT-3`), Target approval, and Solution `satisfies_from` version parity before generating the 12-section strategy + Appendix A.

## How does it work?
1. Extracts `<ProductName>` from `{{ProductName}}` (or upstream agent output) and retrieves Target Architecture, Solution Architecture, and PRD from Confluence (`space_key = {{confluence-space-key}}`), plus the Test Strategy document template from GitHub (`L0-test-strategy-generator/templates` on `aava-skills@main`).
2. Validates document inventories, blocking status, mandatory sections (`APP-2`, `DAT-1`, `DAT-3`), Target `approved` status, and `satisfies_from` version match.
3. Generates a fresh `workflow_execution_id` (`wf-<uuid>`) as phase 1 (or copies it from upstream JSON output if chained) and a fresh `execution_id` (`exec-<uuid>`).
4. Maps declaration IDs (`INT-D*`, `QA-*`, `FLOW-*`), derives the 4 testing tiers (`feature`, `contract`, `integration`, `regression+NFR`) with gate-model cadences (`G1`–`G4`), derives environment topology (`§6`) and fixture/data policy (`§7`), applies fixed QE pack governance values (`§8`, `§10`), and classifies budgeted vs. unbudgeted NFRs (`§5`, `§9`).
5. Populates the GitHub-retrieved template (`§1`–`§12` + `Appendix A`), writes `test-strategy.md` to blob storage (`folder_name = <workflow_execution_id>`), and returns metadata and storage artifact details in `AgentOutput`.

## Input
- **Source:** Confluence (Target Architecture, Solution Architecture, and PRD via `tool-L0-confluence-reader-using-page-title`) and GitHub (Test Strategy document template from `aava-skills@main`, `L0-test-strategy-generator/templates`).
- **Required runtime parameters:**
  - `{{ProductName}}` — Product name supplied at runtime (or copied from upstream output), used in Confluence page titles and `input_summary.ProductName`
  - `{{confluence-space-key}}` — Confluence space key containing `<ProductName>-target-architecture`, `<ProductName>-solution-architecture`, and `<ProductName>-prd`
- **Optional runtime parameters:** None (template repo/branch/folder are fixed in instructions; PRD absence is tracked via `prd_provided`).

## Output
- **Type:** `test_strategy`
- **Artifact:** `test-strategy.md` written to blob storage (`folder_name = <workflow_execution_id>`), returned in `content.artifact` (never inline in JSON).
- **Metadata:** `input_summary` (`source`, `ProductName`, `prd_provided`, `target_architecture`, `solution_architecture`), `pending_decisions_open` (`PEND-nn`), and `workflow_execution_id` / `execution_id`.
- **Summary:** Concise `execution_summary` (max 30 words) covering tiers defined, obligations count, open `PEND-*` count, `gate_ready`, tool outcomes, and critical gaps.

## Composition
```text
agents/L0-test-strategy-generator/
├── spec.yaml
├── README.md
├── prompt/
│   └── instructions.md
└── templates/
    └── L0-test-strategy-generator-template.md
```
