# L0-vision-statement-generator-evaluator

## Purpose

This is the last automated checkpoint before a human (the Product Lead)
reads the vision document. If a serious regulatory finding was dropped anywhere in
the pipeline, this is the last place it can still be caught before it
reaches a person who will reasonably assume nothing was silently lost. This
agent's entire job is verifying that reconciliation is real, not just
claimed in the generator's own execution_summary.

## What does it do?

Reads the vision document `L0-vision-statement-generator` saved to S3
(`vision.md`), and produces:
- A reconciliation coverage check: every Amber/Red regulatory constraint_id
  must appear in at least one `open_risks` entry's `related_ids` — checked
  by set membership, not by trusting a count
- A groundedness check: the Amber/Red set rebuilt from
  `regulatory-feasibility.md` itself, so a constraint dropped *before*
  `regulatory_posture` is caught rather than scored as full coverage
- An executive-summary integrity check: every sentence checked individually
  against the sections below it
- A viability_score consistency check across `regulatory-feasibility.md`,
  `items` and `vision.md` — plus a narrative check that a
  capped score is matched by a Bottom line and Section 12 naming the constraint that
  caused the cap
- Fixes for mechanically-recoverable gaps (built from the constraint's own
  mitigation_summary); escalation for anything requiring new judgment

## How does it work?

```
generator ──► S3: <product>/<wf id>/vision.md ──► this evaluator (evaluate + fix) ──► Confluence: <Product Name>-vision
```

1. Reads `vision.md` (written by the generator), `regulatory-feasibility.md`,
   `idea-brief.json` and (optionally) `market-analysis.md` from **S3** with
   `tool-L0-s3-files-reader`: `vision.md` and `regulatory-feasibility.md`
   from the run folder, `idea-brief.json` and `market-analysis.md` from the
   brief's original folder. Both folders come from the generator's
   `artifacts[0].storage` (`run_folder`, `source_folder`); there is no folder
   input. Everything checked is built from `vision.md`; the
   generator's JSON output supplies only `workflow_execution_id`, plus the
   document itself when the generator could not save it to S3. The brief is
   **JSON**, parsed by key path
2. Reads the scoring rubric (`evaluation.md`) from GitHub with
   `tool-L0-github-reader-using-app` — one call, fixed in the prompt: repo
   `aava-skills`, branch `main`, folder
   `agent/agent-skills/L0-vision-statement-generator/evaluation`. No
   examples are read. An unreadable rubric fails with `REFERENCE_UNAVAILABLE`
   rather than scoring against a remembered bar
3. Computes the coverage-gap set (Amber/Red constraint_ids minus covered ids)
4. Checks each executive_summary sentence for grounding elsewhere in the document
5. Checks viability_score wasn't silently altered — against
   `regulatory-feasibility.md` as the authoritative source. It is **never
   re-derived here**: that already happened in
   `L0-regulatory-feasibility-checker-evaluator`, and a discrepancy at
   this point is a finding to report, not arithmetic to redo
6. Checks the Product Name: the H1 and the Document Control Product row carry the same
   name, and an agent-proposed name is labelled as proposed. It aligns or
   labels a name, and never picks one of its own
7. Fixes what's mechanically recoverable in its working copy of the
   document; escalates anything requiring new analysis rather than
   inventing content. Nothing is written back to S3 — the S3
   `vision.md` stays as the generator's draft
8. **Publishes** the corrected document to Confluence with
   `tool-L0-confluence-writer-by-folder-name` — `title = <Product Name>-vision`, content
   converted to XHTML, `space_key` and `folder_name` from the inputs — for **every** decision,
   including `escalate_to_hitl`. The human reviews it in Confluence; issues
   that couldn't be fixed are listed in the findings

## Inputs

| Input | Required | Value | Used for |
|---|---|---|---|
| `OPTIONAL-idea-brief-json` | No | Same as the checker's: the brief pasted, or `idea-brief.json` uploaded (counts the same) | The brief the vision is checked against, when it is not read from S3. Ignored when `brief_source` is `intake` |
| `confluence-space-key` | Yes | The space key, e.g. `AAVAKB`; never a page id | Publishing the evaluated vision on every run |
| `confluence-folder-name` | No | The exact title of the Confluence folder the page goes into, e.g. `Regulatory Vision`. Empty → the root of the space | Finding the folder; the folder must exist and its title must be unique in the space |

Passed by the workflow: the vision generator's JSON output: `workflow_execution_id`, `artifacts[0].storage`
(`run_folder`, `source_folder`, `brief_source`), and the whole `vision.md` in `artifacts[0].content` only when the
generator could not save it.

Not inputs:
- **Documents:** `vision.md` and `regulatory-feasibility.md` from the run folder; `idea-brief.json` and any
  `market-analysis.md` from the source folder.
- **Rubric:** read from a fixed location, `aava-skills`, branch `main`, `agent/agent-skills/L0-vision-statement-generator/evaluation`.
- **Confluence title:** `<Product>-vision`, from the document's Product row.

## Tools (names as attached in AAVA)

| Tool | Calls per run | What it does here |
|---|---|---|
| `tool-L1-s3-files-reader` | At most 4 | Reads `vision.md` and `regulatory-feasibility.md` from the run folder, and `idea-brief.json` and `market-analysis.md` from the source folder. One call when the two folders are the same |
| `tool-L1-github-reader-secrets-manager-using-app` | At most 2 | Reads the rubric `evaluation.md` from `aava-skills` / `main` / `agent/agent-skills/L0-vision-statement-generator/evaluation` |
| `tool-L0-confluence-writer-by-folder-name` * | At most 2 | Publishes the corrected vision to `<Product>-vision` in the `confluence-folder-name` folder, on every run, including escalations |

Corrections go to Confluence only, and the S3 `vision.md` stays the generator's draft. No KB is attached.

\* Repo name. Check the name AAVA shows for it once it is attached, and update this table. It writes Markdown or XHTML, and an existing page with the same title is **replaced** in its current place, not moved into the folder.

## Output

- **Type:** `vision_statement` — the generator's own type. This agent
  re-emits the corrected result with the evaluation attached under
  `items.evaluation`, not a separate evaluation-only shape
- **Items:** the generator's full item sections, plus `evaluation` carrying
  `scores`, `overall_score`, `findings[]`, `fixes_applied[]`,
  `reconciliation_check`, `final_decision` — see `output_schema.json`
- **Artifacts:** the Confluence page `<Product Name>-vision`, always published
- **Summary:** overall score, coverage-gap result, executive-summary
  integrity result, viability_score consistency, guardrail results

## Composition

```
agents/L0-vision-statement-generator-evaluator/
├── spec.yaml
├── evaluation.md
├── output_schema.json
├── README.md
├── examples/
│   ├── input-01-coverage-gap.json
│   ├── output-01-coverage-gap.json
│   ├── input-02-unsupported-summary-claim.json
│   └── output-02-unsupported-summary-claim.json
└── golden/v1.0.0/
    ├── input-golden-01-harvestlink.json
    ├── golden-01-harvestlink.json
    ├── input-golden-02-fabricated-risk.json
    └── golden-02-fabricated-risk.json

prompts/L0-vision-statement-generator-evaluator/
└── instructions.md
```
