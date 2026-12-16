# L0-requirements-elicitor

## Purpose

An approved vision is a direction, not something a team can build or test
against. This agent is the first step of Phase 1: it turns the approved
vision document into a set of functional requirements that are each
Singular, Traceable, and Unambiguous. It refuses to run unless the vision
carries a recorded approval, so nothing downstream is built on an unapproved
vision.

## What does it do?

Reads the vision document from Confluence and writes the full requirement
set to S3 as `<workflow_execution_id>/{product_name}-requirements.json`:
- **product_name** — taken from the vision document's title
  (`<product_name>-vision.md`)
- **functional_requirements[]** — one object per atomic, testable capability:
  - `id` (FR-001, FR-002...), `title`, and the `statement` carried verbatim
  - `citation` to the exact vision section the FR came from
  - 2-3 `acceptance_criteria` derived directly from the statement
  - `depends_on` (another FR-id or "None"), `priority` (High / Medium / Low)
  - `notes` when the FR came from splitting a compound clause
  - `confidence` and `reasoning`
- **compound_splits[]** — every vision clause that bundled two or more
  independently testable capabilities, with the FR-ids it was split into

The S3 file is the artifact of record. The JSON output carries meta points
only (product_name, counts, FR ids and titles, a short summary) and the S3
location — never statements or acceptance criteria.

## How does it work?

Tool calls happen in a fixed order, stated at the top of the prompt's
INSTRUCTIONS:
1. Reads the vision document with `tool-L0-confluence-reader`
   (`page_id` = `confluence_vision_page_id`)
2. Takes `product_name` from the vision document's title — no tool call
3. Reads `kb-L0-requirements-quality-standard` with the GitHub reader
4. Generates a new `workflow_execution_id` (it is the first agent in the
   run, so the id starts here and every later agent copies it) and a fresh
   `execution_id`
5. Validates the precondition: if the vision did not succeed or has no
   approval comment, returns INSUFFICIENT_CONTEXT and writes nothing
6. Reads every section of the vision, one by one, and extracts one FR per
   testable capability; splits compound clauses and records each split
7. Runs a mechanical self-check only against the KB: no unqualified vague
   terms, no remaining compound clauses, sequential IDs, every FR cited.
   Deeper checks (coverage, testability, consistency) are left to
   `L0-requirements-elicitor-evaluator`
8. Writes the requirements file once with `tool-L0-s3-writer` (one retry on
   error; a location is never reported unless the tool confirmed it)

## Input

- **Source:** direct input (runtime parameters); the vision document is read
  from Confluence
- **Required:** `confluence_vision_page_id` — Confluence page_id of the
  approved vision document
- **Required:** `github-requirements-elicitor-kb-folder-location`,
  `github-requirements-elicitor-kb-repo-name`,
  `github-requirements-elicitor-kb-branch` — where
  `kb-L0-requirements-quality-standard` lives in GitHub

## Output

- **Type:** `requirements`
- **Items:** `product_name`, `counts`, `functional_requirements[]`
  (`id`, `title` only), `summary` (<=150 chars)
- **Artifacts:** `{product_name}-requirements.json`, `storage.provider: s3`,
  `storage.folder` = `<workflow_execution_id>`, `storage.location` =
  `<bucket>/<key>` (null if the write failed)
- **Summary:** FR count and splits made, which clauses were split and why,
  self-check changes, the S3 location, KB consulted, guardrails, tools
  invoked, gaps flagged

## Composition

```
agents/L0-requirements-elicitor/
├── README.md
├── spec.yaml
├── prompt/
│   └── instructions.md
└── standards/
    └── requirements-quality-standard.md
```

Upstream: the vision's human approval gate (approved vision in Confluence).
Downstream: `L0-requirements-elicitor-evaluator` (reads the requirements
file from S3).
