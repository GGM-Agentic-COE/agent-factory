# tool-L0-wireframe-tab-merger

## 1. Summary

A product's wireframes are one HTML file, `wireframes.html`, with one tab per feature. You give this tool the S3 key
of the current file, one feature's whole tab, and the folder to write to. It puts the tab into the file — replacing
the tab with the same feature id, or inserting it in feature-id order — adds or updates the tab's link in the tab
bar, and writes the merged file. Every other byte, including every other feature's tab, is copied unchanged, so a
feature's run never has to retype the rest of the product.

**Key points** (details in [Section 6](#6-nuances)):

- The source file is never modified; the merged file is written to `folder_name/file_name` ([6.1](#61-the-source-is-never-overwritten)).
- The merge refuses rather than guesses: a malformed tab, duplicate ids or a changed neighbour tab writes nothing ([6.2](#62-what-is-refused)).
- The first feature has no source to merge into; it writes the file with `tool-L0-s3-writer` ([6.3](#63-the-first-feature)).

---

## 2. How to use

### 2.1 Calling the tool in aava

*These are sample values. Enter actual values to run tool in AAVA*

```
folder_name = HarvestLink/wf-hl-design-f014-9d21
source_key  = HarvestLink/wf-hl-design-f011-4a7c/wireframes-evaluated.html
tab_html    = <section class="wf-tab" id="F-01.4" aria-label="F-01.4 Producer-attested allergen declarations"> … </section>
tab_label   = F-01.4 · Producer-attested allergen declarations
```

### 2.2 Calling the tool in an agent

`L0-design-ux-wireframe` calls it once per run, from the second feature on. `source_key` is the prototype of record
from the previous feature's wireframe evaluator output; `folder_name` is the run folder.

```
folder_name = <Product>/<workflow_execution_id>
source_key  = <the previous feature's evaluated prototype key>
tab_html    = <this feature's tab>
tab_label   = <feature id> · <feature title>
```

---

## 3. Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `folder_name` | str | ✓ | Folder to write the merged file into: the run folder |
| `file_name` | str |  | Name of the merged file. Default `wireframes.html`; must end in `.html` |
| `source_key` | str | ✓ | Full S3 key of the product prototype to merge into. Never modified |
| `tab_html` | str | ✓ | Exactly one `<section class="wf-tab" id="F-<n>.<n>">…</section>` element |
| `tab_label` | str | ✓ | Tab-bar link text |

---

## 4. Secrets & configuration

| Value | Source | Notes |
|-------|--------|-------|
| `BUCKET_NAME` | Code — class attribute | `SETUP-REQUIRED:` the same bucket as `tool-L0-s3-writer` |
| `AWS_REGION` | Code — class attribute | `SETUP-REQUIRED:` the bucket's region |
| AWS credentials | Pod Identity (IAM role on the pod) | Needs `s3:GetObject` and `s3:PutObject` on the bucket |
| `MAX_FILE_BYTES` | Code — class attribute | 1,000,000; the merged file must stay under it |

---

## 5. Import modules required

| Module | Package | Used for |
|--------|---------|----------|
| `boto3` | `boto3` | S3 get and put |
| `botocore.exceptions` | `botocore` | `ClientError` |
| `pydantic` | `pydantic` | Input schema |
| `crewai.tools` | `crewai` | `BaseTool` base class |
| `re`, `hashlib`, `datetime`, `typing` | stdlib | Parsing, checksum, timestamp, types |

---

## 6. Nuances

### 6.1 The source is never overwritten
The merged file goes to `folder_name/file_name`, normally the current run's folder. The previous run's file stays as
it was, so each run's prototype is reproducible. **Do:** pass the previous feature's *evaluated* prototype as
`source_key`, so the chain always builds on reviewed tabs.

### 6.2 What is refused
Nothing is written when: `tab_html` is not exactly one balanced `wf-tab` section with an `F-<n>.<n>` id
(`INVALID_TAB`, `INVALID_TAB_ID`, `UNBALANCED_SECTION`); the merged file would repeat an id, for example a tab
redefining another feature's screen (`DUPLICATE_IDS`); the source's tabs are out of order (`TAB_ORDER`); or any
other tab's bytes differ after the merge (`OTHER_TAB_CHANGED`). **Do:** treat a refusal as a defect in the tab, not
something to retry.

### 6.3 The first feature
With no product file yet, there is nothing to merge into (`NO_SOURCE`). The first feature's run writes the whole
file, with its one tab, using `tool-L0-s3-writer`.

### 6.4 Order and the tab bar
Tabs and tab-bar links are kept in numeric feature-id order (`F-01.9` before `F-01.10`). A re-run of a feature
replaces its tab in place and updates its link text.

---

## 7. Appendix

### 7.1 API workflow

| Step | API call | Purpose |
|------|----------|---------|
| 1 | `s3:GetObject` on `source_key` | Read the current product prototype |
| 2 | — | Merge the tab, update the tab bar, verify ids, order and unchanged tabs |
| 3 | `s3:PutObject` on `folder_name/file_name` | Write the merged file |

### 7.2 Returns

**Success**
```
{"status": "SUCCESS", "action": "added", "feature_id": "F-01.4", "tabs": ["F-01.1", "F-01.4"],
 "unchanged_tabs": ["F-01.1"], "source_key": "...", "bucket": "...", "key": "HarvestLink/wf-…/wireframes.html",
 "folder": "HarvestLink/wf-…/", "size_bytes": 28065, "sha256": "...", "uploaded_at": "20261203_101500"}
```

**Failure**
```
{"status": "FAILED", "reason": "DUPLICATE_IDS: SCR-01.1-01"}
```

### 7.3 Tests
Offline tests (S3 stubbed) cover: adding a tab reproduces the expected file byte for byte; replacing a tab with
itself changes nothing; a replace touches only its own tab; insertion in numeric feature-id order in tabs and tab
bar; refusal of duplicate ids, non-tabs, two tabs and unbalanced markup; and the end-to-end S3 read, merge and write.
