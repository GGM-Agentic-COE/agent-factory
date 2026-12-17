# L0-test-strategy-generator

## Purpose
Establish the Programme Increment (PI) architecture-level testing strategy (`<product-name>-test-strategy.md`) from the Target Architecture and Solution Architecture documents (and optional PRD), defining testing rules, tiers, gates, environments, data policy, and regression pack governance without inventing thresholds or using a roadmap.

## What does it do?
- **Accepts:** Target Architecture (`<product-name>-target-architecture`), Solution Architecture (`<product-name>-solution-architecture`), and optional PRD (`<product-name>-prd`) from Confluence via `tool-L0-confluence-reader-using-page-title` (`space_key = {{confluence-space-key}}`), Test Strategy document template (`agent-skills/L0-test-strategy-generator/templates`) and best practices knowledge base (`kb-L0-test-strategy-best-practices.md`, `TSA-BP-001`, at `agent-skills/L0-test-strategy-generator/standards`) from GitHub via `tool-L0-github-reader-using-PAT` (`aava-skills@main`), and optional runtime interface locations (`{{wireframe-location}}`, `{{api-spec-location}}`; recorded only, never read).
- **Produces:** `AgentOutput` (`content.type = test_strategy`, `schema_version = 1.0`) referencing `<product-name>-test-strategy.md` written to S3 via `tool-L0-s3-writer` at `<product-name>/<workflow_execution_id>/<product-name>-test-strategy.md`.
- **Preserves traceability:** Links every derived policy (`traced_to`), `PROPOSED` testing-practice recommendation (`TSA-BP-001` `BP-TOOL-*` / `BP-QE-*`), open pending decision (`PEND-*`), and numeric budget/boolean control back to authoritative declaration or KB IDs, marking absent/client-owned unresolved items explicitly as `[TO BE CONFIRMED]` / `Blocked` (and escalating source conflicts as `CONFLICT`).
- **Performs validation & self-check:** Checks mandatory sections (`APP-2`, `DAT-1`, `DAT-3`), Target approval, and Solution `satisfies_from` version parity before generating the 12-section strategy + Appendix A (preserving fixed `§4` interface input/label policies, `§8` `@interface:` tag, and `TSD-08`/`TSD-09`).

## How does it work?
1. Extracts `<product-name>` from `{{product-name}}` (or upstream agent output) and optional `<WireframeLocation>` / `<ApiSpecLocation>` from `{{wireframe-location}}` / `{{api-spec-location}}` (recording locations only, or `[TO BE CONFIRMED]` with a `§12` open item if omitted). Retrieves Target Architecture, Solution Architecture, and PRD from Confluence via `tool-L0-confluence-reader-using-page-title` (`space_key = {{confluence-space-key}}`), plus the Test Strategy document template (`agent-skills/L0-test-strategy-generator/templates`) and best practices KB (`agent-skills/L0-test-strategy-generator/standards`) from GitHub via `tool-L0-github-reader-using-PAT` (`aava-skills@main`).
2. Validates document inventories, blocking status, mandatory sections (`APP-2`, `DAT-1`, `DAT-3`), Target `approved` status, and `satisfies_from` version match (returning `INSUFFICIENT_CONTEXT` if prerequisites fail or if the GitHub template or best practices KB cannot be read).
3. Generates a fresh `workflow_execution_id` (`wf-<uuid>`) as phase 1 (or copies it from upstream JSON output if chained) and a fresh `execution_id` (`exec-<uuid>`).
4. Applies `TSA-BP-001` precedence (`APPROVED / DERIVED > PROPOSED > TO_BE_CONFIRMED / BLOCKED / NOT_APPLICABLE`, escalating conflicts as `CONFLICT`), maps declaration IDs (`INT-D*`, `QA-*`, `FLOW-*`), derives the 4 testing tiers (`feature`, `contract`, `integration`, `regression+NFR`) with gate-model cadences (`G1`–`G4`), derives environment topology (`§6`) and fixture/data policy (`§7`), applies fixed QE pack governance values (`§8`, `§10`, including the mandatory `@interface:` tag), keeps `§4` interface input and label-pairing rules verbatim, classifies budgeted vs. unbudgeted NFRs (`§5`, `§9`), and compiles a deduplicated `§12` Open Decisions Register.
5. Populates the GitHub-retrieved template (`§1`–`§12` + `Appendix A`), writes `<product-name>-test-strategy.md` to S3 via `tool-L0-s3-writer` (`folder_name = <product-name>/<workflow_execution_id>`, `file_name = <product-name>-test-strategy.md`), and returns metadata and storage artifact details in `AgentOutput`.

## Input
- **Source:** Confluence (Target Architecture, Solution Architecture, and PRD via `tool-L0-confluence-reader-using-page-title`) and GitHub (Test Strategy document template at `agent-skills/L0-test-strategy-generator/templates` and best practices KB `kb-L0-test-strategy-best-practices.md` at `agent-skills/L0-test-strategy-generator/standards` via `tool-L0-github-reader-using-PAT` from `aava-skills@main`).
- **Required runtime parameters:**
  - `{{product-name}}` — Product name supplied at runtime (or copied from upstream output), used in Confluence page titles, S3 path/file name, and `input_summary.product-name`
  - `{{confluence-space-key}}` — Confluence space key containing `<product-name>-target-architecture`, `<product-name>-solution-architecture`, and `<product-name>-prd`
- **Optional runtime inputs (handled in prompt instructions; `spec.yaml` leaves `optional_parameters: {}`):**
  - `{{wireframe-location}}` — Wireframe location recorded verbatim in `input_summary.wireframe_location` and `§4` (or `null` / `[TO BE CONFIRMED]` with a `§12` open item when not supplied; never read)
  - `{{api-spec-location}}` — API specification location recorded verbatim in `input_summary.api_spec_location` and `§4` (or `null` / `[TO BE CONFIRMED]` with a `§12` open item when not supplied; never read)

## Output
- **Type:** `test_strategy`
- **Artifact:** `<product-name>-test-strategy.md` written to S3 via `tool-L0-s3-writer` (`folder_name = <product-name>/<workflow_execution_id>`, `file_name = <product-name>-test-strategy.md`), returned in `content.artifact` (never inline in JSON).
- **Metadata:** `input_summary` (`source`, `product-name`, `prd_provided`, `wireframe_location`, `api_spec_location`, `target_architecture`, `solution_architecture`), `pending_decisions_open` (`PEND-nn`), and `workflow_execution_id` / `execution_id`.
- **Summary:** Concise `execution_summary` (max 30 words) covering tiers defined, obligations count, open `PEND-*` count, `gate_ready`, tool outcomes, and critical gaps.

## Composition
```text
agents/L0-test-strategy-generator/
├── spec.yaml
└── README.md
prompts/L0-test-strategy-generator/
└── instructions.md
```
