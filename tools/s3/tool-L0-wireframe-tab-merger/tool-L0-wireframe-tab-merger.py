import hashlib
import re
from datetime import datetime, timezone
from typing import List, Optional, Tuple, Type

import boto3
from botocore.exceptions import ClientError
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


# ----------------------------------------------------------------------------------------------------
# Pure merge logic (no I/O). A product prototype (wireframes.html) holds one
# <section class="wf-tab" id="F-…"> per feature inside <main>, in feature-id order, and one link per tab in
# <nav aria-label="Features">. merge_tab() puts one feature's tab into it: replaces the tab with the same id,
# or inserts it in feature-id order, and adds or updates its tab-bar link. Every other byte is kept.
# ----------------------------------------------------------------------------------------------------

TAB_OPEN = re.compile(r'<section class="wf-tab" id="(F-[0-9]+\.[0-9]+)"')
FEATURE_ID = re.compile(r"^F-[0-9]+\.[0-9]+$")


class MergeError(Exception):
    """Raised with a reason code the tool returns as {status: FAILED, reason}."""


def _feature_key(fid: str) -> Tuple[int, int]:
    a, b = fid[2:].split(".")
    return int(a), int(b)


def _section_end(text: str, start: int) -> int:
    """Index just past the </section> that closes the <section …> opening at `start` (nesting-aware)."""
    depth, i = 0, start
    tag = re.compile(r"<section\b|</section>")
    for m in tag.finditer(text, start):
        depth += 1 if m.group(0).startswith("<section") else -1
        if depth == 0:
            return m.end()
        i = m.end()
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
        else:
            if tabs:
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
    link = f'    <a href="#{fid}">{tab_label}</a>'
    existing = re.search(rf'[ \t]*<a href="#{re.escape(fid)}">[^<]*</a>', nav)
    if existing:
        nav = nav[: existing.start()] + link + nav[existing.end():]
    else:
        links = list(re.finditer(r'[ \t]*<a href="#(F-[0-9]+\.[0-9]+)">[^<]*</a>\n', nav))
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


def unchanged_tabs(before: str, after: str, fid: str) -> List[str]:
    """Ids of the other tabs whose bytes are identical before and after (all of them, by construction)."""
    b = {t[0]: before[t[1]:t[2]] for t in _tabs(before)}
    a = {t[0]: after[t[1]:t[2]] for t in _tabs(after)}
    return [k for k in b if k != fid and a.get(k) == b[k]]


# ----------------------------------------------------------------------------------------------------
# Tool
# ----------------------------------------------------------------------------------------------------

class WireframeTabMergeSchema(BaseModel):
    """Input schema for WireframeTabMerger."""
    folder_name: str = Field(..., description="Folder (prefix) to write the merged file into: the run folder <Product>/<workflow_execution_id>.")
    file_name: str = Field("wireframes.html", description="Name of the merged file. Default wireframes.html.")
    source_key: str = Field(..., description="Full S3 key of the product prototype to merge into, e.g. 'HarvestLink/wf-…/wireframes-evaluated.html'.")
    tab_html: str = Field(..., description="Exactly one <section class=\"wf-tab\" id=\"F-…\"> … </section>: this feature's whole tab.")
    tab_label: str = Field(..., description="Tab-bar link text, e.g. 'F-01.4 · Producer-attested allergen declarations'.")


class WireframeTabMerger(BaseTool):
    """
    Merges one feature's tab into a product's wireframes.html in S3: reads the source file, replaces the tab with
    the same feature id or inserts it in feature-id order, adds or updates its tab-bar link, and writes the result
    to the given folder. Other tabs, the head, the stylesheet and the chrome are copied byte for byte.
    Authentication is via Pod Identity; no credentials are passed in code.
    """
    name: str = "Wireframe Tab Merger"
    description: str = (
        "Puts one feature's tab into the product's wireframes.html: reads source_key from S3, replaces or inserts the "
        "tab with the feature id of tab_html, updates the tab bar, and writes the merged file to folder_name/file_name. "
        "Never changes another feature's tab."
    )
    args_schema: Type[BaseModel] = WireframeTabMergeSchema

    # SETUP-REQUIRED: the same bucket tool-L0-s3-writer and tool-L0-s3-files-reader use
    BUCKET_NAME: str = "<your-s3-bucket-name>"
    # SETUP-REQUIRED: the AWS region that bucket lives in
    AWS_REGION: str = "us-east-1"

    MAX_FILE_BYTES: int = 1_000_000

    def _run(self, folder_name: str, source_key: str, tab_html: str, tab_label: str, file_name: str = "wireframes.html") -> dict:
        try:
            s3 = boto3.client("s3", region_name=self.AWS_REGION)
        except Exception as e:
            return {"status": "FAILED", "reason": f"S3_CLIENT_INIT_FAILED: {e}"}

        source_key = source_key.strip().lstrip("/")
        if not source_key:
            return {"status": "FAILED", "reason": "NO_SOURCE: source_key is empty; the first feature writes the file with tool-L0-s3-writer"}
        safe_name = file_name.strip("/").split("/")[-1]
        if not safe_name.endswith(".html"):
            return {"status": "FAILED", "reason": "INVALID_FILE_NAME: must end in .html"}

        try:
            obj = s3.get_object(Bucket=self.BUCKET_NAME, Key=source_key)
            source = obj["Body"].read().decode("utf-8")
        except ClientError as e:
            code = e.response["Error"]["Code"]
            return {"status": "FAILED", "reason": f"SOURCE_READ_FAILED ({code}): {source_key}"}
        except Exception as e:
            return {"status": "FAILED", "reason": f"SOURCE_READ_FAILED: {e}"}

        try:
            merged, action, order = merge_tab(source, tab_html, tab_label)
        except MergeError as e:
            return {"status": "FAILED", "reason": str(e)}

        fid = TAB_OPEN.search(tab_html).group(1)
        others = [t for t in order if t != fid]
        kept = unchanged_tabs(source, merged, fid)
        if sorted(kept) != sorted(others):
            return {"status": "FAILED", "reason": f"OTHER_TAB_CHANGED: {sorted(set(others) - set(kept))}"}

        body = merged.encode("utf-8")
        if len(body) > self.MAX_FILE_BYTES:
            return {"status": "FAILED", "reason": f"FILE_TOO_LARGE: {len(body)} bytes exceeds limit of {self.MAX_FILE_BYTES}"}

        key = f"{folder_name.strip('/')}/{safe_name}"
        try:
            s3.put_object(Bucket=self.BUCKET_NAME, Key=key, Body=body, ContentType="text/html; charset=utf-8")
        except ClientError as e:
            return {"status": "FAILED", "reason": f"S3_UPLOAD_FAILED ({e.response['Error']['Code']}): {e.response['Error']['Message']}"}
        except Exception as e:
            return {"status": "FAILED", "reason": f"S3_UPLOAD_FAILED: {e}"}

        return {
            "status": "SUCCESS",
            "action": action,
            "feature_id": fid,
            "tabs": order,
            "unchanged_tabs": kept,
            "source_key": source_key,
            "bucket": self.BUCKET_NAME,
            "key": key,
            "folder": folder_name.strip("/") + "/",
            "size_bytes": len(body),
            "sha256": hashlib.sha256(body).hexdigest(),
            "uploaded_at": datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S"),
        }
