import json
import re
import requests
from typing import Any, Type, Dict, List, Optional
from pydantic import BaseModel, Field, field_validator
from crewai.tools import BaseTool
from requests.auth import HTTPBasicAuth


import AVASecret


# ============================================================================
# CONFIGURATION -- Jira connection values are read from AVASecret
# ============================================================================
JIRA_BASE_URL = None    # from AVASecret
JIRA_USER_EMAIL = None  # from AVASecret
JIRA_API_TOKEN = None   # from AVASecret
DEFAULT_MAX_DEPTH = 5   # how many levels of children to walk
PAGE_SIZE = 100         # children fetched per page
_CUSTOMFIELD_RE = re.compile(r'^customfield_\d+$')
# ============================================================================


class JiraIssueTreeFetcherSchema(BaseModel):
    """Input schema. Provide 'key' (str) or 'keys' (list); optional 'maxDepth',
    'includeChildren'. A JSON string or bare key string is coerced to a dict."""
    inputJSON: Dict[str, Any] = Field(
        ...,
        description=(
            "Dict with 'key' (e.g. 'PROJ-101') OR 'keys' (list of keys). "
            "Optional 'maxDepth' (default 5) and 'includeChildren' (default True)."
        ),
    )

    @field_validator("inputJSON", mode="before")
    @classmethod
    def _coerce_to_dict(cls, v):
        if isinstance(v, dict):
            return v
        if isinstance(v, list):
            return {"keys": v}
        if isinstance(v, str):
            s = v.strip()
            try:
                parsed = json.loads(s)
                if isinstance(parsed, dict):
                    return parsed
                if isinstance(parsed, list):
                    return {"keys": parsed}
                if isinstance(parsed, str):
                    s = parsed.strip()
            except (ValueError, TypeError):
                pass
            if "," in s:
                return {"keys": [k.strip() for k in s.split(",") if k.strip()]}
            return {"key": s}
        return v


class JiraIssueTreeFetcher(BaseTool):
    """Returns a clean, fixed-scheme JSON for a key/keys plus all nested child work items."""

    name: str = "Jira Issue Tree Fetcher"
    description: str = "Fetches title/status/description/labels/assignee/due date/reporter/custom fields, the requested issue's own linked issues (blocks, relates to, etc.), and nested children for a Jira key. Children's linked issues are not included."
    args_schema: Type[BaseModel] = JiraIssueTreeFetcherSchema

    base_url: str = JIRA_BASE_URL

    # ----------------------------- ADF -> plain text -----------------------------
    def _adf_to_text(self, adf: Any) -> str:
        if adf is None:
            return ""
        if isinstance(adf, str):
            return adf
        if not isinstance(adf, dict):
            return str(adf)

        def render(node: dict) -> str:
            ntype = node.get("type")
            content = node.get("content", []) or []
            if ntype == "text":
                return node.get("text", "")
            if ntype == "hardBreak":
                return "\n"
            if ntype in ("paragraph", "heading"):
                return "".join(render(c) for c in content)
            if ntype == "bulletList":
                return "\n".join("- " + "".join(render(c) for c in li.get("content", [])).strip()
                                 for li in content)
            if ntype == "orderedList":
                return "\n".join(f"{i}. " + "".join(render(c) for c in li.get("content", [])).strip()
                                 for i, li in enumerate(content, 1))
            if ntype == "doc":
                return "\n".join(b for b in (render(c) for c in content) if b != "")
            return "".join(render(c) for c in content)

        return render(adf).strip()

    # ----------------------------- HTTP helpers -----------------------------
    def _get_issue(self, key: str) -> dict:
        url = f"{self.base_url}/rest/api/3/issue/{key}"
        r = requests.get(
            url,
            params={"fields": "*all", "expand": "names"},
            headers=self._headers,
            auth=self._auth,
        )
        print("GET", key, "->", r.status_code)
        if not r.ok:
            return {"issue_id": key, "error": f"HTTP {r.status_code}", "detail": r.text}
        data = r.json()
        if isinstance(data, dict) and isinstance(data.get("names"), dict):
            self._field_names.update(data["names"])
        return data

    def _fetch_field_names(self) -> None:
        """Best-effort fetch of Jira field ID -> display name mapping."""
        if getattr(self, "_field_names_fetched", False):
            return
        self._field_names_fetched = True
        if not self.base_url or not hasattr(self, "_headers"):
            return
        try:
            url = f"{self.base_url}/rest/api/3/field"
            r = requests.get(url, headers=self._headers, auth=self._auth)
            if not r.ok:
                return
            for item in r.json() or []:
                if isinstance(item, dict) and item.get("id") and item.get("name"):
                    self._field_names.setdefault(item["id"], item["name"])
        except Exception:
            pass

    def _get_children(self, key: str) -> List[dict]:
        url = f"{self.base_url}/rest/api/3/search/jql"
        jql = f'parent = "{key}" ORDER BY created ASC'
        out: List[dict] = []
        next_token: Optional[str] = None
        while True:
            body = {"jql": jql, "maxResults": PAGE_SIZE, "fields": ["*all"]}
            if next_token:
                body["nextPageToken"] = next_token
            r = requests.post(url, json=body, headers=self._headers, auth=self._auth)
            if not r.ok:
                break  # no children or not permitted; treat as leaf
            data = r.json()
            out.extend(data.get("issues", []))
            next_token = data.get("nextPageToken")
            if data.get("isLast", True) or not next_token:
                break
        return out

    # ----------------------------- linked issues -----------------------------
    def _extract_linked_issues(self, fields: dict) -> List[dict]:
        """Parse the issuelinks field and return a flat list of linked issue dicts."""
        links = []
        for link in (fields.get("issuelinks") or []):
            link_type = (link.get("type") or {}).get("name", "Unknown")
            # Outward link: this issue -> other (e.g. "blocks" PROJ-999)
            if "outwardIssue" in link:
                other = link["outwardIssue"]
                direction = link.get("type", {}).get("outward", "outward")
                links.append({
                    "link_type": link_type,
                    "direction": direction,
                    "issue_id": other.get("key"),
                    "title": (other.get("fields") or {}).get("summary", ""),
                    "status": ((other.get("fields") or {}).get("status") or {}).get("name"),
                })
            # Inward link: other -> this issue (e.g. "is blocked by" PROJ-888)
            if "inwardIssue" in link:
                other = link["inwardIssue"]
                direction = link.get("type", {}).get("inward", "inward")
                links.append({
                    "link_type": link_type,
                    "direction": direction,
                    "issue_id": other.get("key"),
                    "title": (other.get("fields") or {}).get("summary", ""),
                    "status": ((other.get("fields") or {}).get("status") or {}).get("name"),
                })
        return links

    # ----------------------------- custom fields -----------------------------
    def _format_custom_field_value(self, value: Any) -> Any:
        """Normalize Jira custom field values (ADF, select options, users, lists) for readability."""
        if isinstance(value, dict):
            if value.get("type") == "doc":
                return self._adf_to_text(value)
            if "value" in value and not isinstance(value["value"], (dict, list)):
                child = value.get("child")
                if isinstance(child, dict) and "value" in child:
                    return f"{value['value']} -> {child['value']}"
                return value["value"]
            if "displayName" in value and "accountId" in value:
                return value["displayName"]
            if "name" in value and ("self" in value or "id" in value):
                return value["name"]
            return value
        if isinstance(value, list):
            return [self._format_custom_field_value(item) for item in value]
        return value

    def _extract_custom_fields(self, fields: dict, extra_names: Optional[dict] = None) -> Dict[str, Any]:
        """Collect populated 'customfield_<id>' entries as {id: {'name': ..., 'value': ...}}."""
        raw_items = {
            k: v for k, v in fields.items()
            if isinstance(k, str)
            and _CUSTOMFIELD_RE.match(k)
            and v is not None and v != "" and v != [] and v != {}
        }
        if not raw_items:
            return {}

        field_names = dict(getattr(self, "_field_names", {}) or {})
        if isinstance(extra_names, dict):
            field_names.update(extra_names)

        if any(k not in field_names for k in raw_items):
            self._fetch_field_names()
            field_names.update(getattr(self, "_field_names", {}) or {})

        custom_fields: Dict[str, Any] = {}
        for k, v in raw_items.items():
            formatted = self._format_custom_field_value(v)
            if formatted is None or formatted == "" or formatted == [] or formatted == {}:
                continue
            custom_fields[k] = {
                "name": field_names.get(k),
                "value": formatted,
            }
        return custom_fields

    # ----------------------------- scheme builder -----------------------------
    def _clean_node(self, raw: dict, child_nodes: List[dict], include_links: bool = True) -> dict:
        f = raw.get("fields", {}) or {}
        # Links are reported only for the requested (root) issue. A child's own links
        # (e.g. tasks/tests linked to a feature under an epic) are left out, and linked
        # issues are never followed, so links-of-links (e.g. scripts on a test) never appear.
        linked_issues = self._extract_linked_issues(f) if include_links else []
        custom_fields = self._extract_custom_fields(f, raw.get("names"))
        # issuetype = f.get("issuetype")
        # issue_type = (issuetype.get("name") or None) if isinstance(issuetype, dict) else None
        return {
            "issue_id": raw.get("key"),
            # "issueType": issue_type,
            "title": f.get("summary", ""),
            "status": (f.get("status") or {}).get("name"),
            "description": self._adf_to_text(f.get("description")),
            "labels": f.get("labels", []) or [],
            "assignee": (f.get("assignee") or {}).get("displayName"),
            "due_date": f.get("duedate"),
            "reporter": (f.get("reporter") or {}).get("displayName"),
            "custom_fields": custom_fields,
            "linked_issues": linked_issues,
            "child_work_item_ids": [c.get("issue_id") for c in child_nodes],
            "children": child_nodes,
        }

    def _build_tree(self, raw: dict, depth: int) -> dict:
        key = raw.get("key")
        child_nodes: List[dict] = []
        if self._include_children and key and depth < self._max_depth and key not in self._visited:
            self._visited.add(key)
            for child_raw in self._get_children(key):
                child_nodes.append(self._build_tree(child_raw, depth + 1))
        return self._clean_node(raw, child_nodes, include_links=(depth == 0))

    # ------------------------------- core -------------------------------
    def _run(self, inputJSON: Dict[str, Any]) -> str:
        global JIRA_BASE_URL, JIRA_USER_EMAIL, JIRA_API_TOKEN
        # Secrets retrieved via AVASecret
        try:
            JIRA_BASE_URL = AVASecret.getValue("atlassian_sa_base_url")
            JIRA_USER_EMAIL = AVASecret.getValue("atlassian_sa_id")
            JIRA_API_TOKEN = AVASecret.getValue("atlassian_sa_api_key")
        except Exception as e:
            return f"Error retrieving secrets from AVASecret: {str(e)}"

        try:
            self.base_url = (inputJSON.get("baseUrl") or self.base_url or JIRA_BASE_URL).rstrip("/")
            jira_user = inputJSON.get("userEmail") or JIRA_USER_EMAIL
            jira_token = inputJSON.get("apiToken") or JIRA_API_TOKEN
            self._headers = {"Content-Type": "application/json", "Accept": "application/json"}
            self._auth = HTTPBasicAuth(jira_user, jira_token)
            self._field_names = {}
            self._field_names_fetched = False
            raw_max_depth = inputJSON.get("maxDepth")
            self._max_depth = DEFAULT_MAX_DEPTH if raw_max_depth in (None, "") else int(raw_max_depth)
            self._include_children = inputJSON.get("includeChildren", True)

            keys = inputJSON.get("keys")
            single = False
            if not keys:
                k = inputJSON.get("key")
                if not k:
                    return "Fatal error: provide 'key' (string) or 'keys' (list)."
                keys = [k]
                single = True
            if isinstance(keys, str):
                keys = [keys]

            trees = []
            for key in keys:
                self._visited = set()
                root = self._get_issue(key)
                if "error" in root:
                    trees.append(root)
                    continue
                trees.append(self._build_tree(root, 0))

            result = trees[0] if (single and len(trees) == 1) else trees
            return json.dumps(result, indent=2, ensure_ascii=False)

        except requests.RequestException as e:
            return f"Fatal error (network): {str(e)}"
        except Exception as e:
            return f"Fatal error: {str(e)}"


# Convenience wrapper for script / non-agent use
def fetch_issue_tree(keys, max_depth: int = DEFAULT_MAX_DEPTH, include_children: bool = True) -> str:
    payload = {"maxDepth": max_depth, "includeChildren": include_children}
    if isinstance(keys, (list, tuple)):
        payload["keys"] = list(keys)
    else:
        payload["key"] = keys
    return JiraIssueTreeFetcher()._run(payload)


if __name__ == "__main__":
    print(fetch_issue_tree("<your-issue-key>"))
