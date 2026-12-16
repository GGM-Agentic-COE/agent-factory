# Agent Factory - Ascendion

Repository for the AAVA agentic SDLC: agent specs, prompts, evaluation criteria, standards and templates (`greenfield-sdlc/agents/`), SDLC workflows (`greenfield-sdlc/workflows/`), and integration tools (`tools/`).

## Layout

```text
.
├── greenfield-sdlc/
│   ├── agents/                # 43 agents, one folder each (spec.yaml, README.md, prompt/, evaluation/, standards/, templates/, ...)
│   ├── workflows/             # L1-WF-greenfield-idea-to-pr.yaml (end-to-end SDLC workflow) + L0-WF-* sub-workflows
│   ├── agent-quality-gates/   # gr-L1-* quality-gate guardrails
│   ├── greenfield-sdlc-kbs/   # shared domain- and use-case-specific knowledge bases
│   ├── example-artifacts/     # example use-case artifacts
│   └── prompts/               # [ARCHIVED] prompts only; live prompts are in each agent's prompt/ folder
├── tools/                     # 24 Python integration tools (azure blob, confluence, github, jira, s3)
├── guardrails/                # gr-L1/L2/L3 guardrails
├── skills/                    # authoring skills and standards
├── presentations/             # catalog and SDLC HTML presentations
└── [ARCHIVED]/                # old agents, prompts and knowledge bases
```

## `greenfield-sdlc/agents/`

Most agents come in generator + `-evaluator` pairs: the generator produces an artifact, and the evaluator checks, fixes recoverable gaps, and approves or rejects it. Three standalone agents (`L0-jira-epic-uploader`, `L0-jira-task-uploader`, `L0-testing-case-xray-publisher`) push approved artifacts to Jira and Xray.

Each agent folder follows the same structure. A subfolder exists only when the agent has that kind of file.

- `agents/<name>/` — `spec.yaml` and `README.md` only
- `agents/<name>/prompt/instructions.md` — System prompt for the agent
- `agents/<name>-evaluator/evaluation/evaluation.md` — Evaluation criteria (evaluation rubrics live in the evaluator's folder)
- `agents/<name>/standards/` — Best-practice and standards knowledge bases
- `agents/<name>/templates/` — Document templates the agent fills
- `agents/<name>/schemas/`, `examples/`, `golden/` — Output schemas, worked examples and golden test sets, where present
- `workflows/L1-WF-greenfield-idea-to-pr.yaml` — End-to-end SDLC workflow with quality gates and human approvals

| Phase | Agents (`greenfield-sdlc/agents/`) |
| --- | --- |
| Vision | `L0-idea-intake` (+ `-evaluator`), `L0-regulatory-feasibility-checker` (+ `-evaluator`), `L0-vision-statement-generator` (+ `-evaluator`) |
| Requirements | `L0-requirements-elicitor` (+ `-evaluator`), `L0-nfr-classifier` (+ `-evaluator`), `L0-prd-composer` (+ `-evaluator`) |
| Planning | `L0-impact-assessor` (+ `-evaluator`), `L0-backlog-prioritizer` (+ `-evaluator`), `L0-feature-cycle-mapper` (+ `-evaluator`) |
| Inception | `L0-epics-generator` (+ `-evaluator`), `L0-feature-decomposer` (+ `-evaluator`), `L0-tasks-decomposer` (+ `-evaluator`), `L0-jira-epic-uploader`, `L0-jira-task-uploader` |
| Design & UX | `L0-binding-principles-generator` (+ `-evaluator`), `L0-target-architecture-generator` (+ `-evaluator`), `L0-solution-architecture-generator` (+ `-evaluator`), `L0-user-journey-mapper` (+ `-evaluator`), `L0-ux-wireframe` (+ `-evaluator`) |
| Testing | `L0-test-strategy-generator` (+ `-evaluator`), `L0-test-scenario-writer` (+ `-evaluator`), `L0-test-case-writer` (+ `-evaluator`), `L0-testing-case-xray-publisher` |

## `tools/`

24 CrewAI `BaseTool` Python tools across Azure Blob Storage, Confluence, GitHub, Jira/Xray, and Amazon S3. Each tool folder contains `<tool>.py`, `<tool>-spec.yaml`, and `<tool>-README.md`. GitHub tools are grouped under `github/using-app/` and `github/using-PAT/`.


| Platform | Tool | Purpose |
| --- | --- | --- |
| Azure Blob | `tool-L0-azure-blob-reader` | Read all files under a folder prefix |
| | `tool-L0-azure-blob-files-reader` | Read specific named files under a folder prefix |
| | `tool-L0-azure-blob-writer` | Write a text file to a folder prefix |
| Confluence | `tool-L0-confluence-reader` | Read a page by numeric ID as Markdown |
| | `tool-L0-confluence-reader-using-page-title` | Read a page by space key and exact title |
| | `tool-L0-confluence-writer` | Create or append to a page from Markdown |
| | `tool-L0-confluence-writer-by-folder-name` | Create or append to a page inside a folder |
| | `tool-L0-confluence-attach-from-s3` | Attach an S3 file to a page and link it at the top |
| GitHub | `tool-L0-github-reader-using-app` | Read files in a branch folder via GitHub App |
| | `tool-L0-github-writer-using-app` | Create/reuse a branch and commit files via GitHub App |
| | `tool-L0-github-pr-creator` | Open a pull request via GitHub App |
| | `tool-L0-github-reader-using-PAT` | Read files in a branch folder via Personal Access Token |
| | `tool-L0-github-writer-using-PAT` | Create/reuse a branch and commit files via Personal Access Token |
| Jira & Xray | `tool-L0-jira-reader` | Fetch issues and nested child items |
| | `tool-L0-jira-linked-issue-reader` | Fetch issues, child trees, custom fields, and linked issues |
| | `tool-L0-jira-writer` | Create issues with logical ID links |
| | `tool-L0-jira-linked-issue-writer` | Create issues and link them to a source issue |
| | `tool-L0-jira-epics-uploader` | Batch upload Epics, Stories, and custom fields |
| | `tool-L0-xray-reader` | Fetch Jira issues with Xray test data |
| | `tool-L0-xray-writer` | Batch create Manual/Cucumber tests in Xray Cloud and link to Jira |
| S3 | `tool-L0-s3-reader` | Read all files under a folder prefix |
| | `tool-L0-s3-files-reader` | Read specific named files under a folder prefix |
| | `tool-L0-s3-writer` | Write a UTF-8 file to a folder prefix |
| | `tool-L0-wireframe-tab-merger` | Merge one feature's tab into a product's tabbed wireframes.html |
