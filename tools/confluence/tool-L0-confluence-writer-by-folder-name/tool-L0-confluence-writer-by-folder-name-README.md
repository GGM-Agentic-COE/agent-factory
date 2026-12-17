# tool-L0-confluence-writer-by-folder-name

## 1. Summary

You give the tool a page title, Markdown content, a space key and, optionally, a folder name. It creates the page (or replaces the entire content of an existing page with the same title) at the root of the space, or inside the named folder or subfolder.

This is a variant of `tool-L0-confluence-writer` that targets a folder by its **name** instead of its numeric folder ID.

**Key points** (details in [Section 6](#6-nuances)):

- Space key only → page goes to the root of the space, same as `tool-L0-confluence-writer` ([6.3](#63-choosing-where-the-page-goes)).
- Space key + folder name → page goes into that folder, at any depth. The folder name must match exactly and be unique in the space ([6.4](#64-folder-name-must-be-exact-and-unique)).
- A folder that can't be found writes nothing and returns an error ([6.4](#64-folder-name-must-be-exact-and-unique)).
- Same title means overwrite: the existing page's content is fully replaced, and the page is not moved into the folder ([6.2](#62-same-title-means-overwrite)).

---

## 2. How to use

### 2.1 Calling the tool in aava

*These are sample values. Enter actual values to run tool in AAVA*

**`title`**
```
Sprint 42 Summary
```

**`content`**
```
## Summary
- Shipped login redesign
- Fixed 12 bugs
```

**`space_key`**
```
ENG
```

**`folder_name`** (optional — leave empty for the root of the space)
```
Sprint Reports
```

### 2.2 Calling the tool in an agent

```
title       = {{page_title}}
content     = {{page_content_markdown}}
space_key   = {{confluence_space_key}}
folder_name = {{confluence_folder_name}}   # optional; omit or "" for the space root
```

---

## 3. Parameters

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `title` | str | ✓ | Page title. If a page with this title exists in the space, its entire content is replaced. |
| `content` | str | ✓ | Markdown body (or storage-format XHTML). |
| `space_key` | str | ✓ | Space key, e.g. `ENG`. |
| `folder_name` | str | | Exact title of the folder or subfolder to write into. Empty (default) = root of the space. |

All values are trimmed of leading/trailing spaces.

---

## 4. Secrets & configuration

Credentials are read at run time with **AVASecret**, the AAVA platform's built-in secret manager library, which connects to AWS Secrets Manager or Azure Key Vault using the pod's own identity, so no passwords, secret names or regions are set in the tool. The tool calls `AVASecret.getValue("<key>")` for each value below, and AVASecret searches every secret bundle listed in the pod's `AAVA_SECRETS_BUNDLE_NAME` environment variable and returns the first match. Each key below must exist in one of those bundles, and key names must be unique across bundles.

| Value | Description |
|-------|-------------|
| `atlassian_sa_api_key` | Atlassian API token, sent as the HTTP Basic Auth password. Needs the scopes `write:confluence-content`, `read:confluence-content.all` and `read:confluence-space.summary`; the folder lookup uses CQL search, which needs the read scopes. |
| `atlassian_sa_id` | Email of the Atlassian account that owns the token. Sent as the HTTP Basic Auth user name. |
| `atlassian_sa_confluence_base_url` | Address the REST paths are appended to, e.g. `https://api.atlassian.com/ex/confluence/<cloudId>/wiki` for scoped API tokens. A trailing `/` is removed. |

The keys are not checked for presence. If one is empty, the call fails later at the Confluence request.

Before deploying, review every value tagged `SETUP-REQUIRED:` in `tool-L0-confluence-writer-by-folder-name.py`.

---

## 5. Import modules required

Same as `tool-L0-confluence-writer`: `os`, `re`, `typing` (stdlib), `requests`, `pydantic`, `crewai`, and `AVASecret` (AAVA platform, built into the platform image) for reading secrets with `AVASecret.getValue()`.

---

## 6. Nuances

### 6.1 Content is Markdown, converted automatically
Identical to `tool-L0-confluence-writer` §6.1: headings, paragraphs, lists (one nesting level), pipe tables, fenced code (as Confluence code macros), horizontal rules, links, bold, italic and inline code. Content starting with a storage-format tag is passed through unchanged.

### 6.2 Same title means overwrite
The tool searches the space for a page with exactly that title. If one exists, its entire body is replaced with the new content and saved as the next version, **in the page's current location**. The old content is not kept in the new version, but it stays in the page history and can be restored from there. The page is not moved into `folder_name`; the response adds a note saying so. **Do:** pass the full page content you want, not just an addition, and use a unique title when you want a new page.

### 6.3 Choosing where the page goes

| `space_key` | `folder_name` | Result |
|-------------|---------------|--------|
| `ENG` | *(empty)* | Root of space `ENG` |
| `ENG` | `Sprint Reports` | Inside the folder titled `Sprint Reports` in `ENG`, wherever it sits (top-level folder or nested subfolder) |

### 6.4 Folder name must be exact and unique
The folder is found with a CQL search: `space = "<space_key>" and type = folder and title = "<folder_name>"`. Only results whose title matches exactly (including case) are kept.

- **No match:** returns `Error writing to Confluence page: No folder titled … found …`. Nothing is written.
- **More than one match** (e.g. two subfolders both called `Archive` under different parents): returns an error listing the folder IDs. Nothing is written. Rename one folder, or use `tool-L0-confluence-writer` with `SPACEKEY/folderID`.
- Only Confluence **folders** are matched, not parent pages.
- Confluence search indexing can lag a few seconds behind; a folder created moments ago may not be found yet.

### 6.5 A failed folder move is reported
A new page is created at the space root and then moved into the folder. If the move fails, the page stays at the root and the response ends with a `WARNING:` line explaining why. (In `tool-L0-confluence-writer` this warning is built but not returned.)

### 6.6 Parallel writes to the same page can conflict
Each overwrite reads the current version and saves version + 1. Two concurrent writes to the same title can collide with HTTP 409, and if both succeed the later one replaces the earlier one. **Do:** run writes to the same page one after another.

---

## 7. Appendix

### 7.1 API workflow

| Step | API call | When |
|------|----------|------|
| 1 | `secretsmanager:GetSecretValue` | Once, at module load |
| 2 | `GET {base_url}/rest/api/content/search?cql=space="…" and type=folder and title="…"` | Only if `folder_name` is given |
| 3 | `GET {base_url}/rest/api/content?spaceKey=…&title=…&type=page&expand=version` | Always |
| 4a | `PUT {base_url}/rest/api/content/{page_id}` | Page exists → replace its content |
| 4b | `POST {base_url}/rest/api/content` | Page does not exist → create at space root |
| 5 | `PUT {base_url}/rest/api/content/{new_id}/move/append/{folder_id}` | New page + folder given |

### 7.2 Returns

**Created**
```
Page created successfully.
confluence_page_id: <id>
space_key: <key>
folder_name: <name>        (only with a folder)
folder_id: <id>            (only with a folder)

Page Title: <title>
Version: 1
Link: <url>
```

**Overwritten**
```
Existing page content replaced.
confluence_page_id: <id>
space_key: <key>
folder_name: <name>        (only with a folder)
folder_id: <id>            (only with a folder)

Page Title: <title>
Version: <n>
Link: <url>
Note: the existing page was overwritten in its current location; it was not moved into the folder.   (only with a folder)
```

**Errors**

| Error | Cause | Fix |
|-------|-------|-----|
| `… both title and space_key are required.` | Empty input | Pass both |
| `… No folder titled '<name>' found in space '<key>' …` | Typo, wrong case, wrong space, not a folder, no view permission, or search not yet indexed | Check the folder title and space |
| `… N folders titled '<name>' found …` | Folder title not unique in the space | Rename a folder or use the ID-based writer |
| `… 401 …` / `… 403 …` | Token rejected / missing scope or permission | See the hint in the message |
| `WARNING: … could not be moved into folder …` | Page created but move failed | Move the page manually; check permissions |

### 7.3 Known limitations

- Folder lookup is by exact, unique title; no path syntax like `Parent/Child`.
- Parent **pages** cannot be used as the target, only folders.
- An existing page with the same title is overwritten in place, not moved.
- No retry on transient errors.
