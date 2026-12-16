import hashlib
import json
import re
from typing import Any, Dict, Type

import boto3
import requests
from botocore.exceptions import ClientError
from crewai.tools import BaseTool
from pydantic import BaseModel, Field


class AWSSecretReaderPodIdentitySchema(BaseModel):
    """Input schema for AWSSecretReaderPodIdentity. """
    pass


class AWSSecretReaderPodIdentity(BaseTool):
    """
    AWSSecretReaderPodIdentity - Reads a AWS Secret using Pod Identity
    and returns the full key-value dict.
    """
    name: str = "AWS Secret Reader with Pod Identity"
    description: str = "Reads a fixed AWS Secret (set in code) using Pod Identity, and returns all key-value pairs as a dict."
    args_schema: Type[BaseModel] = AWSSecretReaderPodIdentitySchema

    # Review every line tagged "SETUP-REQUIRED:" below before deploying this tool to a new environment or client.
    # SETUP-REQUIRED: must match the secret name created in your AWS Secrets Manager (the Confluence writer's secret)
    SECRET_NAME: str = "<name-of-secret-in-aws-secrets-manager>"

    def _run(self) -> Dict[str, Any]:
        try:
            # SETUP-REQUIRED: AWS region where that secret lives (us-east-1 or us-east-2 depending on deployment)
            client = boto3.client('secretsmanager', region_name='us-east-1')
            get_secret_value_response = client.get_secret_value(SecretId=self.SECRET_NAME)
            secret_string = get_secret_value_response.get('SecretString', '{}')
            secret_dict = json.loads(secret_string)

            if not isinstance(secret_dict, dict):
                raise ValueError(f"Secret value is not a JSON object: {secret_dict}")

            return secret_dict

        except ClientError as e:
            raise RuntimeError(f"Error retrieving secret: {str(e)}")
        except Exception as ex:
            raise RuntimeError(f"Unexpected error: {str(ex)}")


secrets = AWSSecretReaderPodIdentity()._run()

# Secrets retrieved from AWS Secrets Manager
# SETUP-REQUIRED: these three key names must match the keys in the secret JSON
api_key = secrets.get("api_key")
user_email = secrets.get("id")
base_url = secrets.get("confluence_base_url")

_TIMEOUT = 60
_CONTENT_TYPES = {".html": "text/html", ".htm": "text/html", ".md": "text/markdown", ".pdf": "application/pdf",
                  ".png": "image/png", ".svg": "image/svg+xml", ".json": "application/json", ".css": "text/css"}


def _explain(status):
    """Add a hint for common authorisation failures."""
    if status == 401:
        return ("\nHint: 401 means the token was rejected. Check the email, the API token, and that "
                "confluence_base_url is the api.atlassian.com/ex/confluence/<cloudId>/wiki address.")
    if status == 403:
        return ("\nHint: 403 means a missing scope or Confluence permission. This tool needs "
                "write:confluence-file and write:confluence-content plus classic read scopes, and space "
                "permission to add attachments.")
    return ""


def _space_of_content(api, auth, content_id):
    """Return the space key of a page or folder id, or None."""
    r = requests.get(f"{api}/rest/api/content/{content_id}", auth=auth,
                     headers={"Accept": "application/json"}, params={"expand": "space"}, timeout=_TIMEOUT)
    if r.status_code == 200:
        return r.json().get("space", {}).get("key")
    if r.status_code not in (400, 404):
        r.raise_for_status()
    return None


def _resolve_space(api, auth, target):
    """Same forms as tool-L0-confluence-writer: 'ENG', 'ENG/123456789' or a folder id '123456789' -> space key."""
    target = target.strip()
    explicit = re.match(r"^([^/\s]+)/(\d+)$", target)
    if explicit:
        return explicit.group(1)
    if not target.isdigit():
        return target
    return _space_of_content(api, auth, target) or target


def _link_paragraph(file_name, label):
    return ('<p data-attached-file="' + file_name + '"><strong>' + label + ':</strong> '
            '<ac:link><ri:attachment ri:filename="' + file_name + '" /><ac:plain-text-link-body><![CDATA['
            + file_name + ']]></ac:plain-text-link-body></ac:link> (attached to this page; download it and open '
            'it in a browser)</p>')


class ConfluenceAttachFromS3Schema(BaseModel):
    """Input schema for ConfluenceAttachFromS3."""
    s3_key: str = Field(..., description="Full S3 key of the file to attach, e.g. 'HarvestLink/wf-…/wireframes.html'. Copied byte for byte; its content never passes through the agent.")
    title: str = Field(..., description="Exact title of the existing Confluence page to attach the file to, e.g. 'HarvestLink-wireframes-F-01.1'.")
    space_key: str = Field(..., description="The page's space: a space key ('ENG'), a folder id ('123456789') or 'ENG/123456789', as for tool-L0-confluence-writer.")
    file_name: str = Field("", description="Name the attachment gets on the page. Empty → the S3 key's file name. An existing attachment with this name gets a new version.")
    link_label: str = Field("Clickable prototype", description="Label of the one link line the tool puts at the top of the page (only once; never duplicated). Empty → no link line.")


class ConfluenceAttachFromS3(BaseTool):
    """
    Attaches a file from S3 to an existing Confluence page, server side: the agent passes only the S3 key, the page
    title and the space, never the file's content. A file already attached under the same name gets a new version.
    Optionally puts one link to the attachment at the top of the page.
    S3 is read via Pod Identity; Confluence uses the same secret as tool-L0-confluence-writer.
    """
    name: str = "Confluence Attach From S3"
    description: str = (
        "Copies a file from S3 onto an existing Confluence page as an attachment (a new version if the name exists) "
        "and adds one link to it at the top of the page. Takes the S3 key, the page title and the space; the file's "
        "content is never returned."
    )
    args_schema: Type[BaseModel] = ConfluenceAttachFromS3Schema

    # SETUP-REQUIRED: the same bucket tool-L0-s3-writer and tool-L0-wireframe-tab-merger use
    BUCKET_NAME: str = "<your-s3-bucket-name>"
    # SETUP-REQUIRED: the AWS region that bucket lives in
    AWS_REGION: str = "us-east-1"

    MAX_FILE_BYTES: int = 10_000_000

    def _run(self, s3_key: str, title: str, space_key: str, file_name: str = "",
             link_label: str = "Clickable prototype") -> dict:
        s3_key = (s3_key or "").strip().lstrip("/")
        if not s3_key:
            return {"status": "FAILED", "reason": "NO_S3_KEY: s3_key is empty"}
        if not (title or "").strip():
            return {"status": "FAILED", "reason": "NO_TITLE: title is empty"}
        if not (space_key or "").strip():
            return {"status": "FAILED", "reason": "NO_SPACE_KEY: space_key is empty"}
        name = (file_name or "").strip().strip("/").split("/")[-1] or s3_key.split("/")[-1]
        if not re.match(r"^[A-Za-z0-9._ -]+$", name):
            return {"status": "FAILED", "reason": f"INVALID_FILE_NAME: {name}"}

        # 1. the file, from S3
        try:
            s3 = boto3.client("s3", region_name=self.AWS_REGION)
            obj = s3.get_object(Bucket=self.BUCKET_NAME, Key=s3_key)
            body = obj["Body"].read()
        except ClientError as e:
            return {"status": "FAILED", "reason": f"S3_READ_FAILED ({e.response['Error']['Code']}): {s3_key}"}
        except Exception as e:
            return {"status": "FAILED", "reason": f"S3_READ_FAILED: {e}"}
        if len(body) > self.MAX_FILE_BYTES:
            return {"status": "FAILED", "reason": f"FILE_TOO_LARGE: {len(body)} bytes exceeds {self.MAX_FILE_BYTES}"}

        api = base_url.rstrip("/")
        auth = (user_email, api_key)
        try:
            # 2. the page, by title
            space = _resolve_space(api, auth, space_key)
            found = requests.get(f"{api}/rest/api/content", auth=auth, headers={"Accept": "application/json"},
                                 params={"spaceKey": space, "title": title.strip(), "expand": "body.storage,version"},
                                 timeout=_TIMEOUT)
            found.raise_for_status()
            results = found.json().get("results", [])
            if not results:
                return {"status": "FAILED", "reason": f"PAGE_NOT_FOUND: no page titled '{title.strip()}' in space {space}"}
            page = results[0]
            page_id = page["id"]

            # 3. the attachment: PUT creates it, or adds a new version when the name exists
            ext = "." + name.rsplit(".", 1)[-1].lower() if "." in name else ""
            ctype = _CONTENT_TYPES.get(ext, "application/octet-stream")
            up = requests.put(
                f"{api}/rest/api/content/{page_id}/child/attachment",
                auth=auth,
                headers={"X-Atlassian-Token": "no-check", "Accept": "application/json"},
                files={"file": (name, body, ctype)},
                data={"minorEdit": "true"},
                timeout=_TIMEOUT,
            )
            up.raise_for_status()
            att = (up.json().get("results") or [up.json()])[0]
            att_version = att.get("version", {}).get("number")
            download = att.get("_links", {}).get("download", "")

            # 4. one link line at the top of the page, only if it is not there yet
            link_added = False
            if (link_label or "").strip():
                existing = page.get("body", {}).get("storage", {}).get("value", "")
                marker = 'data-attached-file="' + name + '"'
                if marker not in existing and ('ri:filename="' + name + '"') not in existing:
                    version = page.get("version", {}).get("number", 1)
                    upd = requests.put(
                        f"{api}/rest/api/content/{page_id}", auth=auth,
                        headers={"Accept": "application/json", "Content-Type": "application/json"},
                        json={"type": "page", "title": page["title"], "space": {"key": space},
                              "version": {"number": version + 1, "minorEdit": True},
                              "body": {"storage": {"value": _link_paragraph(name, link_label.strip()) + existing,
                                                   "representation": "storage"}}},
                        timeout=_TIMEOUT,
                    )
                    upd.raise_for_status()
                    link_added = True

            return {
                "status": "SUCCESS",
                "page_id": page_id,
                "title": page["title"],
                "space_key": space,
                "file_name": name,
                "attachment_id": att.get("id"),
                "attachment_version": att_version,
                "action": "created" if att_version in (None, 1) else "new_version",
                "link_added": link_added,
                "download_path": download,
                "s3_key": s3_key,
                "size_bytes": len(body),
                "sha256": hashlib.sha256(body).hexdigest(),
            }
        except requests.RequestException as e:
            resp = getattr(e, "response", None)
            status = resp.status_code if resp is not None else None
            detail = (resp.text[:300] if resp is not None else "")
            return {"status": "FAILED", "reason": f"CONFLUENCE_ERROR ({status}): {e} {detail}{_explain(status)}"}
        except Exception as e:
            return {"status": "FAILED", "reason": f"UNEXPECTED: {type(e).__name__}: {e}"}
