# tool-L0-wireframe-tab-merger

## 1. Summary

A product's wireframes are one HTML file, `wireframes.html`, with one tab per feature. This tool owns that file, so
no agent ever reads or writes its page head, stylesheet or chrome. AAVA's system guardrail blocks HTML and CSS in
tool output ("Potential xss", or a silent security block), so an agent that read the page through a reader would be
stopped. The agents send only one feature's tab (HTML into the tool) and get back JSON.

It does three things:

| Call | What happens |
|------|--------------|
| `merge`, empty `source_key` | **Creates** the file for the first feature: the built-in page frame, the design system stylesheet it fetches from GitHub itself, and the tab |
| `merge`, with `source_key` | Puts a later feature's tab in, replacing the tab with the same feature id or inserting it in feature-id order, and updates the tab bar. Every other byte is copied unchanged |
| `read` | For the evaluator: one tab's markup, the summary text and the page checks (stylesheet, other tabs, frame) as JSON. Never the head, the stylesheet or the chrome |

**Key points** (details in [Section 6](#6-nuances)):

- The source file is never modified; the result is written to `folder_name/file_name` ([6.1](#61-the-source-is-never-overwritten)).
- The merge refuses rather than guesses: a malformed or unsafe tab, duplicate ids or a changed neighbour tab writes nothing ([6.2](#62-what-is-refused)).
- The stylesheet lives outside the folder the agents read, and only this tool fetches it ([6.3](#63-the-design-system-stylesheet)).

---

## 2. How to use

### 2.1 Calling the tool in aava

*These are sample values. Enter actual values to run tool in AAVA*

Create (first feature):
```
action               = merge
folder_name          = HarvestLink/wf-hl-design-f011-4a7c
source_key           =
tab_html             = <section class="wf-tab" id="F-01.1" aria-label="F-01.1 Facilitation-only role attestation"> … </section>
tab_label            = F-01.1 · Facilitation-only role attestation
product              = HarvestLink
language             = en-GB
design_system_repo   = GGM-Agentic-COE/agentic-sdlc-knowledge-bases
design_system_branch = architecture-kb
design_system_folder = 3. design-and-architecture/design-system/generic
design_system_name   = Generic Design System
design_system_version= 1.0
```

Merge (later features):
```
action      = merge
folder_name = HarvestLink/wf-hl-design-f014-9d21
source_key  = HarvestLink/wf-hl-design-f011-4a7c/wireframes-evaluated.html
tab_html    = <section class="wf-tab" id="F-01.4" …> … </section>
tab_label   = F-01.4 · Producer-attested allergen declarations
```

Read (evaluator):
```
action               = read
source_key           = HarvestLink/wf-hl-design-f014-9d21/wireframes.html
feature_id           = F-01.4
before_key           = HarvestLink/wf-hl-design-f011-4a7c/wireframes-evaluated.html
summary_key          = HarvestLink/wf-hl-design-f014-9d21/wireframes-F-01.4.md
design_system_repo   = GGM-Agentic-COE/agentic-sdlc-knowledge-bases
design_system_branch = architecture-kb
design_system_folder = 3. design-and-architecture/design-system/generic
```

### 2.2 Calling the tool in an agent

- `L0-design-ux-wireframe`: one `merge` call per run. The first feature passes an empty `source_key` plus the product,
  language and design system values; later features pass the prototype of record from the previous feature's
  wireframe evaluator output.
- `L0-design-ux-wireframe-evaluator`: one `read` call for the generator's files, then one `merge` call (file name
  `wireframes-evaluated.html`) only when it corrected the tab.

---

## 3. Parameters

| Parameter | Type | Used by | Description |
|-----------|------|---------|-------------|
| `action` | str | all | `merge` (default) or `read` |
| `folder_name` | str | merge | Folder to write into: the run folder |
| `file_name` | str | merge | Default `wireframes.html`; must end in `.html` |
| `source_key` | str | merge, read | Prototype to merge into (empty: create) or to read. Never modified |
| `tab_html` | str | merge | Exactly one `<section class="wf-tab" id="F-<n>.<n>">…</section>` element |
| `tab_label` | str | merge | Tab-bar link text |
| `product`, `language` | str | create | Page title and tab bar; `language` defaults to `en` |
| `design_system_repo`, `_branch`, `_folder` | str | create, read | Where the design system is; the stylesheet is at `<parent>/stylesheets/<name>/design-system.css` |
| `design_system_name`, `_version` | str | create | For the tab bar and the stylesheet marker; default from the stylesheet header |
| `feature_id` | str | read | The tab to return |
| `before_key` | str | read | The file the tab was merged into, for the other-tabs and frame checks |
| `summary_key` | str | read | The summary `.md`, returned as text |

---

## 4. Secrets & configuration

| Value | Source | Notes |
|-------|--------|-------|
| `BUCKET_NAME` | Code — class attribute | `SETUP-REQUIRED:` the same bucket as `tool-L0-s3-writer` |
| `AWS_REGION` | Code — class attribute | `SETUP-REQUIRED:` the bucket's and the secret's region |
| `GITHUB_SECRET_NAME` | Code — class attribute | `SETUP-REQUIRED:` the GitHub App secret `tool-L0-github-reader-using-app` uses (`app_id` or `client_id`, `private_key`) |
| AWS credentials | Pod Identity (IAM role on the pod) | `s3:GetObject`, `s3:PutObject`, `secretsmanager:GetSecretValue` |
| GitHub access | The GitHub App installation | The App must be installed on the design system repository |
| `MAX_FILE_BYTES` | Code — class attribute | 1,000,000 |

---

## 5. Import modules required

| Module | Package | Used for |
|--------|---------|----------|
| `boto3` | `boto3` | S3 and Secrets Manager |
| `botocore.exceptions` | `botocore` | `ClientError` |
| `jwt` | `PyJWT[crypto]` | GitHub App JWT (imported only when the stylesheet is fetched) |
| `requests` | `requests` | GitHub API (imported only when the stylesheet is fetched) |
| `pydantic` | `pydantic` | Input schema |
| `crewai.tools` | `crewai` | `BaseTool` base class |
| `re`, `html`, `json`, `time`, `hashlib`, `datetime`, `typing`, `urllib.parse` | stdlib | Parsing, escaping, checksum, timestamp |

---

## 6. Nuances

### 6.1 The source is never overwritten
The result goes to `folder_name/file_name`, normally the current run's folder. The previous run's file stays as it
was, so each run's prototype is reproducible. **Do:** pass the previous feature's *evaluated* prototype as
`source_key`, so the chain always builds on reviewed tabs.

### 6.2 What is refused
Nothing is written when: `tab_html` is not exactly one balanced `wf-tab` section with an `F-<n>.<n>` id
(`INVALID_TAB`, `INVALID_TAB_ID`, `UNBALANCED_SECTION`); it holds a script, style, link, meta, iframe, object, embed,
event handler or `javascript:` URL (`INVALID_TAB`); the result would repeat an id (`DUPLICATE_IDS`); the source's
tabs are out of order (`TAB_ORDER`); or any other tab's bytes differ after the merge (`OTHER_TAB_CHANGED`). **Do:**
treat a refusal as a defect in the tab, not something to retry.

### 6.3 The design system stylesheet
Agents read the design system folder (for example `design-system/generic`) with a recursive folder reader, so the
stylesheet is kept outside it, at `design-system/stylesheets/generic/design-system.css`, and only this tool fetches
it. On create it is placed between two marker comments, without its header comment; on read it is compared with the
copy in the file (`stylesheet_matches_design_system`).

### 6.4 Order and the tab bar
Tabs and tab-bar links are kept in numeric feature-id order (`F-01.9` before `F-01.10`). A re-run of a feature
replaces its tab in place and updates its link text.

---

## 7. Appendix

### 7.1 API workflow

| Call | Steps |
|------|-------|
| create | Secrets Manager → GitHub App JWT → installation token → `GET /repos/{owner}/{repo}/contents/<stylesheet>` → build the page → `s3:PutObject` |
| merge | `s3:GetObject` source → merge, verify ids, order and unchanged tabs → `s3:PutObject` |
| read | `s3:GetObject` source (and before, summary) → optional stylesheet fetch → JSON report |

### 7.2 Returns

**Create / merge**
```
{"status": "SUCCESS", "action": "created" | "added" | "replaced", "feature_id": "F-01.4", "tabs": ["F-01.1", "F-01.4"],
 "unchanged_tabs": ["F-01.1"], "source_key": "...", "bucket": "...", "key": "HarvestLink/wf-…/wireframes.html",
 "folder": "HarvestLink/wf-…/", "size_bytes": 29324, "sha256": "...", "uploaded_at": "20261208_101500"}
```

**Read**
```
{"status": "SUCCESS", "action": "read", "tabs": ["F-01.1", "F-01.4"], "tab_labels": {...}, "product": "HarvestLink",
 "language": "en-GB", "design_system": {"name": "Generic Design System", "version": "1.0"}, "duplicate_ids": [],
 "tab_order_ok": true, "tab_bar_matches_tabs": true, "frame_matches_built_in": true, "feature_id": "F-01.4",
 "tab_found": true, "tab_html": "<section class=\"wf-tab\" id=\"F-01.4\" …>…</section>",
 "stylesheet_matches_design_system": true, "other_tabs_unchanged": ["F-01.1"], "other_tabs_changed_or_missing": [],
 "frame_unchanged": true, "summary_md": "# HarvestLink Wireframes: F-01.4 …"}
```

**Failure**
```
{"status": "FAILED", "reason": "DUPLICATE_IDS: SCR-01.1-01"}
```

### 7.3 Tests
24 offline tests (S3 and GitHub stubbed): the built-in chrome equals the retired shell template's; creating from the
F-01.1 tab and merging the F-01.4 tab reproduce the HarvestLink example prototypes; read reports tabs, labels,
product, language and design system, returns only the tab, and contains no head, style, meta, chrome or stylesheet;
an altered stylesheet, a changed other tab and changed chrome are detected; tabs with an event handler, two tabs or
a duplicate id are refused; insertion in feature-id order; and the tool-level create, merge and read, including
missing stylesheet, missing source and missing product.
