# L0-jira-task-uploader

## Purpose

Uploads the approved task breakdown to Jira. It runs after the tasks decomposer and its evaluator. Every task becomes a Jira Task under its Feature, linked (Relates) to the source Epic. It only uploads: it never changes, splits or re-estimates tasks.

## What does it do?

1. Takes the run folder, `workflow_execution_id` and verdict from the upstream output. If the evaluator rejected the breakdown, it stops without uploading.
2. Reads `tasks.json` and `task-breakdown.md` from the run folder with `tool-L0-s3-files-reader`, so the evaluator's fixes are what gets uploaded.
3. Drops tasks with missing fields, a Feature or Epic that isn't a Jira key, or a duplicate `task_id`, and logs each one.
4. Builds one payload with `SourceIssueId` set once to the Epic's key. Each issue gets the summary `<task_id>: <title>`, the labels `[task_id, task_type]`, `parentKey` set to its own Feature's key, and a `{"full description": …}` built from the task's detail section.
5. Calls the Jira writer once, with no retry, and reports what was created, failed or left unlinked. URLs are always built as `<base_url>/browse/<key>`, because the tool returns keys only.

## Inputs

| Input | Placeholder | Required | Description |
|-------|-------------|----------|-------------|
| Upstream output | none (passed by the workflow) | ✓ | The evaluator's (or generator's) AgentOutput; gives the S3 run folder and `workflow_execution_id`. Tasks typed directly into the request are not accepted. |

Everything else is derived. The project key comes from the Epic key, else from the request text, else `AS`. The base URL is fixed at `https://schreiberfoods.atlassian.net`; only a site URL in the request text replaces it.

## Tools

| AAVA tool | Calls | Purpose |
|-----------|-------|---------|
| `tool-L0-s3-files-reader` | 1 (retry 1) | Reads `tasks.json` and `task-breakdown.md` from the run folder |
| `tool-L1-sfi-jira-linked-issue-writer-secrets-manager` | exactly 1, no retry | Creates each Task under its Feature and links it to the Epic |

## Output

- **Type:** `jira_task_upload_status`, same envelope as `L0-jira-epic-formatter-and-uploader` (`input_summary`, then everything under `content.items`)
- **Items:** `agent_status`, `failure_reason`, `tool_call`, `jira_space`, `issue_counts`, `created_issues[]` (with labels, Feature parent, Epic link and URL), `link_failures[]`, `failed_issues[]`, `dropped_tasks[]`
- **agent_status:** `success`, `partial_success` or `failed`, with `failure_reason` `INSUFFICIENT_CONTEXT`, `UPSTREAM_REJECTED`, `SOURCE_UNAVAILABLE` or `TOOL_FATAL_ERROR`

## Composition

```
agents/L0-jira-task-uploader/
└── README.md

prompts/L0-jira-task-uploader/
└── instructions.md
```
