# tool-L0-jira-linked-issue-reader

## 1. Summary

You give the tool a Jira issue key (or a list of keys). It fetches the full issue fields for each key, recursively walks all child work items up to a configurable depth, and returns a clean JSON tree per issue containing the `issueType`, title, status, description (converted from ADF to plain text), labels, assignee, due date, reporter, populated **custom fields**, **linked issues** (blocks, is blocked by, relates to, clones, etc.), and the full nested child hierarchy. It makes no writes to Jira.

**Key points** (details in Section 6):

- A single key returns a JSON object; multiple keys return a JSON array (6.1).
- `linked_issues` lists every inward and outward issue link with its `link_type`, `direction`, `issue_id`, `title` and `status`. No extra API calls are made — links come from the `issuelinks` field returned by `fields: *all` (6.2).
- Only the issue you ask for gets its `linked_issues`; child nodes return `[]`, and linked issues are never followed. An epic key returns the epic, the epic's links and its features (without the features' links); a feature key returns the feature and its linked tasks/tests, but not issues linked only to those tests (6.2).
- Children are found via a JQL `parent = "KEY"` query, not from the parent's `subtasks` field, so sub-tasks and next-gen children are both captured (6.3).
- Circular references are avoided by a per-root visited set; a key already in the set is returned as a leaf (6.4).
- ADF descriptions are converted to plain text covering paragraphs, headings, bullet lists, ordered lists and hard breaks; other node types are flattened by concatenating child text (6.5).
- The payload must be passed as `inputJSON` itself; a nested `{"inputJSON": {...}}` wrapper is not coerced (6.6).

---

## 2. How to use

### 2.1 Calling the tool in AAVA

_These are sample values. Enter actual values to run the tool in AAVA._

**Single issue — inputJSON**

```json
{ "key": "PROJ-101" }
```

**Multiple issues — inputJSON**

```json
{ "keys": ["PROJ-101", "PROJ-202"] }
```

**With optional overrides — inputJSON**

```json
{
  "key": "PROJ-101",
  "maxDepth": 3,
  "includeChildren": true,
  "baseUrl": "https://<your-domain>.atlassian.net",
  "userEmail": "odominguez@example.org"
}
```

`baseUrl`, `userEmail`, and `apiToken` can be omitted; the values from AVASecret (AWS Secrets Manager or Azure Key Vault) are used by default. `maxDepth` defaults to 5 and `includeChildren` defaults to `true`.

### 2.2 Calling the tool in an agent

`key` or `keys` changes on every call and is usually a Jira key the agent has resolved from prior context. The Jira site and credentials come from AVASecret (AWS Secrets Manager or Azure Key Vault).

```
inputJSON = {
  "key": "{{feature_key}}"
}
```

or for a batch:

```
inputJSON = {
  "keys": {{list_of_feature_keys}},
  "maxDepth": 2
}
```

---

## 3. Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `inputJSON` | Dict[str, Any] | ✓ | Request payload with the keys below. A bare string key, comma-separated string, JSON string, or list is coerced to a dict automatically. |
| `inputJSON.key` | str | ✓\* | Single Jira issue key to fetch, e.g. `PROJ-101`. \*Required unless `keys` is provided. |
| `inputJSON.keys` | List[str] | ✓\* | List of Jira issue keys to fetch. \*Required unless `key` is provided. A plain string is wrapped in a list. |
| `inputJSON.maxDepth` | int | | Maximum child levels to recurse. Default `5`. Set to `0` to fetch only the root issue with no children. |
| `inputJSON.includeChildren` | bool | | Whether to fetch and recurse child work items. Default `true`. Set to `false` to return only the root issue's own fields. |
| `inputJSON.baseUrl` | str | | Jira site URL, e.g. `https://<your-domain>.atlassian.net`. Overrides `atlassian_sa_base_url` from the secret. A trailing `/` is removed. |
| `inputJSON.userEmail` | str | | Atlassian account email. Overrides `atlassian_sa_id` from the secret. |
| `inputJSON.apiToken` | str | | Jira API token. Overrides `atlassian_sa_api_key` from the secret. |

---

## 4. Secrets & configuration

Credentials are read at run time with **AVASecret**, the AAVA platform's built-in secret manager library, which connects to AWS Secrets Manager or Azure Key Vault using the pod's own identity, so no passwords, secret names or regions are set in the tool. The tool calls `AVASecret.getValue("<key>")` for each value below, and AVASecret searches every secret bundle listed in the pod's `AAVA_SECRETS_BUNDLE_NAME` environment variable and returns the first match. Each key below must exist in one of those bundles, and key names must be unique across bundles.

| Value | Description |
|-------|-------------|
| `atlassian_sa_base_url` | Jira site root, e.g. `https://<your-domain>.atlassian.net`. A trailing `/` is removed. The caller can override it with `baseUrl` in the input. |
| `atlassian_sa_id` | Email of the Atlassian account that owns the token; sent as the Basic Auth user name. The caller can override it with `userEmail`. |
| `atlassian_sa_api_key` | Atlassian API token; sent as the Basic Auth password. The caller can override it with `apiToken`. |

---

## 5. Import modules required

| Module | Package | Used for |
|---|---|---|
| `json` | stdlib | Parsing string input; serialising output |
| `requests` | requests | Jira REST calls |
| `requests.auth` | requests | `HTTPBasicAuth` |
| `typing` | stdlib | Type hints |
| `pydantic` | pydantic | Input schema (`BaseModel`, `Field`, `field_validator`) |
| `crewai.tools` | crewai | `BaseTool` base class |
| `AVASecret` | AAVA platform (built into the platform image) | Reading secrets with `AVASecret.getValue()` |

---

## 6. Nuances

### 6.1 Single vs multi-key response shape

When a single key is supplied via `key` (not `keys`) — or when a bare key string (with no comma) or JSON string of a single key/object with `key` is coerced — the return value is a single JSON object. When `keys` is used — or when a comma-separated string, list, or JSON string of a list is coerced — the return value is a JSON array, one element per key, even if the array has only one element. **Do:** use `key` when fetching a single issue and you want a plain object; use `keys` when fetching multiple issues and you want an array.

### 6.2 Linked issues extraction

The `linked_issues` field is populated from the `issuelinks` array returned by Jira's `GET /rest/api/3/issue/{key}?fields=*all` call — no additional API requests are made. Each link entry has:

| Field | Description |
|---|---|
| `link_type` | The Jira link type name, e.g. `Blocks`, `Relates`, `Cloners` |
| `direction` | The directional label from Jira, e.g. `blocks`, `is blocked by`, `relates to` |
| `issue_id` | The Jira key of the linked issue, e.g. `PROJ-999` |
| `title` | The summary of the linked issue |
| `status` | The status name of the linked issue |

Each Jira link object can have an `outwardIssue` (this issue → other), an `inwardIssue` (other → this issue), or both. The tool adds one entry per populated direction. If a link has neither field, it is skipped.

**Scope of links.** `linked_issues` is filled only on the root node, the issue key(s) you passed in. Every child node returns `linked_issues: []`. Linked issues are listed, not fetched, so their own links never appear. The rule depends on position in the tree, not on issue type:

| Input | Returned |
|---|---|
| Epic key | Epic + issues linked to the epic + child features (each feature's `linked_issues` is `[]`) |
| Feature key (or list of feature keys) | Each feature + issues linked to it (e.g. tasks, tests); issues linked only to those tests (e.g. scripts) are not included |

To see a feature's links, pass that feature's key. **Do:** confirm the linked issues' fields (`summary`, `status`) are visible to the authenticating account; restricted issues may return partial data.

### 6.3 Child traversal

Children are discovered by a JQL search (`parent = "KEY" ORDER BY created ASC`) against `POST /rest/api/3/search/jql`, using `nextPageToken` pagination. This captures both classic sub-tasks and next-gen children. If the search returns a non-OK status, the issue is treated as a leaf. Children returned by this search also have `fields: *all` requested, but their `issuelinks` are not reported (see 6.2). **Do:** set `maxDepth` to `0` or `includeChildren` to `false` if you only need the root issue's fields and want to avoid the extra child search calls.

### 6.4 Cycle prevention

Each root key gets its own `_visited` set. Before fetching children of a node, the tool checks whether the key is already in `_visited` and, if so, returns the node as a leaf without recursing. This prevents infinite loops for projects with circular parent–child relationships. `_visited` is **not** shared across keys in a multi-key call, so the same key can be fully fetched for each root that references it. **Do:** be aware that the same child may appear in multiple subtrees if it is reachable from more than one root key in the same `keys` call.

### 6.5 ADF to plain text conversion

Jira's rich-text description (ADF) is flattened to plain text. Paragraphs, headings, bullet lists (`- `), numbered lists (`1.`) and line breaks are kept; bold, italic, links and other formatting are reduced to their text or dropped. String descriptions (non-ADF) are returned as-is, and missing (`null`) descriptions return an empty string `""`. **Do:** expect all formatting marks to be stripped; the description is plain text suitable for LLM consumption.

### 6.6 Payload shape and coercion

The `field_validator` on `inputJSON` coerces several input shapes into a dict before validation:

| Input type | Coerced to |
|---|---|
| `dict` | Used as-is |
| `list` | `{"keys": <list>}` |
| JSON string of a dict | Parsed and used as-is |
| JSON string of a list | `{"keys": <list>}` |
| Comma-separated string | `{"keys": [<each part>]}` |
| Bare key string (no comma) | `{"key": <string>}` |

A payload wrapped in a second `inputJSON` key (e.g. `{"inputJSON": {"key": "PROJ-1"}}`) is not coerced and results in `Fatal error: provide 'key' (string) or 'keys' (list).` **Do:** pass the payload object itself as `inputJSON`.

---

## 7. Appendix

### 7.1 API workflow

| Step | API call | Triggered |
|---|---|---|
| 1 | `AVASecret.getValue("<key>")` (once per call, inside `_run()`) | Read `atlassian_sa_base_url`, `atlassian_sa_id` and `atlassian_sa_api_key` |
| 2 | `GET {base_url}/rest/api/3/issue/{KEY}?fields=*all&expand=names` | Once per root key (also collects custom field names) |
| 3 | `POST {base_url}/rest/api/3/search/jql` with `parent = "{KEY}"` | Once per node at each depth level (paginated) |
| 4 | `GET {base_url}/rest/api/3/field` | At most once per call if a populated custom field's display name is missing from `names` |

Step 2 runs once per root key; Step 3 repeats recursively for each child node up to `maxDepth` (child issues returned by Step 3 already include `*all` fields). The `linked_issues` field is populated from the response of step 2 only (the root issue) with no additional calls; child nodes from step 3 return `[]`.

### 7.2 Output schema

Each issue node in the returned JSON follows this fixed schema:

```json
{
  "issue_id": "PROJ-101",
  "issueType": "Feature",
  "title": "My Feature",
  "status": "In Progress",
  "description": "Plain text description...",
  "labels": ["label-a", "label-b"],
  "assignee": "Jane Doe",
  "due_date": "2025-12-31",
  "reporter": "John Smith",
  "custom_fields": {
    "customfield_10244": {
      "name": "Classification",
      "value": "Functional"
    }
  },
  "linked_issues": [
    {
      "link_type": "Blocks",
      "direction": "blocks",
      "issue_id": "PROJ-200",
      "title": "Deploy pipeline",
      "status": "To Do"
    },
    {
      "link_type": "Blocks",
      "direction": "is blocked by",
      "issue_id": "PROJ-50",
      "title": "Infrastructure setup",
      "status": "Done"
    }
  ],
  "child_work_item_ids": ["PROJ-102", "PROJ-103"],
  "children": [
    { "issue_id": "PROJ-102", "linked_issues": [], "...": "..." },
    { "issue_id": "PROJ-103", "linked_issues": [], "...": "..." }
  ]
}
```

An issue that could not be fetched returns: `{"issue_id": "<KEY>", "error": "HTTP <status>", "detail": "<Jira response body>"}`.

### 7.3 Returns

**Success**

```
JSON string — a single object (key) or array of objects (keys)
```

**Error**

```
Error retrieving secrets from AVASecret: <detail>
Fatal error: provide 'key' (string) or 'keys' (list).
Fatal error (network): <requests exception>
Fatal error: <exception detail>
```

| Error | Cause | Fix |
|---|---|---|
| `Error retrieving secrets from AVASecret: <detail>` | `AVASecret.getValue(...)` raised an exception inside `_run()` | Check `AAVA_SECRETS_BUNDLE_NAME`, the pod identity permissions and the secret keys in the bundle |
| `Fatal error: provide 'key' (string) or 'keys' (list).` | Neither `key` nor `keys` resolved from the payload | Pass at least one key |
| `{"issue_id": "...", "error": "HTTP 401", ...}` | Wrong email or API token | Check `atlassian_sa_id` and `atlassian_sa_api_key` in the secret |
| `{"issue_id": "...", "error": "HTTP 403", ...}` | Account lacks browse permission on the issue | Grant "Browse Projects" in the project |
| `{"issue_id": "...", "error": "HTTP 404", ...}` | Issue key does not exist or is not visible | Confirm the key and that the account can see it |
| `Fatal error (network): <detail>` | Network or DNS failure reaching Jira | Check `atlassian_sa_base_url` and network access from the pod |

### 7.4 Known limitations

- Read-only. It cannot create, update, transition, comment on, link or delete issues.
- Returns only the fields in the fixed schema plus populated `customfield_<id>` entries under `custom_fields` (empty/null custom fields are omitted). Standard fields such as priority, components, fix versions and watchers are not included.
- `linked_issues` entries include only `summary` and `status` for the linked issue; full details of a linked issue require a separate call with that issue's key.
- ADF marks (bold, italic, inline links, code, etc.) are stripped from descriptions.
- All children in a tree use the same credentials; issues the account cannot browse are silently treated as leaves.
- One Jira site per call. Cross-site issue links are not followed.

### 7.5 Security & resilience

**Security**

- Jira credentials are read on each call inside `_run()` via `AVASecret` (AWS Secrets Manager or Azure Key Vault using the pod's own identity); none are stored in code.
- `baseUrl`, `userEmail` and `apiToken` in the input override the secret. If `baseUrl` is overridden without `apiToken`, the stored `atlassian_sa_api_key` is sent to that URL.
- The tool prints the HTTP status to stdout for every fetch call. Credentials are not printed.

**Resilience**

| Concern | Current state | Recommendation |
|---|---|---|
| Timeout | None; `requests.get` / `requests.post` have no timeout | Pass `timeout=(5, 30)` to every requests call |
| Retry | None; each fetch call is attempted once | Retry 429 and 5xx with backoff, honouring `Retry-After` |
| Large trees | Deep or wide hierarchies make many sequential JQL calls | Set a low `maxDepth` (e.g. 2–3) for large projects or use `includeChildren: false` for root-only reads |
| Input validation | Pydantic coerces the input; `key`/`keys` absence returns a Fatal error string; individual fetch failures return an inline error object | Validate keys exist before calling; handle inline error objects in downstream agents |
