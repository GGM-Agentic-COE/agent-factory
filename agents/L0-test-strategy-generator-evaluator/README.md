# L0-test-strategy-generator-evaluator

## Purpose
Independently evaluate and safely correct the Programme Increment Test Strategy (`test-strategy.md`) produced by `L0-test-strategy-generator` against freshly fetched architecture documents, optional PRD, the GitHub evaluation rubric (`evaluation.md`), and the GitHub document template before publishing the final evaluated document to Confluence.

## What does it do?
- **Accepts:** `generator_output` from `L0-test-strategy-generator` (providing `workflow_execution_id` and `ProductName`) plus `test-strategy.md` read from blob storage under `<workflow_execution_id>`.
- **Fetches independently:** Target Architecture (`<ProductName>-target-architecture`), Solution Architecture (`<ProductName>-solution-architecture`), and optional PRD (`<ProductName>-prd`) from Confluence via `tool-L0-confluence-reader-using-page-title` (`space_key = {{confluence-space-key}}`); `evaluation.md` rubric and Test Strategy document template from GitHub (`aava-skills@main`).
- **Evaluates & corrects:** Runs gates `G1`–`G10` in order per `evaluation.md`, re-derives version parity, ID traceability, obligations, thresholds, pack governance, and `PEND-*` coverage, fixes mechanically-recoverable gaps, and escalates ambiguous findings.
- **Publishes:** Unconditionally writes the evaluated `test-strategy.md` verbatim (with applied fixes) to Confluence via `tool-L0-confluence-writer-by-folder-name` (`title = '<ProductName>-test-strategy'`, `space_key = {{confluence-test-strategy-space-key}}`, `folder_name = <ProductName>`), and triggers guardrail `gr-L1-testing-strategy-quality-gate` once on final successful iteration.

## How does it work?
1. Validates `generator_output` and inherits `workflow_execution_id` (`wf-<uuid>`) and `<ProductName>` (`generator_output.input_summary.ProductName`), generating a fresh `execution_id` (`exec-<uuid>`).
2. Fetches Target Architecture, Solution Architecture, and optional PRD from Confluence (`space_key = {{confluence-space-key}}`), `evaluation.md` rubric and document template from GitHub (`L0-test-strategy-generator/evaluation` and `L0-test-strategy-generator/templates` on `aava-skills@main`), and `test-strategy.md` from blob storage (`folder_name = <workflow_execution_id>`).
3. Verifies mandatory declaration sections (`APP-2`, `DAT-1`, `DAT-3`), Target approval, `satisfies_from` version parity, and `input_summary` consistency.
4. Evaluates gates `G1`–`G10` across all 12 sections + `Appendix A` against `evaluation.md`, scoring 9 dimensions (`0.0–1.0`) and `overall_score` (`0.0–10.0`).
5. Applies permitted mechanical fixes per `evaluation.md`, writes the final `test-strategy.md` to Confluence (`title = '<ProductName>-test-strategy'`, `space_key = {{confluence-test-strategy-space-key}}`, `folder_name = <ProductName>`), records the literal `confluence_page_url` (retrying once on failure, setting `status = "failed"` and `confluence_page_url = null` if still failing), triggers `gr-L1-testing-strategy-quality-gate` once on final success, and returns `AgentOutput`.

## Input
- **Source:** `generator_output` from `L0-test-strategy-generator` + `test-strategy.md` from blob storage + Confluence (`<ProductName>-target-architecture`, `<ProductName>-solution-architecture`, optional `<ProductName>-prd`) + GitHub (`evaluation.md` rubric and Test Strategy template on `aava-skills@main`).
- **Required runtime parameters:**
  - `generator_output` — `AgentOutput` from `L0-test-strategy-generator` (carries `workflow_execution_id` and `input_summary.ProductName`)
  - `{{confluence-space-key}}` — Confluence space key containing `<ProductName>-target-architecture`, `<ProductName>-solution-architecture`, and optional `<ProductName>-prd`
  - `{{confluence-test-strategy-space-key}}` — Confluence space key for publishing the evaluated Test Strategy
- **Optional runtime parameters:** None (`<ProductName>` and `<workflow_execution_id>` are inherited from `generator_output`; GitHub coordinates are fixed in instructions).

## Output
- **Type:** `evaluation_result` (`schema_version = 1.0`)
- **Metadata:** `input_summary` (`source`, `ProductName`, `prd_provided`, `target_architecture`, `solution_architecture`, `strategy_source`) and inherited `workflow_execution_id` / fresh `execution_id`.
- **Items:** 9 component `scores` (`0.0–1.0`), `overall_score` (`0.0–10.0`), `gates_passed`, `gates_failed`, `findings` (`FND-xx`), `fixes_applied` (`FIX-xx`), `final_decision` (`approved | fixed_and_approved | escalate_to_hitl`), and `confluence_page_url` (literal return from Confluence writer or `null`).
- **Summary:** Concise `execution_summary` (max 30 words) covering `overall_score`, `final_decision`, gates failed, fix count, and Confluence write outcome.

## Composition
```text
agents/L0-test-strategy-generator-evaluator/
├── spec.yaml
├── README.md
├── evaluation/
│   └── evaluation.md
└── prompt/
    └── instructions.md
```
