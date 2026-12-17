# L0-regulatory-feasibility-checker-evaluator

## Purpose

This is the highest-stakes evaluator in Phase 0. A false negative here — a
Red constraint that slips through unmitigated, or gets quietly relabeled
Amber to avoid writing a mitigation — is a compliance risk that reaches a
human decision-maker looking already handled. This agent's entire job is to
re-derive severity independently rather than trust the generator's own
classification at face value.

Since v2.0 it also holds the gate number itself. The viability score is
derived by the generator and **re-derived here from the final, post-fix
constraints** — because a severity fix that failed to move the score would
let a blocked idea clear `qg-L0-viability-score` and auto-publish.

## What does it do?

Accepts the original input and draft output from
`L0-regulatory-feasibility-checker` and produces:
- Independent scores across 5 dimensions
- A severity-mismatch check: does each constraint's rationale actually
  support its stated Green/Amber/Red label?
- Validation of any overall_status "discount" claim — confirming every
  Amber/Red item genuinely has a non-legal-review mitigation before
  accepting a one-level-better verdict
- A jurisdiction check: the brief's `jurisdiction.country` against the
  jurisdiction each KB declares, then every citation against the resolved
  answer. A real regulation of the wrong country passes both an existence
  check and a plausibility check — this is the only check that catches it,
  and it also catches *false equivalence*, where the correct local regime is
  named but reasoned through a foreign analogue's mechanics
- A category coverage sweep: every applicable category in
  the Regulatory Frameworks Index KB's `#coverage-categories` must be either a
  constraint or a declared `categories_not_applicable` entry — absent from
  both is a finding. That list is read from the KB, not authored here, so
  this audit and the generator's sweep are provably the same list
- An independent re-derivation of `viability_score` from the final
  constraints, with every cap the constraints actually trigger
- Fixes for mechanically-correctable issues; escalation for any
  genuinely-unmitigated Red constraint, with zero exceptions

## How does it work?

1. Ingests the generator's original input and draft output
2. Reads `regulatory-feasibility.md` from the run folder
   (`artifacts[0].storage.folder` of the generator's output,
   `<product>/<workflow_execution_id>`) and `idea-brief.json` from its
   original folder (`storage.source_folder`) with `tool-L0-s3-files-reader` —
   two calls, or one when the folders match. There is no folder input — the
   brief is **JSON**, parsed by key path, not scanned as markdown. A correction is written back to the same S3 key with
   `tool-L0-s3-writer`
3. Reads both regulatory KBs, from the excerpts AAVA supplies (a search only for a missing section), the Regulatory Frameworks Index KB and
   the Domain Regulatory KB, **attached in AAVA**: the same two the
   generator has attached, to sanity-check citations and re-run the category sweep.
   Because both agents use the same KBs, the audit and the sweep cannot
   diverge. Anchors are matched as headings
4. Reads the scoring rubric (`evaluation.md`) from GitHub with
   `tool-L0-github-reader-using-app` — one call, fixed in the prompt: repo
   `aava-skills`, branch `main`, folder
   `agent/agent-skills/L0-regulatory-feasibility-checker/evaluation`.
   No examples are read. An unreadable rubric, or no KB carrying `#coverage-categories`, fails with
   `REFERENCE_UNAVAILABLE`. Corrections still go back to S3, never
   to the repository or Confluence
5. Checks every constraint's citation, mitigation/legal-review status, and
   whether its severity label actually matches its rationale
6. Validates any claimed overall_status discount against its precondition
7. Re-derives viability: `regulatory_posture × 0.60 + idea_clarity × 0.40`,
   then the lowest of that and every cap (`red_constraint` 6.0,
   `regulatory_overall_red` 6.0, `requires_legal_review` 6.5). A score at or
   above 7 emitted while a Red or legal-review constraint stands is both a
   fail finding and an automatic `escalate_to_hitl`
8. Fixes mechanical issues and writes any content change back into
   `regulatory-feasibility.md` — a viability correction touches **both** the
   Document Control table, Section 2 and the Viability Score section; escalates anything
   requiring a mitigation this evaluator can't independently justify

## Inputs

| Input | Required | Value | Used for |
|---|---|---|---|
| `OPTIONAL-idea-brief-json` | No | Same as the checker's: the brief pasted, or `idea-brief.json` uploaded (counts the same) | The brief to audit against, when it is not read from S3. Ignored when the checker's `brief_source` is `intake` |
| `confluence-space-key` | Yes | The space key, e.g. `AAVAKB`; never a page id | Publishing the review page, only when `final_decision` is `escalate_to_hitl` |
| `confluence-folder-name` | No | The exact title of the Confluence folder the page goes into, e.g. `Regulatory Vision`. Empty → the root of the space | Finding the folder; the folder must exist and its title must be unique in the space |

Passed by the workflow:
- **`original_input`, `generator_output`:** the checker's input and JSON output: constraints, overall status,
  categories not applicable, viability, open items, and `artifacts[0].storage` (`folder`, `source_folder`,
  `brief_source`).
- **`workflow_execution_id`:** copied from the checker's output, never created.

Not inputs:
- **The document:** `regulatory-feasibility.md`, from the run folder in the checker's `artifacts[0].storage.folder`.
- **The brief:** from `source_folder`, unless it was pasted or uploaded and the run did not start from the intake.
- **Rubric:** read from a fixed location, `aava-skills`, branch `main`, `agent/agent-skills/L0-regulatory-feasibility-checker/evaluation`.
- **KBs:** the same two as the checker's, attached in AAVA.

## Tools (names as attached in AAVA)

| Tool | Calls per run | What it does here |
|---|---|---|
| `tool-L1-s3-files-reader` | At most 4 | Reads `regulatory-feasibility.md` from the run folder, and `idea-brief.json` from the source folder when it was not given directly. One call when the two folders are the same |
| `tool-L1-github-reader-secrets-manager-using-app` | At most 2 | Reads the rubric `evaluation.md` from `aava-skills` / `main` / `agent/agent-skills/L0-regulatory-feasibility-checker/evaluation` |
| `tool-L1-s3-writer` | At most 2 | Re-saves `regulatory-feasibility.md` to the same key, only when a fix changed its text |
| `tool-L0-confluence-writer-by-folder-name` * | At most 2 | Publishes `<idea title> - Regulatory Feasibility - Need Review` into the `confluence-folder-name` folder, only on escalation |

Attached KBs: the Regulatory Frameworks Index KB and the Domain Regulatory KB, the same two as the checker's,
so the coverage audit reads the same sweep list.

\* Repo name. Check the name AAVA shows for it once it is attached, and update this table. It writes Markdown or XHTML, and an existing page with the same title is **replaced** in its current place, not moved into the folder.

## Output

- **Type:** `regulatory_feasibility` — the generator's own type. This agent
  re-emits the corrected result with the evaluation attached under
  `items.evaluation`, not a separate evaluation-only shape
- **Items:** the generator's full result including the re-derived
  `viability`, plus `evaluation` carrying `scores`, `overall_score`, `pass`,
  `findings[]`, `fixes_applied[]`, `groundedness_check`, `viability_check`,
  `final_decision` — see `output_schema.json`
- **Artifacts:** `regulatory-feasibility.md` — re-saved if corrected,
  otherwise referenced at its original location
- **Summary:** overall score, severity-mismatch findings, discount validation
  result, uncovered categories, the re-derived score with its caps, guardrail
  results

## Composition

```
agents/L0-regulatory-feasibility-checker-evaluator/
├── spec.yaml
├── evaluation.md
├── output_schema.json
├── README.md
├── examples/
│   ├── input-01-mislabeled-severity.json
│   ├── output-01-mislabeled-severity.json
│   ├── input-02-invalid-discount.json
│   └── output-02-invalid-discount.json
└── golden/v1.0.0/
    ├── input-golden-01-harvestlink.json
    ├── golden-01-harvestlink.json
    ├── input-golden-02-unmitigated-red.json
    └── golden-02-unmitigated-red.json

prompts/L0-regulatory-feasibility-checker-evaluator/
└── instructions.md
```
