# L0-epics-generator-evaluator

## Purpose
Independently evaluate and safely correct PRD-derived Jira Epics before Feature decomposition.

## What does it do?
- Accepts: Epic Creator AgentOutput plus the exact referenced or directly supplied PRD.
- Produces `epics` in the standard AgentOutput envelope.
- Preserves workflow lineage and exact source traceability.
- Performs independent gate evaluation and safe correction.

## How does it work?
1. Validates mandatory inputs and workflow identifiers.
2. Loads the configured standards and knowledge bases.
3. Processes only grounded source content.
4. Validates IDs, required fields, and traceability.
5. Returns the final structured AgentOutput and execution summary.

## Input
- **Source:** Epic Creator AgentOutput plus the exact referenced or directly supplied PRD.
- **Required:** Valid source content and required workflow parameters.
- **Optional:** Alternate source supported by the prompt precedence rules.

## Output
- **Type:** `epics`
- **Items:** `epics` plus `gaps`.
- **Metadata:** Confidence, concise reasoning, and exact citation for primary items.
- **Summary:** Item counts, decisions, self-check outcome, KBs, guardrails, tools, and gaps.

## Composition
```text
agents/L0-epics-generator-evaluator/
├── spec.yaml
├── README.md
├── evaluation/
│   └── evaluation.md
└── prompt/
    └── instructions.md
```
