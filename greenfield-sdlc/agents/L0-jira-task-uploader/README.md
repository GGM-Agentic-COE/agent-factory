# L0-jira-task-uploader

## Purpose

Uploads the approved feature-cycle plan to Jira. It runs after the tasks decomposer and its evaluator. Every Work Unit becomes one Jira Task, linked (Relates) to its own Feature and never to the Epic. The Feature is already under the Epic. This agent only uploads: it never changes, splits or re-estimates units.

## What does it do?

1. Takes the run folder, `workflow_execution_id` and verdict from the upstream output. If the evaluator rejected the plan, it stops without uploading.
2. Reads `tasks.json` and `task-breakdown.md` from the run folder with `tool-L0-s3-files-reader`, so what gets uploaded includes the evaluator's fixes.
3. Drops a unit and logs it when:
   - a required field is missing;
   - its Feature or Epic isn't a Jira key; or
   - its `task_id` is a duplicate.

   It then groups the remaining units by Feature.
4. Builds one payload per Feature, with no top-level `SourceIssueId`. Each issue gets:
   - **Summary:** `<task_id>: <title>`.
   - **Labels:** `[task_id, kind, layer]`.
   - **`SourceIssueId`:** its own Feature's key.
   - **Description:** an object with these keys:
     - `description`: the unit's detail paragraph.
     - `testing`: build units only.
     - `details`: Feature, Epic, kind, layer, owner, agents, day, effort, dependencies, output, verification and source.
   - **Acceptance Criteria** in `customfield_10240`, on every unit.
   - **Technical Criteria** in `customfield_10705`, on design and build units only. The key is left out when a unit has none.

   Both criteria fields are Paragraph fields, so each list is sent as a rich-text bullet list. The criteria are copied from `tasks.json`; the uploader never writes them.

   No issue has a `parentKey`. The Jira writer doesn't set a parent, so the link to the Feature is the only relationship.
5. Calls the Jira writer once per Feature, never retried. A failure on one Feature doesn't stop the others. It reports what was created, failed or left unlinked, per Feature. URLs are always built as `<base_url>/browse/<key>`, because the tool returns keys only.

## Inputs

| Input | Placeholder | Required | Description |
|-------|-------------|----------|-------------|
| Upstream output | none (passed by the workflow) | ✓ | The evaluator's (or generator's) AgentOutput; gives the S3 run folder and `workflow_execution_id`. Units typed directly into the request are not accepted. |

Everything else is derived:

- **Project key:** from the Epic key, else from the request text, else `AS`.
- **Base URL:** fixed at `https://schreiberfoods.atlassian.net`. Only a site URL in the request text replaces it.
- **Custom field ids:** `customfield_10240` (Acceptance Criteria) and `customfield_10705` (Technical Criteria) are fixed for that site. Both fields are on the Task create screen in project AS (checked 2026-12-21).
- **Jira writer version:** the attached Jira writer must be the version that sends `customfield_<id>` keys (on `main` since commit `fc72a04`). An older one drops them without an error.

**Volume:** a cycle holds about 25 to 35 units, so an Epic with 7 Features creates about 200 Tasks in 7 Jira writer calls.

## Tools

| AAVA tool | Calls | Purpose |
|-----------|-------|---------|
| `tool-L0-s3-files-reader` | 1 (retry 1) | Reads `tasks.json` and `task-breakdown.md` from the run folder |
| `tool-L1-sfi-jira-linked-issue-writer-secrets-manager` | 1 per Feature, no retry | Creates each Work Unit as a Task and links it (Relates) to its Feature |

## Output

- **Type:** `jira_task_upload_status` (schema 2.0). It uses the same envelope as `L0-jira-epic-formatter-and-uploader`: `input_summary`, then everything under `content.items`.
- **Items:**
  - `agent_status` and `failure_reason`
  - `tool_call`, with `calls` and `fatal_features`
  - `jira_space`
  - `issue_counts`
  - `per_feature[]`
  - `created_issues[]`, each with its labels, `feature_key`, `linked_to` and URL
  - `link_failures[]`
  - `failed_issues[]`
  - `dropped_tasks[]`
- **agent_status:** `success`, `partial_success` or `failed`. When it is `failed`, `failure_reason` is one of:
  - `INSUFFICIENT_CONTEXT`
  - `UPSTREAM_REJECTED`
  - `SOURCE_UNAVAILABLE`
  - `TOOL_FATAL_ERROR`

## Composition

```
agents/L0-jira-task-uploader/
└── README.md

prompts/L0-jira-task-uploader/
└── instructions.md
```
