# tool-L0-confluence-attach-from-s3

## 1. Summary

Attaches a file stored in S3 to an existing Confluence page and puts one link to it at the top of the page. The agent
passes only the S3 key, the page title and the space. The tool copies the file itself, so the agent never handles its
content. That matters for HTML: the system guardrail blocks HTML in an agent's tool calls and replies, so a prototype
can't be sent through `tool-L0-confluence-writer`.

`L0-ux-wireframe-evaluator` uses it to attach the product prototype (`wireframes.html`) to the wireframes summary
page it has just published.

**Key points:**

- The page must already exist. The tool never creates a page; publish it with `tool-L0-confluence-writer` first.
- A file already attached under the same name gets a new version, so each run updates the same attachment.
- The link line is added once. Later runs find it and don't add another.
- Confluence Cloud downloads an attached HTML file rather than showing it in the page. Open the downloaded file in a
  browser to use the prototype's tabs and links.

---

## 2. How to use

### 2.1 Calling the tool in AAVA

*These are sample values. Enter actual values to run the tool in AAVA.*

```
s3_key     = HarvestLink/wf-3f9a6c2e-7b41-4d58-9e0a-1c5d8b2f6a47/wireframes.html
title      = HarvestLink-wireframes-F-01.1
space_key  = AAVAKB
file_name  = wireframes.html
link_label = Clickable prototype
```

### 2.2 Calling the tool in an agent

`L0-ux-wireframe-evaluator` calls it once per run, after the summary's last chunk is published. `s3_key` is the
prototype of record: `wireframes-evaluated.html` when the evaluator merged a corrected tab, otherwise the wireframe
agent's `wireframes.html`.

---

## 3. Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `s3_key` | str | ✓ | Full S3 key of the file to attach |
| `title` | str | ✓ | Exact title of the existing page |
| `space_key` | str | ✓ | A space key, a folder id or `SPACEKEY/folderId`, as for `tool-L0-confluence-writer` |
| `file_name` | str | | The attachment's name on the page. Empty → the S3 key's file name |
| `link_label` | str | | Label of the link line at the top of the page. Default `Clickable prototype`; empty → no link line |

---

## 4. Returns

Success:

```json
{ "status": "SUCCESS", "page_id": "766017537", "title": "HarvestLink-wireframes-F-01.1", "space_key": "AAVAKB",
  "file_name": "wireframes.html", "attachment_id": "att766020001", "attachment_version": 1, "action": "created",
  "link_added": true, "download_path": "/download/attachments/766017537/wireframes.html", "s3_key": "HarvestLink/…/wireframes.html",
  "size_bytes": 48211, "sha256": "…" }
```

Failure: `{ "status": "FAILED", "reason": "PAGE_NOT_FOUND: no page titled '…' in space AAVAKB" }`. Each reason starts
with one of `NO_S3_KEY`, `NO_TITLE`, `NO_SPACE_KEY`, `INVALID_FILE_NAME`, `S3_READ_FAILED`, `FILE_TOO_LARGE`,
`PAGE_NOT_FOUND`, `CONFLUENCE_ERROR` or `UNEXPECTED`.

---

## 5. Setup

Fill in each `SETUP-REQUIRED` line in the code:

- `SECRET_NAME`: the same secret `tool-L0-confluence-writer` uses, holding `api_key`, `id` and `confluence_base_url`.
- `BUCKET_NAME` and `AWS_REGION`: the bucket the wireframe agents write to.

The Confluence token needs `write:confluence-file` as well as the writer's scopes. The pod's role needs `s3:GetObject`
on the bucket.
