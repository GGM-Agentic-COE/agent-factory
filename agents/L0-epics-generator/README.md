# L0-epics-generator

## Purpose
Convert one approved PRD into grounded business-altitude Jira Epics with exact source traceability.

## What does it do?
- Accepts: One approved PRD from direct input, file upload, or Confluence, plus Project and source_reference_path.
- Produces `epics` in the standard AgentOutput envelope.
- Preserves workflow lineage and exact source traceability.
- Performs a light mechanical self-check before downstream evaluation.

## How does it work?
1. Validates mandatory inputs and workflow identifiers.
2. Loads the configured standards and knowledge bases.
3. Processes only grounded source content.
4. Validates IDs, required fields, and traceability.
5. Returns the final structured AgentOutput and execution summary.

## Input
- **Source:** One approved PRD from direct input, file upload, or Confluence, plus Project and source_reference_path.
- **Required:** Valid source content and required workflow parameters.
- **Optional:** Alternate source supported by the prompt precedence rules.

## Output
- **Type:** `epics`
- **Items:** `epics` plus `gaps`.
- **Metadata:** Confidence, concise reasoning, and exact citation for primary items.
- **Summary:** Item counts, decisions, self-check outcome, KBs, guardrails, tools, and gaps.

## Composition
```text
agents/L0-epics-generator/
├── spec.yaml
├── README.md
├── prompt/
│   └── instructions.md
└── standards/
    ├── kb-L0-epics-best-practices.md
    └── product.value-scoring.md
```
