# L0-jira-task-uploader

## Purpose

Uploads the approved task breakdown to Jira. It runs after the task generator and its evaluator. Every task becomes a Jira Task under the Epic, linked (Relates) to its Feature. It only uploads: it never changes, splits or re-estimates tasks.

## What does it do?

1. Takes the run folder, `workflow_execution_id` and verdict from the upstream output. If the evaluator rejected the breakdown, it stops without uploading.
2. Reads `tasks.json` and `task-breakdown.md` from the run folder with `tool-L0-s3-files-reader`, so the evaluator's fixes are what gets uploaded.
3. Drops tasks with missing fields, a Feature or Epic that isn't a Jira key, or a duplicate `task_id`, and logs each one.
4. Builds one payload. Each issue gets the summary `<task_id>: <title>`, the label `[task_type]` and `SourceIssueId` set to the Feature's key. It also gets `parentKey` set to the Epic's key, and a `{"full description": …}` built from the task's detail section.
5. Calls the Jira writer once, with no retry, and reports what was created, failed or left unlinked, with URLs.

## Inputs

| Input | Placeholder | Required | Description |
|-------|-------------|----------|-------------|
| Upstream output | none (passed by the workflow) | ✓ | The evaluator's (or generator's) AgentOutput; gives the S3 run folder and `workflow_execution_id`. Tasks typed directly into the request are not accepted. |

Everything else is derived. The project key comes from the Epic key, else from the request text, else `AS`. The base URL comes from the request text, else `https://schreiberfoods.atlassian.net`.

## Tools

| AAVA tool | Calls | Purpose |
|-----------|-------|---------|
| `tool-L0-s3-files-reader` | 1 (retry 1) | Reads `tasks.json` and `task-breakdown.md` from the run folder |
| `tool-L1-sfi-jira-linked-issue-writer-secrets-manager` | exactly 1, no retry | Creates the Tasks and links each to its Feature |

## Output

- **Type:** `jira_task_upload_status`
- **Content:** `tool_call`, `jira_space`, `totals`, `created_issues[]` (with URLs), `link_failures[]`, `failed_issues[]`, `dropped_tasks[]`
- **Status:** `success`, `partial success` or `failed` (`INSUFFICIENT_CONTEXT`, `UPSTREAM_REJECTED`, fatal tool error)

## Composition

```
agents/L0-jira-task-uploader/
└── README.md

prompts/L0-jira-task-uploader/
└── instructions.md
```
