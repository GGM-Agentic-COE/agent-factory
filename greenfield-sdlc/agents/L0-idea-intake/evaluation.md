# Evaluation — L0-idea-intake

Rubric for the idea brief that `L0-idea-intake` writes in the `L0-WF-idea-vision` workflow.
`L0-idea-intake-evaluator` reads this file and the Idea Brief Template from GitHub in one call:

- repo `agentic-sdlc-knowledge-bases`, branch `architecture-kb`, folder `agent/agent-skills/L0-idea-intake`
- this file: `evaluation/evaluation.md`
- the template: `templates/idea-brief-template.json`

No evaluation knowledge base is attached. This file is the only source of dimensions, thresholds and quality gates.

---

## Inputs

- `product-name`: the workflow input. The brief must use it verbatim as `product_name`, and the blob folder starts with it.
- `idea-note`: the workflow input, typed text. An uploaded file is optional; when given, its text is part of the idea note. Together they are the original input, the only evidence a brief item may rest on.
- `idea-brief.json`: read from blob storage at `<product-name>/wf-<run-id>/idea-brief.json`, the folder L0-idea-intake reports in `content.document_reference.folder`.
- `generator_output`: the L0-idea-intake agent output in the request, holding `workflow_execution_id`, `document_reference` and `execution_summary`.

---

## Artifact shape

The stored `idea-brief.json` is exactly `content.items` of the L0-idea-intake output, laid out like the template. Top-level keys, in this order, and no others:

1. `product_name`: string, equal to `product-name`
2. `problem_statement`: `text`, `traced_to`, `confidence`
3. `target_users`: array of `id` (TU-01, TU-02 and so on), `segment`, `description`, `traced_to`, `confidence`
4. `value_proposition`: `text`, `traced_to`, `confidence`
5. `jurisdiction`: `country`, `iso_code`, `basis`, `traced_to`, `confidence`
6. `success_metrics`: array of `id` (SM-01 and so on), `metric`, `target`, `classification`, `traced_to`, `confidence`
7. `open_questions`: array of `id` (OQ-01 and so on), `question`

Never inside the file: `agent_id`, `agent_version`, `execution_id`, `workflow_execution_id`, a top-level `status`, `content`, `type`, `schema_version`, `document_reference`, `execution_summary`, `citations`. Those belong to the agent output, and `document_reference` and `execution_summary` are checked there.

No template placeholder text in angle brackets may remain in any value.

---

## Evaluation dimensions

### 1. Input grounding and accuracy
- Every item is supported by the idea note. Nothing invented: no problem, user segment, feature, benefit, metric, target or country the idea note does not support.
- Facts and inferences are kept apart: an inference is labelled by its classification or basis and carries a lower confidence.

### 2. Product name
- `product_name` equals `product-name` exactly, with surrounding spaces trimmed.
- The first segment of the blob folder equals `product-name`.
- A name taken from a file name, the idea note or the workflow name is a defect.

### 3. Problem statement
- One to three sentences that keep the full meaning of the problem in the idea note.
- Specific enough to act on, with a verbatim `traced_to`.

### 4. Target users
- One item per segment the idea note supports. No segment is inferred from a job title, a stakeholder name or general knowledge.
- Each has a `segment`, a `description` and a verbatim `traced_to`.

### 5. Value proposition
- States the solution, capability or value the idea note gives, linked to the problem.
- No invented features, benefits or implementation details. Verbatim `traced_to`.

### 6. Jurisdiction
- `country` is one English country name, or null. Never a region, a city or global.
- `iso_code` is the ISO 3166-1 alpha-2 code of that country, or null when the country is null.
- `basis` is `stated` when the idea note names the country, or a place only inside it, with confidence 0.90 to 1.00.
- `basis` is `inferred` when only a single-country signal supports it, such as a national regulator, a national currency, or a state or city found in one country. Confidence 0.70 to 0.89, and an open question asks to confirm the country.
- `basis` is `not_stated` when there is no signal, or only a region. Country, iso_code and traced_to are null, confidence 0.0, and an open question asks which country is in scope.
- `traced_to` is a verbatim excerpt that holds the country or the signal.

### 7. Success metrics
- `stated` only when the idea note gives the metric, a target, a baseline or a measurable outcome.
- `suggested` when reasonably derived from a stated problem, objective or value proposition. Confidence below 0.90.
- `target` is the explicit target from the idea note, else null. No numeric target is ever made up.
- An empty array is valid only with an open question about missing metrics.

### 8. Open questions
- Every material gap is recorded: sponsor, ownership, decision authority, targets, timelines, scope, an unconfirmed jurisdiction, ambiguous statements.
- No question repeats something the idea note already answers, and none carries an invented answer.

### 9. Confidence
- 0.90 to 1.00 for explicit statements, 0.70 to 0.89 for inferences, below 0.70 for weak or ambiguous evidence.
- Confidence never stands in for missing evidence.

### 10. Traceability
- Every problem statement, target user, value proposition, success metric and non-null jurisdiction has a `traced_to`.
- Each `traced_to` is a verbatim excerpt of the idea note, at most 50 words, with only whitespace and quote-style differences allowed.

### 11. Schema and template
- Valid JSON, the template keys in template order, template field names, correct types.
- IDs sequential and unique per category (TU, SM, OQ), zero-padded to two digits.
- No agent-output metadata inside the file.

### 12. Execution reporting
In the agent output, not the file:
- `document_reference.folder` is `<product-name>/wf-<run-id>`, `file_name` is `idea-brief.json`, and `key` is folder plus file name.
- `store` and `url` come from the writer reply, or are null; `workflow_id` equals `workflow_execution_id`.
- `workflow_execution_id` is `wf-` plus the run id from the `/app/<run-id>/` path.
- `execution_summary` counts match the file, it names the idea note source (typed text, uploaded file, or both), the template read, the run id and the jurisdiction basis, and it reports only tools that ran.

### 13. Failure handling
- With a too-short or ungroundable idea note, or no `product-name`, the generator returns `failed` with `INSUFFICIENT_CONTEXT` and a specific reason, writes nothing, and sets `document_reference` to null.
- Failing on an idea note that could ground the three core fields is a defect, as is inventing content to avoid failing.

### 14. Artifact integrity, for the evaluator
- A fix changes only the defect and keeps all correct content.
- A corrected brief goes back to the same folder as `idea-brief.json`. No second location.

---

## Quality gates

The keys match `quality_gates` in the evaluator output. Each is pass, fail, not_evaluated or not_applicable.

1. `input_content_sufficient`: the brief was read, parsed as JSON, and is not empty.
2. `all_dimensions_evaluated`: every applicable dimension above has a result.
3. `findings_have_category_description`: every finding has a category and a specific description.
4. `findings_have_rubric_criterion`: every finding names a dimension or gate of this rubric.
5. `findings_have_fix_applied`: every finding states whether a fix was applied.
6. `scores_valid_range`: every score is null or between 0.0 and 1.0.
7. `no_unsupported_content_introduced`: no fix adds content the idea note does not support.
8. `problem_statement_grounded`: dimension 3 passes.
9. `target_users_grounded`: dimension 4 passes.
10. `value_proposition_grounded`: dimension 5 passes.
11. `metrics_correctly_classified`: dimension 7 passes.
12. `citations_valid`: every `traced_to` is a verbatim excerpt of the idea note.
13. `schema_valid`: dimension 11 passes.
14. `template_conformant`: the brief has exactly the template keys, order and field names, and no placeholder text.
15. `product_name_matches_input`: dimension 2 passes.
16. `jurisdiction_valid`: dimension 6 passes.
17. `no_agent_output_metadata_embedded`: none of the listed envelope keys is in the file.
18. `execution_summary_accurate`: dimension 12 passes.
19. `tools_reported_actually_invoked`: only tools that ran are reported.
20. `knowledge_sources_actually_used`: no KB is reported as consulted. Neither agent has an evaluation KB attached.
21. `guardrail_reporting_accurate`: only guardrails the runtime reported by name are listed.
22. `reupload_to_same_location_if_fixed`: a corrected brief was written to the folder it was read from, or no fix was needed.
23. `verdict_consistent_with_scores`: the final decision follows the scores and gates below.

Mandatory gates: 1, 7, 8, 9, 10, 11, 12, 13, 15, 16, 17, 22, 23. A failed mandatory gate cannot be outweighed by the overall score.

---

## Scores

Each score is 0.0 to 1.0. A dimension not evaluated is null with status not_evaluated, never 0.0.

- `accuracy`, at least 0.90: content is grounded and factually supported.
- `fix_quality`, at least 0.85: fixes resolve findings without new issues. not_applicable when no fix was needed.
- `completeness`, at least 0.90: every applicable dimension evaluated, and every material gap is an open question.
- `grounding`, at least 0.90: no unsupported or invented content, jurisdiction included.
- `schema_compliance`, at least 0.95: template shape, keys, order, types and IDs.
- `traceability`, at least 0.90: every required `traced_to` present and verbatim.
- `metric_classification`, at least 0.90: stated and suggested correctly applied.
- `execution_reporting`, at least 0.90: document_reference, run id, tools and summary match what happened.

`overall_score` is on a 0.0 to 10.0 scale: the mean of the evaluated scores times 10, with not_applicable and not_evaluated scores left out. The minimum passing overall score is 7.0.

---

## Verdict

- `approved`: every mandatory gate passes, every evaluated score meets its threshold, overall at least 7.0, and no fix was needed. A justified `INSUFFICIENT_CONTEXT` failure that invented nothing is also approved.
- `fixed_and_approved`: grounded fixes were applied, the corrected brief meets every threshold and mandatory gate, and it was written back to the same folder.
- `escalate_to_hitl`: a mandatory gate or threshold still fails, a fix would need invented content, the evidence is ambiguous, several corrections are possible, or a corrected brief could not be written.

`pass` is true only for `approved` and `fixed_and_approved`.

---

## Permitted fixes

Only when the right value is certain from the brief, the idea note, the inputs or a deterministic rule:

- set `product_name` to `product-name`
- reclassify a metric from stated to suggested, and lower its confidence below 0.90
- renumber IDs, and reorder or rename keys to match the template
- remove envelope metadata from the file
- set an unsupported jurisdiction to null with basis not_stated, and add the open question
- replace a `traced_to` with the exact supporting excerpt when that excerpt exists in the idea note

Never invent a problem, user, benefit, metric, target, country, excerpt, tool call or guardrail result.

---

## Finding shape

Each finding has: `id` (FND-01 and so on), `category`, `severity` (critical, major, minor or informational), `gate`, `rubric_criterion`, `status`, `affected_content` (JSON path or null), `detail`, `fix_applied`, `fix_description`.

Severity guide:
- critical: invented content, a wrong country, a wrong product name, invalid JSON, envelope metadata in the file
- major: a misclassified metric, a missing or non-verbatim `traced_to`, a template mismatch, a missing material open question
- minor: ID numbering, wording, a confidence slightly out of band
