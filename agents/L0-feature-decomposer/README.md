# L0-feature-decomposer

## Purpose
Decompose approved Jira Epics into the minimum grounded set of independently shippable Features.

## What does it do?
- Accepts: Evaluator-approved Epic AgentOutput, direct epics.json, or uploaded epics.json.
- Produces `features` in the standard AgentOutput envelope.
- Preserves workflow lineage and exact source traceability.
- Performs a light mechanical self-check before downstream evaluation.

## How does it work?
1. Validates mandatory inputs and workflow identifiers.
2. Loads the configured standards and knowledge bases.
3. Processes only grounded source content.
4. Validates IDs, required fields, and traceability.
5. Returns the final structured AgentOutput and execution summary.

## Input
- **Source:** Evaluator-approved Epic AgentOutput, direct epics.json, or uploaded epics.json.
- **Required:** Valid source content and required workflow parameters.
- **Optional:** Alternate source supported by the prompt precedence rules.

## Output
- **Type:** `features`
- **Items:** `features` plus `gaps`.
- **Metadata:** Confidence, concise reasoning, and exact citation for primary items.
- **Summary:** Item counts, decisions, self-check outcome, KBs, guardrails, tools, and gaps.

## Composition
```text
agents/L0-feature-decomposer/
├── spec.yaml
├── README.md
├── prompt/
│   └── instructions.md
└── standards/
    └── kb-L0-features-best-practices.md
```
