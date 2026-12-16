# L0-user-journey-mapper-evaluator

> **Status: built, version 1.0.** `spec.yaml`, `output_schema.json`, `evaluation.md`,
> `agents/L0-user-journey-mapper-evaluator/prompt/instructions.md` and three examples exist. The examples were
> produced by a script that implements the evaluator's checks (rules 2–6): it finds nothing in the clean F-01.1 and
> F-01.4 documents, finds both defects seeded in the F-01.1 draft, and applying the two fixes reproduces the clean
> document exactly. Both outputs validate against the generator's schema and this one. `golden/` is not built.

## Purpose

Runs immediately after `L0-user-journey-mapper`, **once per feature**. It re-checks the feature's
`user-journeys-<feature id>.md` independently, fixes what is mechanical, and **publishes it to Confluence** as
`<product_name>-user-journeys-<feature id>`: the page the feature's wireframe and UI HLD runs, and later features that
reuse its screens, read by title.

**Inputs:** `product_name` and `confluence_space_key` (the space pages are read from and published to), plus the generator's output. The PRD is read from the page
`<product_name>-prd`; earlier features' journeys from `<product_name>-user-journeys-<feature id>` for each feature the
document reuses from. The method KB is the knowledge attached in AAVA: its sections arrive as excerpts in the
agent's context and are used first; a search (`KnowledgeRAGTool`) is only for a UJ section the excerpts lack, retried
once, and a failed search does not stop the run. The rubric is read from GitHub at a fixed location
in the prompt: `aava-skills`, `main`, `L0-user-journey-mapper/evaluation`. The generator never publishes; this agent always does, including on escalation.

## What it checks, independently

| Check | Rebuilt from | Fixable? |
|---|---|---|
| The feature's FRs = Section 6.1 | The feature's `R`n ids, resolved by position in the PRD | No: escalate |
| Its acceptance criteria = Section 6.2 | None: the feature comes from Jira without its criteria, so 6.2 must be the not-available line, and any cited AC id is removed as invented | No: escalate (invented ids: **yes**) |
| Nothing outside scope | Every FR any journey, step, path or screen cites | No: escalate |
| Every cited touchpoint is defined or reused; every defined one is used | Section 4's steps and paths | No: escalate |
| Each screen's Used by | Section 4's steps and paths | **Yes**: set from the steps |
| Every reused id exists in its defining feature | The earlier features' published journeys | Wrong feature named: **yes**; otherwise escalate |
| Minted ids carry the feature's number and run without gaps | The document | No: never renumber |
| The status line names every blocker | Section 7 | **Yes**: rewrite from Section 7 |
| The rubric's Style gates | The document | **Yes**, mechanically |

## Examples

| Scenario | Shows |
|---|---|
| HarvestLink F-01.1 | **fixed_and_approved.** The S3 draft (`examples/artifacts/user-journeys-F-01.1-generator-draft.md`) omits approval blocker `UQ-01.1-04` from the status line and `J-01.1-02.E1` from `SCR-01.1-02`'s Used by; both are fixed and the corrected document published |
| HarvestLink F-01.4 | **approved.** Reuse of `P-01.1-01` and `SCR-01.1-01` is verified against the F-01.1 page |
| Document unreadable | **INSUFFICIENT_CONTEXT.** The S3 file is gone and the generator JSON has no content: nothing evaluated or published |

## Open items

1. **Confluence pages append.** The writer appends to an existing page with the same title, so a re-run adds a
   second copy below the first. Updating in place needs a writer that replaces the page body.
2. **Reuse needs the earlier pages.** The defining features come from the document itself, and their pages are read
   by title. A page that can't be found makes the reuse check unperformed, and the run is escalated.
3. **`golden/` is not built.**
