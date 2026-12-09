# tool-L0-confluence-reader-using-page-title

## 1. Summary

You give the tool a Confluence space key and the exact title of a page in that space. It looks the page up through the Confluence REST API, converts the body from Confluence storage format (XHTML) to Markdown, and returns the page title as a `#` heading followed by the Markdown body.

This is a variant of `tool-L0-confluence-reader` that finds the page by its **title** instead of numeric page ID. The tool is **read-only**.

**Key points** (details in [Section 6](#6-nuances)):

- The title must match exactly (Confluence title lookup is not a fuzzy search) ([6.1](#61-exact-title-match)).
- Output is always Markdown, with the same conversion rules as `tool-L0-confluence-reader` ([6.2](#62-markdown-conversion)).
- Long pages are cut at 80,000 characters ([6.3](#63-long-pages-are-truncated)).
- The Confluence site and credentials come from the secret, so you pass only the space key and title.

---

## 2. How to use

### 2.1 Calling the tool in aava

*These are sample values. Enter actual values to run tool in AAVA*

**`space_key`**
```
ENG
```

**`page_title`**
```
Release Notes 2.0
```

### 2.2 Calling the tool in an agent

```
space_key  = {{confluence_space_key}}
page_title = {{confluence_page_title}}
```

---

## 3. Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `space_key` | str | ✓ | Key of the space that holds the page, e.g. `ENG`. It is the segment after `/spaces/` in a page URL. Leading/trailing spaces are trimmed. |
| `page_title` | str | ✓ | Exact title of the page. Leading/trailing spaces are trimmed. |

---

## 4. Secrets & configuration

| Value | Source | Notes |
|-------|--------|-------|
| API token | AWS Secrets Manager — key `api_key` | Sent as the HTTP Basic Auth password. |
| Account email | AWS Secrets Manager — key `id` | Sent as the HTTP Basic Auth user name. |
| Confluence base URL | AWS Secrets Manager — key `confluence_base_url` | e.g. `https://<your-domain>.atlassian.net/wiki`. A trailing `/` is removed. |
| `SECRET_NAME` | Code — `AWSSecretReaderPodIdentity` | `SETUP-REQUIRED:` replace the placeholder with your secret name. |
| Secrets Manager region | Code — `AWSSecretReaderPodIdentity._run` | `SETUP-REQUIRED:` defaults to `us-east-1`. |
| `max_chars` | Code — `ConfluencePageByTitleReader` | Defaults to `80_000`. |

Before deploying, review every value tagged `SETUP-REQUIRED:` in `tool-L0-confluence-reader-using-page-title.py`.

---

## 5. Import modules required

Same as `tool-L0-confluence-reader`: `re`, `json`, `html.parser`, `typing` (stdlib), `requests`, `boto3`, `botocore`, `pydantic`, `crewai`.

---

## 6. Nuances

### 6.1 Exact title match
The tool calls `GET /rest/api/content?spaceKey=<space_key>&title=<page_title>&type=page&status=current`. Confluence matches the title exactly, so a partial title, a typo or a different space returns "no page titled … found". Only current pages (not blog posts, drafts or archived pages) are searched. If more than one page matches, the tool returns an error listing their IDs rather than guessing.

### 6.2 Markdown conversion
Identical to `tool-L0-confluence-reader` §6.2: headings, paragraphs, lists, tables, links, bold/italic/inline code and `<pre>` blocks are converted; code-macro bodies, internal link text, images and macro parameters other than `title` are dropped.

### 6.3 Long pages are truncated
Markdown longer than 80,000 characters is cut and ends with `_[Truncated.]_`.

---

## 7. Appendix

### 7.1 API workflow

| Step | API call | Purpose |
|------|----------|---------|
| 1 | `secretsmanager:GetSecretValue` (once, at module load) | Read token, email, base URL |
| 2 | `GET {base_url}/rest/api/content?spaceKey=…&title=…&type=page&status=current&expand=body.storage` | Find the page and fetch its storage-format body |
| 3 | Local conversion | Convert XHTML to Markdown |

### 7.2 Returns

**Success**
```
# <page title>
 
 <page body as Markdown>
```

**Empty page**
```
# <page title>

_(Page <page_id> in space <space_key> has an empty body.)_
```

**Errors**

| Error | Cause | Fix |
|-------|-------|-----|
| `… both space_key and page_title are required.` | An input was empty | Pass both values |
| `… no page titled '<title>' found in space '<key>' …` | Title does not match exactly, wrong space key, or the account cannot view the page | Check title spelling/case, space key and permissions |
| `… N pages titled '<title>' found in space '<key>' (ids: …)` | Ambiguous match | Use `tool-L0-confluence-reader` with one of the listed IDs |
| `… 401 Client Error` | Token rejected | Check `api_key` and `id` in the secret |
| `… 403 Client Error` | No view permission on the space | Grant the account access |
| `Error converting page to Markdown: …` | Body could not be parsed | Read the page in Confluence directly |
| `RuntimeError: …` at load | Secret missing, wrong region, or missing keys | Check `SECRET_NAME`, region and secret keys |

### 7.3 Known limitations

- Read-only; cannot create, edit or delete pages.
- One page per call; no child pages, comments, attachments or history.
- Exact title match only; no fuzzy or partial search.
- No retry on transient errors (one attempt per call).
