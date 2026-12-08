import hashlib
import html
import json
import re
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional, Tuple, Type
from urllib.parse import quote

import boto3
from botocore.exceptions import ClientError
from crewai.tools import BaseTool
from pydantic import BaseModel, Field

# ----------------------------------------------------------------------------------------------------
# Why this tool exists
#
# A product has ONE prototype, wireframes.html, with one <section class="wf-tab" id="F-…"> per feature inside
# <main>, in feature-id order, and one link per tab in <nav aria-label="Features">. The agents never read or write
# that page whole: AAVA's system guardrail blocks HTML and CSS in tool output (XSS / SQL shapes), so this tool
#   - CREATES the file for the first feature from its built-in page frame (head, chrome CSS, tab bar), fetching
#     the design system stylesheet from GitHub itself;
#   - MERGES a later feature's tab in, copying every other byte unchanged;
#   - READS a file for the evaluator, returning only one tab's markup plus JSON checks.
# The agent sends HTML in (tool input); the tool returns no page head, stylesheet or chrome.
# ----------------------------------------------------------------------------------------------------

TAB_OPEN = re.compile(r'<section class="wf-tab" id="(F-[0-9]+\.[0-9]+)"')
FEATURE_ID = re.compile(r"^F-[0-9]+\.[0-9]+$")
NAV_LINK = re.compile(r'[ \t]*<a href="#(F-[0-9]+\.[0-9]+)">([^<]*)</a>\n')
CSS_START = re.compile(r"/\* ===== design-system\.css — pasted verbatim from the design system KB, version ([^ ]*) ===== \*/\n")
CSS_END = "\n/* ===== end of design-system.css ===== */"

# The prototype chrome: fixed. Agents use only these .wf- classes; they never write CSS.
CHROME_CSS = """/* ===== Prototype chrome — fixed, do not edit ===== */
:root {
  --wf-rail-bg: #F4F5F7; --wf-rail-text: #1F2933; --wf-line: #CBD2D9; --wf-note-bg: #FFF8E1;
  --wf-note-text: #5D4037; --wf-stub-bg: #ECEFF1; --wf-target: #1E88E5; --wf-page-bg: #FAFAFA;
  --wf-frame-bg: #FFFFFF; --wf-bar-bg: #1F2933; --wf-bar-text: #FFFFFF; --wf-bar-h: 48px;
}
body.wf { margin: 0; min-height: 100vh; background: var(--wf-page-bg); font-family: system-ui, sans-serif; }
.wf-tabbar { position: sticky; top: 0; z-index: 2; display: flex; flex-wrap: wrap; align-items: center; gap: 8px 20px; min-height: var(--wf-bar-h); padding: 0 16px; background: var(--wf-bar-bg); color: var(--wf-bar-text); box-sizing: border-box; }
.wf-tabbar nav { display: flex; flex-wrap: wrap; gap: 4px; }
.wf-tabbar nav a { color: inherit; font-size: 13px; padding: 6px 10px; border-radius: 6px; text-decoration: none; border: 1px solid transparent; }
.wf-tabbar nav a:hover, .wf-tabbar nav a:focus { border-color: var(--wf-bar-text); }
.wf-tabbar__meta { font-size: 12px; opacity: .8; margin-left: auto; }
.wf-tab { display: none; scroll-margin-top: var(--wf-bar-h); }
.wf-tab:target, .wf-tab:has(:target) { display: block; }
body.wf:not(:has(:target)) .wf-tab:first-of-type { display: block; }
.wf-tab__grid { display: grid; grid-template-columns: 260px 1fr; }
.wf-tab__title { margin: 0 0 16px; font-size: 18px; font-weight: 600; }
.wf-tab__body { padding: 24px; min-width: 0; }
.wf-rail { background: var(--wf-rail-bg); color: var(--wf-rail-text); padding: 16px; position: sticky; top: var(--wf-bar-h); height: calc(100vh - var(--wf-bar-h)); overflow-y: auto; border-right: 1px solid var(--wf-line); box-sizing: border-box; }
.wf-rail h2 { font-size: 14px; margin: 16px 0 4px; } .wf-rail h3 { font-size: 13px; margin: 8px 0 2px; font-weight: normal; font-style: italic; }
.wf-rail a { display: block; font-size: 13px; padding: 2px 0; color: inherit; }
.wf-rail .wf-stub-link::after { content: " (blocked)"; opacity: .6; }
.wf-rail .wf-reused-link::after { content: " (reused)"; opacity: .6; }
.wf-scope { font-size: 13px; border: 1px solid var(--wf-line); padding: 12px 16px; margin-bottom: 32px; }
.wf-scope table { border-collapse: collapse; } .wf-scope td, .wf-scope th { border: 1px solid var(--wf-line); padding: 4px 8px; text-align: left; }
.wf-screen { margin-bottom: 48px; padding-top: 8px; border-top: 1px solid var(--wf-line); scroll-margin-top: var(--wf-bar-h); }
.wf-screen:target { outline: 3px solid var(--wf-target); outline-offset: 8px; }
.wf-note { background: var(--wf-note-bg); color: var(--wf-note-text); font: 12px/1.4 monospace; padding: 6px 10px; margin: 8px 0 16px; }
.wf-states { display: flex; flex-wrap: wrap; gap: 24px; align-items: flex-start; }
.wf-state { margin: 0; }
.wf-state figcaption { font: 12px monospace; margin-top: 6px; }
.wf-frame { border: 1px solid var(--wf-line); overflow: hidden; background: var(--wf-frame-bg); box-sizing: border-box; }
.wf-frame--mobile { width: 360px; min-height: 720px; border-radius: 24px; display: flex; flex-direction: column; }
.wf-frame--web { width: 1024px; min-height: 560px; display: flex; flex-direction: column; }
.wf-frame--mobile > *, .wf-frame--web > * { flex: 1; }
.wf-frame--console { width: 1280px; min-height: 720px; }
.wf-frame--message { width: 360px; padding: 12px; border-radius: 12px; }
.wf-stub, .wf-reused { display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; padding: 24px; }
.wf-stub > *, .wf-reused > * { flex: none; }
.wf-stub { background: var(--wf-stub-bg); }
.wf-reused { background: var(--wf-page-bg); border-style: dashed; }
.wf-gap { border: 2px dashed var(--wf-note-text); padding: 12px; font: 12px monospace; color: var(--wf-note-text); }
@media (max-width: 900px) { .wf-tab__grid { grid-template-columns: 1fr; } .wf-rail { position: static; height: auto; } }"""

SHELL = """<!doctype html>
<html lang="@@LANG@@">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Wireframes: @@PRODUCT@@</title>
<style>
/* ===== design-system.css — pasted verbatim from the design system KB, version @@VERSION@@ ===== */
@@CSS@@
/* ===== end of design-system.css ===== */

@@CHROME@@
</style>
</head>
<body class="wf">

<header class="wf-tabbar">
  <strong>@@PRODUCT@@ · Wireframes</strong>
  <nav aria-label="Features">
  </nav>
  <span class="wf-tabbar__meta">Draft · @@DSNAME@@ @@VERSION@@</span>
</header>

<main>

</main>
</body>
</html>
"""


class MergeError(Exception):
    """Raised with a reason code the tool returns as {status: FAILED, reason}."""


# ----------------------------------------------------------------------------------------------------
# Pure logic (no I/O)
# ----------------------------------------------------------------------------------------------------

def _feature_key(fid: str) -> Tuple[int, int]:
    a, b = fid[2:].split(".")
    return int(a), int(b)


def _section_end(text: str, start: int) -> int:
    """Index just past the </section> that closes the <section …> opening at `start` (nesting-aware)."""
    depth = 0
    for m in re.compile(r"<section\b|</section>").finditer(text, start):
        depth += 1 if m.group(0).startswith("<section") else -1
        if depth == 0:
            return m.end()
    raise MergeError("UNBALANCED_SECTION: a <section> is never closed")


def _tabs(text: str) -> List[Tuple[str, int, int]]:
    """(feature id, start, end) of every top-level tab, in file order."""
    out, pos = [], 0
    while True:
        m = TAB_OPEN.search(text, pos)
        if not m:
            return out
        end = _section_end(text, m.start())
        out.append((m.group(1), m.start(), end))
        pos = end


def _line_start(text: str, idx: int) -> int:
    return text.rfind("\n", 0, idx) + 1


def css_body(css: str) -> str:
    """The stylesheet as pasted: its leading /* … */ header comment removed, surrounding whitespace trimmed."""
    s = css.lstrip("﻿").strip()
    if s.startswith("/*"):
        end = s.find("*/")
        if end != -1:
            s = s[end + 2:].strip()
    return s


def css_name_version(css: str) -> Tuple[Optional[str], Optional[str]]:
    """Name and version from the stylesheet header, e.g. '/* design-system.css — Generic design system, version 1.0.'"""
    m = re.search(r"design-system\.css\s*[—-]\s*([^,*]+?),\s*version\s+([0-9A-Za-z][0-9A-Za-z.\-]*[0-9A-Za-z])", css)
    return (m.group(1).strip(), m.group(2)) if m else (None, None)


def render_shell(product: str, language: str, css: str, ds_name: str, ds_version: str) -> str:
    """The empty prototype: head, the design system stylesheet, the chrome, an empty tab bar and an empty <main>."""
    return (SHELL.replace("@@CSS@@", css_body(css)).replace("@@CHROME@@", CHROME_CSS)
            .replace("@@PRODUCT@@", html.escape(product, quote=False)).replace("@@LANG@@", html.escape(language))
            .replace("@@DSNAME@@", html.escape(ds_name, quote=False)).replace("@@VERSION@@", html.escape(ds_version)))


def merge_tab(source: str, tab_html: str, tab_label: str) -> Tuple[str, str, List[str]]:
    """Return (merged text, action 'added' | 'replaced', tab ids in order)."""
    tab_html = tab_html.strip("\n")
    m = TAB_OPEN.match(tab_html.lstrip())
    if not m:
        raise MergeError('INVALID_TAB: tab_html must start with <section class="wf-tab" id="F-…">')
    fid = m.group(1)
    if not FEATURE_ID.match(fid):
        raise MergeError(f"INVALID_TAB_ID: {fid}")
    body = tab_html.lstrip()
    if _section_end(body, 0) != len(body):
        raise MergeError("INVALID_TAB: tab_html must be exactly one <section class=\"wf-tab\"> element")
    if len(TAB_OPEN.findall(body)) != 1:
        raise MergeError("INVALID_TAB: tab_html contains more than one tab")
    if re.search(r"<\s*(script|style|link|meta|iframe|object|embed)\b|\son[a-z]+\s*=|javascript\s*:", body, re.I):
        raise MergeError("INVALID_TAB: tab_html may hold no script, style, link, meta, iframe, object, embed, event handler or javascript: URL")
    if "<main>" not in source or "</main>" not in source or 'aria-label="Features"' not in source:
        raise MergeError("INVALID_SOURCE: no <main> or no tab bar (nav aria-label=\"Features\") in the source file")

    block = "  " + body + "\n"
    tabs = _tabs(source)
    same = [t for t in tabs if t[0] == fid]
    if same:
        _, s, e = same[0]
        s = _line_start(source, s)
        e = e + 1 if source[e: e + 1] == "\n" else e
        merged, action = source[:s] + block + source[e:], "replaced"
    else:
        later = [t for t in tabs if _feature_key(t[0]) > _feature_key(fid)]
        if later:
            at = _line_start(source, later[0][1])
            merged = source[:at] + block + "\n" + source[at:]
        elif tabs:
            at = tabs[-1][2] + (1 if source[tabs[-1][2]: tabs[-1][2] + 1] == "\n" else 0)
            merged = source[:at] + "\n" + block + source[at:]
        else:
            at = source.index("<main>") + len("<main>\n")
            merged = source[:at] + "\n" + block + source[at:]
        action = "added"

    # tab bar: one <a href="#F-…"> per tab, in feature-id order
    nav_start = merged.index('aria-label="Features"')
    nav_open_end = merged.index(">", nav_start) + 1
    nav_end = merged.index("</nav>", nav_open_end)
    nav = merged[nav_open_end:nav_end]
    link = f'    <a href="#{fid}">{html.escape(tab_label, quote=False)}</a>'
    existing = re.search(rf'[ \t]*<a href="#{re.escape(fid)}">[^<]*</a>', nav)
    if existing:
        nav = nav[: existing.start()] + link + nav[existing.end():]
    else:
        links = list(NAV_LINK.finditer(nav))
        after = [l for l in links if _feature_key(l.group(1)) > _feature_key(fid)]
        at = after[0].start() if after else (links[-1].end() if links else nav.index("\n") + 1)
        nav = nav[:at] + link + "\n" + nav[at:]
    merged = merged[:nav_open_end] + nav + merged[nav_end:]

    ids = re.findall(r'\bid="([^"]+)"', merged)
    dup = sorted({i for i in ids if ids.count(i) > 1})
    if dup:
        raise MergeError(f"DUPLICATE_IDS: {', '.join(dup[:10])}")
    order = [t[0] for t in _tabs(merged)]
    if order != sorted(order, key=_feature_key):
        raise MergeError("TAB_ORDER: tabs are not in feature-id order in the source file")
    return merged, action, order


def create_file(product: str, language: str, css: str, ds_name: str, ds_version: str,
                tab_html: str, tab_label: str) -> Tuple[str, List[str]]:
    """The first feature's prototype: the built-in frame with this one tab."""
    merged, _, order = merge_tab(render_shell(product, language, css, ds_name, ds_version), tab_html, tab_label)
    return merged, order


def unchanged_tabs(before: str, after: str, fid: Optional[str]) -> List[str]:
    """Ids of the tabs other than `fid` whose bytes are identical before and after."""
    b = {t[0]: before[t[1]:t[2]] for t in _tabs(before)}
    a = {t[0]: after[t[1]:t[2]] for t in _tabs(after)}
    return [k for k in b if k != fid and a.get(k) == b[k]]


def _frame(text: str) -> Tuple[str, str]:
    """(head up to <main> with tab-bar links removed, tail from </main>): everything that is not a tab."""
    i, j = text.index("<main>"), text.rindex("</main>")
    return NAV_LINK.sub("", text[:i]), text[j:]


def inspect_file(source: str, feature_id: Optional[str] = None, before: Optional[str] = None,
                 ds_css: Optional[str] = None) -> dict:
    """What the evaluator needs, with no page head, stylesheet or chrome in it."""
    tabs = _tabs(source)
    nav_open = source.index(">", source.index('aria-label="Features"')) + 1
    nav = source[nav_open: source.index("</nav>", nav_open)]
    labels = {m.group(1): html.unescape(m.group(2)) for m in NAV_LINK.finditer(nav)}
    lang = re.search(r'<html lang="([^"]*)"', source)
    title = re.search(r"<title>Wireframes: ([^<]*)</title>", source)
    meta = re.search(r'<span class="wf-tabbar__meta">Draft · ([^<]*)</span>', source)
    cs = CSS_START.search(source)
    pasted = source[cs.end(): source.index(CSS_END, cs.end())] if cs else None
    version = cs.group(1) if cs else None
    ds_name = None
    if meta and version and meta.group(1).endswith(" " + version):
        ds_name = html.unescape(meta.group(1)[: -len(version) - 1])

    ids = re.findall(r'\bid="([^"]+)"', source)
    report = {
        "tabs": [t[0] for t in tabs],
        "tab_labels": labels,
        "product": html.unescape(title.group(1)) if title else None,
        "language": lang.group(1) if lang else None,
        "design_system": {"name": ds_name, "version": version},
        "duplicate_ids": sorted({i for i in ids if ids.count(i) > 1}),
        "tab_order_ok": [t[0] for t in tabs] == sorted([t[0] for t in tabs], key=_feature_key),
        "tab_bar_matches_tabs": list(labels) == [t[0] for t in tabs],
    }
    if pasted is not None and report["product"] is not None and lang and ds_name is not None:
        shell = render_shell(report["product"], lang.group(1), pasted, ds_name, version)
        report["frame_matches_built_in"] = _frame(source) == _frame(shell)
    else:
        report["frame_matches_built_in"] = False
    if feature_id:
        found = [t for t in tabs if t[0] == feature_id]
        report["feature_id"] = feature_id
        report["tab_found"] = bool(found)
        report["tab_html"] = source[found[0][1]: found[0][2]] if found else None
    if ds_css is not None:
        report["stylesheet_matches_design_system"] = pasted is not None and pasted == css_body(ds_css)
    if before is not None:
        kept = unchanged_tabs(before, source, feature_id)
        others_before = [t[0] for t in _tabs(before) if t[0] != feature_id]
        report["other_tabs_unchanged"] = kept
        report["other_tabs_changed_or_missing"] = [t for t in others_before if t not in kept]
        report["frame_unchanged"] = _frame(before) == _frame(source)
    return report


# ----------------------------------------------------------------------------------------------------
# GitHub: the design system stylesheet is fetched here, never by an agent
# ----------------------------------------------------------------------------------------------------

def stylesheet_path(design_system_folder: str) -> str:
    """design-system/<name> → design-system/stylesheets/<name>/design-system.css (kept out of the folder agents read)."""
    folder = design_system_folder.strip().strip("/")
    parent, _, name = folder.rpartition("/")
    return f"{parent + '/' if parent else ''}stylesheets/{name}/design-system.css"


class _GitHub:
    """Minimal GitHub App client: the same App and secret as tool-L0-github-reader-using-app."""
    API = "https://api.github.com"

    def __init__(self, secret_name: str, region: str):
        self.secret_name, self.region = secret_name, region

    def _secret(self) -> dict:
        resp = boto3.client("secretsmanager", region_name=self.region).get_secret_value(SecretId=self.secret_name)
        return json.loads(resp.get("SecretString", "{}"))

    def _jwt(self, sec: dict) -> str:
        import jwt  # PyJWT with the [crypto] extra, as the GitHub reader uses
        key = sec.get("private_key") or ""
        if "\\n" in key and "\n" not in key:
            key = key.replace("\\n", "\n")
        now = int(time.time())
        token = jwt.encode({"iat": now - 60, "exp": now + 480, "iss": sec.get("client_id") or sec.get("app_id")},
                           key, algorithm="RS256")
        return token.decode() if isinstance(token, bytes) else token

    def get_file(self, repo: str, branch: str, path: str) -> str:
        import requests
        sec = self._secret()
        app = {"Authorization": f"Bearer {self._jwt(sec)}", "Accept": "application/vnd.github+json"}
        if "/" in repo:
            owner, name = repo.split("/", 1)
            r = requests.get(f"{self.API}/repos/{owner}/{name}/installation", headers=app, timeout=30)
            r.raise_for_status()
            inst = r.json()["id"]
        else:
            r = requests.get(f"{self.API}/app/installations", headers=app, timeout=30)
            r.raise_for_status()
            insts = r.json()
            if len(insts) != 1:
                raise RuntimeError("REPO_OWNER_UNKNOWN: give design_system_repo as owner/repo")
            owner, name, inst = insts[0]["account"]["login"], repo, insts[0]["id"]
        r = requests.post(f"{self.API}/app/installations/{inst}/access_tokens", headers=app, timeout=30)
        r.raise_for_status()
        tok = r.json()["token"]
        r = requests.get(f"{self.API}/repos/{owner}/{name}/contents/{quote(path, safe='/')}",
                         params={"ref": branch}, timeout=30,
                         headers={"Authorization": f"Bearer {tok}", "Accept": "application/vnd.github.raw+json"})
        if r.status_code == 404:
            raise FileNotFoundError(f"{owner}/{name}@{branch}:{path}")
        r.raise_for_status()
        return r.content.decode("utf-8")


# ----------------------------------------------------------------------------------------------------
# Tool
# ----------------------------------------------------------------------------------------------------

class WireframeTabMergeSchema(BaseModel):
    """Input schema for WireframeTabMerger."""
    action: str = Field("merge", description="'merge' (default): put tab_html into the prototype; with an empty source_key this CREATES the prototype (first feature). 'read': inspect a prototype for the evaluator.")
    folder_name: Optional[str] = Field(None, description="merge: folder (prefix) to write into, the run folder <Product>/<workflow_execution_id>.")
    file_name: str = Field("wireframes.html", description="merge: name of the written file. Default wireframes.html.")
    source_key: Optional[str] = Field("", description="merge: full S3 key of the prototype to merge into; empty for the first feature (the file is created). read: the S3 key of the prototype to inspect.")
    tab_html: Optional[str] = Field(None, description="merge: exactly one <section class=\"wf-tab\" id=\"F-…\"> … </section>, this feature's whole tab.")
    tab_label: Optional[str] = Field(None, description="merge: tab-bar link text, e.g. 'F-01.4 · Producer-attested allergen declarations'.")
    product: Optional[str] = Field(None, description="create: product name for the page title and tab bar.")
    language: str = Field("en", description="create: language code of the page, e.g. en-GB.")
    design_system_repo: Optional[str] = Field(None, description="create and read: GitHub owner/repo of the design system KB.")
    design_system_branch: Optional[str] = Field(None, description="create and read: branch of design_system_repo.")
    design_system_folder: Optional[str] = Field(None, description="create and read: the folder the agents read design-system.md from; the stylesheet is fetched from <parent>/stylesheets/<name>/design-system.css.")
    design_system_name: Optional[str] = Field(None, description="create: design system name, as design-system.md titles it. Default: from the stylesheet header.")
    design_system_version: Optional[str] = Field(None, description="create: design system version. Default: from the stylesheet header.")
    feature_id: Optional[str] = Field(None, description="read: the feature whose tab markup to return, e.g. F-01.4.")
    before_key: Optional[str] = Field(None, description="read: S3 key of the file the tab was merged into, to check every other tab and the frame are unchanged.")
    summary_key: Optional[str] = Field(None, description="read: S3 key of the wireframes-<feature id>.md summary, returned as text.")


class WireframeTabMerger(BaseTool):
    """
    Builds and maintains a product's tabbed prototype (wireframes.html) in S3 so that no agent reads or writes the
    page head, the stylesheet or the chrome: creates it for the first feature (fetching the design system stylesheet
    from GitHub), merges a later feature's tab in (every other byte copied unchanged), and inspects it for the
    evaluator (one tab's markup and JSON checks). S3 and Secrets Manager use Pod Identity; no credentials in code.
    """
    name: str = "Wireframe Tab Merger"
    description: str = (
        "Creates, merges into, or inspects a product's wireframes.html in S3. action 'merge': puts one feature's tab "
        "into source_key (empty source_key creates the file from the built-in frame and the design system stylesheet) "
        "and writes folder_name/file_name. action 'read': returns one tab's markup, the summary text and checks as "
        "JSON. Never changes another feature's tab; never returns the page head, stylesheet or chrome."
    )
    args_schema: Type[BaseModel] = WireframeTabMergeSchema

    # SETUP-REQUIRED: the same bucket tool-L0-s3-writer and tool-L0-s3-files-reader use
    BUCKET_NAME: str = "<your-s3-bucket-name>"
    # SETUP-REQUIRED: the AWS region of that bucket and of the secret below
    AWS_REGION: str = "us-east-1"
    # SETUP-REQUIRED: the Secrets Manager secret of the GitHub App (app_id or client_id, private_key), the same one
    # tool-L0-github-reader-using-app reads
    GITHUB_SECRET_NAME: str = "<name-of-secret-in-aws-secrets-manager>"

    MAX_FILE_BYTES: int = 1_000_000

    # -- I/O helpers ---------------------------------------------------------------------------------
    def _s3(self):
        return boto3.client("s3", region_name=self.AWS_REGION)

    def _get(self, s3, key: str, label: str) -> str:
        try:
            return s3.get_object(Bucket=self.BUCKET_NAME, Key=key.strip().lstrip("/"))["Body"].read().decode("utf-8")
        except ClientError as e:
            raise MergeError(f"{label}_READ_FAILED ({e.response['Error']['Code']}): {key}")

    def _stylesheet(self, repo: Optional[str], branch: Optional[str], folder: Optional[str]) -> str:
        if not (repo and branch and folder):
            raise MergeError("DESIGN_SYSTEM_MISSING: design_system_repo, design_system_branch and design_system_folder are required")
        path = stylesheet_path(folder)
        try:
            return _GitHub(self.GITHUB_SECRET_NAME, self.AWS_REGION).get_file(repo.strip(), branch.strip(), path)
        except FileNotFoundError:
            raise MergeError(f"STYLESHEET_NOT_FOUND: {repo}@{branch}:{path}")
        except Exception as e:
            raise MergeError(f"STYLESHEET_READ_FAILED: {type(e).__name__}: {e}")

    # -- entry point -------------------------------------------------------------------------------
    def _run(self, action: str = "merge", folder_name: Optional[str] = None, file_name: str = "wireframes.html",
             source_key: Optional[str] = "", tab_html: Optional[str] = None, tab_label: Optional[str] = None,
             product: Optional[str] = None, language: str = "en", design_system_repo: Optional[str] = None,
             design_system_branch: Optional[str] = None, design_system_folder: Optional[str] = None,
             design_system_name: Optional[str] = None, design_system_version: Optional[str] = None,
             feature_id: Optional[str] = None, before_key: Optional[str] = None,
             summary_key: Optional[str] = None) -> dict:
        try:
            s3 = self._s3()
        except Exception as e:
            return {"status": "FAILED", "reason": f"S3_CLIENT_INIT_FAILED: {e}"}
        try:
            if (action or "merge").strip().lower() == "read":
                return self._read(s3, source_key, feature_id, before_key, summary_key,
                                  design_system_repo, design_system_branch, design_system_folder)
            return self._merge(s3, folder_name, file_name, source_key, tab_html, tab_label, product, language,
                               design_system_repo, design_system_branch, design_system_folder,
                               design_system_name, design_system_version)
        except MergeError as e:
            return {"status": "FAILED", "reason": str(e)}
        except Exception as e:
            return {"status": "FAILED", "reason": f"UNEXPECTED: {type(e).__name__}: {e}"}

    def _merge(self, s3, folder_name, file_name, source_key, tab_html, tab_label, product, language,
               ds_repo, ds_branch, ds_folder, ds_name, ds_version) -> dict:
        if not folder_name or not folder_name.strip("/"):
            raise MergeError("NO_FOLDER: folder_name is required")
        if not tab_html or not tab_label:
            raise MergeError("NO_TAB: tab_html and tab_label are required")
        safe_name = file_name.strip("/").split("/")[-1]
        if not safe_name.endswith(".html"):
            raise MergeError("INVALID_FILE_NAME: must end in .html")
        source_key = (source_key or "").strip().lstrip("/")
        fid = (TAB_OPEN.search(tab_html) or [None, None])[1]

        if source_key:
            source = self._get(s3, source_key, "SOURCE")
            merged, action, order = merge_tab(source, tab_html, tab_label)
            others = [t for t in order if t != fid]
            kept = unchanged_tabs(source, merged, fid)
            if sorted(kept) != sorted(others):
                raise MergeError(f"OTHER_TAB_CHANGED: {sorted(set(others) - set(kept))}")
            ds = None
        else:
            if not product:
                raise MergeError("NO_PRODUCT: product is required to create the prototype")
            css = self._stylesheet(ds_repo, ds_branch, ds_folder)
            h_name, h_version = css_name_version(css)
            name = (ds_name or h_name or "Design system").strip()
            version = (ds_version or h_version or "Not stated").strip()
            merged, order = create_file(product.strip(), (language or "en").strip(), css, name, version, tab_html, tab_label)
            action, kept, ds = "created", [], {"name": name, "version": version, "stylesheet": stylesheet_path(ds_folder)}

        body = merged.encode("utf-8")
        if len(body) > self.MAX_FILE_BYTES:
            raise MergeError(f"FILE_TOO_LARGE: {len(body)} bytes exceeds limit of {self.MAX_FILE_BYTES}")
        key = f"{folder_name.strip('/')}/{safe_name}"
        try:
            s3.put_object(Bucket=self.BUCKET_NAME, Key=key, Body=body, ContentType="text/html; charset=utf-8")
        except ClientError as e:
            raise MergeError(f"S3_UPLOAD_FAILED ({e.response['Error']['Code']}): {e.response['Error']['Message']}")
        out = {
            "status": "SUCCESS", "action": action, "feature_id": fid, "tabs": order, "unchanged_tabs": kept,
            "source_key": source_key or None, "bucket": self.BUCKET_NAME, "key": key,
            "folder": folder_name.strip("/") + "/", "size_bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest(),
            "uploaded_at": datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S"),
        }
        if ds:
            out["design_system"] = ds
        return out

    def _read(self, s3, source_key, feature_id, before_key, summary_key, ds_repo, ds_branch, ds_folder) -> dict:
        if not source_key or not source_key.strip("/"):
            raise MergeError("NO_SOURCE: source_key is required for read")
        source = self._get(s3, source_key, "SOURCE")
        if "<main>" not in source or 'aria-label="Features"' not in source:
            raise MergeError("INVALID_SOURCE: not a tabbed prototype")
        before = self._get(s3, before_key, "BEFORE") if before_key and before_key.strip("/") else None
        css = self._stylesheet(ds_repo, ds_branch, ds_folder) if (ds_repo and ds_branch and ds_folder) else None
        report = inspect_file(source, (feature_id or "").strip() or None, before, css)
        if css is None:
            report["stylesheet_check"] = "not performed: no design system location given"
        if summary_key and summary_key.strip("/"):
            report["summary_md"] = self._get(s3, summary_key, "SUMMARY")
        body = source.encode("utf-8")
        return {"status": "SUCCESS", "action": "read", "source_key": source_key.strip().lstrip("/"),
                "before_key": before_key or None, "size_bytes": len(body),
                "sha256": hashlib.sha256(body).hexdigest(), **report}
