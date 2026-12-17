# L0-test-strategy-generator-evaluator

## Purpose
Independently evaluate and safely correct the Programme Increment Test Strategy (`<product-name>-test-strategy.md`) produced by `L0-test-strategy-generator` against freshly fetched architecture documents, optional PRD, the GitHub evaluation rubric (`evaluation.md`), the GitHub document template, and the GitHub best practices knowledge base (`kb-L0-test-strategy-best-practices.md`, `TSA-BP-001`) before publishing the final evaluated document to Confluence.

## What does it do?
- **Accepts:** `generator_output` from `L0-test-strategy-generator` (providing `workflow_execution_id` and `product-name`) plus `<product-name>-test-strategy.md` read from S3 via `tool-L0-s3-files-reader` under `<product-name>/<workflow_execution_id>`.
- **Fetches independently:** Target Architecture (`<product-name>-target-architecture`), Solution Architecture (`<product-name>-solution-architecture`), and optional PRD (`<product-name>-prd`) from Confluence via `tool-L0-confluence-reader-using-page-title` (`space_key = {{confluence-space-key}}`); `evaluation.md` rubric (`agent-skills/L0-test-strategy-generator/evaluation`), Test Strategy document template (`agent-skills/L0-test-strategy-generator/templates`), and best practices KB (`agent-skills/L0-test-strategy-generator/standards`) from GitHub via `tool-L0-github-reader-using-PAT` (`aava-skills@main`).
- **Evaluates & corrects:** Runs gates `G1`–`G10` in order per `evaluation.md` (`kb-L0-testing-strategy-eval`) and `TSA-BP-001` (`§2`, `§5`, `§8`), re-derives version parity, ID traceability, obligations, thresholds, pack governance, `§4` interface policy / `@interface:` tag / `TSD-08`–`TSD-09`, `PROPOSED` KB citations (`BP-TOOL-*`/`BP-QE-*`), `CONFLICT` escalation, and `PEND-*` coverage, fixes mechanically-recoverable gaps, and escalates ambiguous findings.
- **Publishes:** Unconditionally writes the evaluated `<product-name>-test-strategy.md` verbatim (with applied fixes) to Confluence via `tool-L0-confluence-writer-by-folder-name` (`title = '<product-name>-test-strategy'`, `space_key = {{confluence-test-strategy-space-key}}`, `folder_name = <product-name>`), and triggers guardrail `gr-L1-testing-strategy-quality-gate` once on final successful iteration.

## How does it work?
1. Validates `generator_output` and inherits `workflow_execution_id` (`wf-<uuid>`) and `<product-name>` (`generator_output.input_summary.product-name`), generating a fresh `execution_id` (`exec-<uuid>`).
2. Fetches Target Architecture, Solution Architecture, and optional PRD from Confluence via `tool-L0-confluence-reader-using-page-title` (`space_key = {{confluence-space-key}}`), `evaluation.md` rubric (`agent-skills/L0-test-strategy-generator/evaluation`), document template (`agent-skills/L0-test-strategy-generator/templates`), and best practices KB (`agent-skills/L0-test-strategy-generator/standards`) from GitHub via `tool-L0-github-reader-using-PAT` (`aava-skills@main`), and `<product-name>-test-strategy.md` from S3 via `tool-L0-s3-files-reader` (`folder_name = <product-name>/<workflow_execution_id>`, `file_name = <product-name>-test-strategy.md`).
3. Verifies mandatory declaration sections (`APP-2`, `DAT-1`, `DAT-3`), Target approval, `satisfies_from` version parity, and `input_summary` consistency (including `wireframe_location` and `api_spec_location`, without reading either artifact).
4. Evaluates gates `G1`–`G10` across all 12 sections + `Appendix A` against `evaluation.md` and `TSA-BP-001` (`PROPOSED` KB entries must cite `BP-TOOL-*`/`BP-QE-*` with owner and validation plan without acting as approved release gates; avoidable testing-owned `[TO BE CONFIRMED]` markers are flagged; client-owned gaps are preserved without penalty), scoring 9 dimensions (`0.0–1.0`) and `overall_score` (`0.0–10.0`).
5. Applies permitted mechanical fixes per `evaluation.md`, writes the final `<product-name>-test-strategy.md` to Confluence via `tool-L0-confluence-writer-by-folder-name` (`title = '<product-name>-test-strategy'`, `space_key = {{confluence-test-strategy-space-key}}`, `folder_name = <product-name>`), records the literal `confluence_page_url` (retrying once on failure, setting `status = "failed"` and `confluence_page_url = null` if still failing), triggers `gr-L1-testing-strategy-quality-gate` once on final success, and returns `AgentOutput`.

## Input
- **Source:** `generator_output` from `L0-test-strategy-generator` + `<product-name>-test-strategy.md` from S3 (`tool-L0-s3-files-reader`) + Confluence (`<product-name>-target-architecture`, `<product-name>-solution-architecture`, optional `<product-name>-prd` via `tool-L0-confluence-reader-using-page-title`) + GitHub (`evaluation.md` rubric, Test Strategy template, and `kb-L0-test-strategy-best-practices.md` standards KB via `tool-L0-github-reader-using-PAT` on `aava-skills@main`).
- **Required runtime parameters:**
  - `generator_output` — `AgentOutput` from `L0-test-strategy-generator` (carries `workflow_execution_id` and `input_summary.product-name`)
  - `{{confluence-space-key}}` — Confluence space key containing `<product-name>-target-architecture`, `<product-name>-solution-architecture`, and optional `<product-name>-prd`
  - `{{confluence-test-strategy-space-key}}` — Confluence space key for publishing the evaluated Test Strategy
- **Optional runtime parameters:** None (`<product-name>` and `<workflow_execution_id>` are inherited from `generator_output`; GitHub coordinates are fixed in instructions).

## Output
- **Type:** `evaluation_result` (`schema_version = 1.0`)
- **Metadata:** `input_summary` (`source`, `product-name`, `prd_provided`, `wireframe_location`, `api_spec_location`, `target_architecture`, `solution_architecture`, `strategy_source`) and inherited `workflow_execution_id` / fresh `execution_id`.
- **Items:** 9 component `scores` (`0.0–1.0`), `overall_score` (`0.0–10.0`), `gates_passed`, `gates_failed`, `findings` (`FND-xx`), `fixes_applied` (`FIX-xx`), `final_decision` (`approved | fixed_and_approved | escalate_to_hitl`), and `confluence_page_url` (literal return from `tool-L0-confluence-writer-by-folder-name` or `null`).
- **Summary:** Concise `execution_summary` (max 30 words) covering `overall_score`, `final_decision`, gates failed, fix count, and Confluence write outcome.

## Composition
```text
agents/L0-test-strategy-generator-evaluator/
├── spec.yaml
├── README.md
└── evaluation.md
prompts/L0-test-strategy-generator-evaluator/
└── instructions.md
```
