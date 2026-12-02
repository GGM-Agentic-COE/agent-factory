# tool-L0-xray-writer

## 1. Summary

You give the tool a Jira project key, an optional Feature or Story key, and a batch of Manual or Cucumber tests in `tests_json`. It validates the entire batch upfront, creates any needed Manual Xray Preconditions and Manual or Cucumber Xray Tests via Xray Cloud GraphQL, links preconditions to their Tests, and creates a `Relates` Jira issue link from each created Test to the target Story or Feature. It returns a JSON summary containing `status`, `created_count`, `failed_count`, and per-test `results`.

**Key points** (details in [Section 6](#6-nuances)):

- Every test in `tests_json` is validated before Xray authentication or any write call; any `review` entry or invalid test rejects the entire batch with zero creations ([6.1](#61-all-or-nothing-batch-validation)).
- Non-empty `project_key` and `story_key` arguments override per-test values rather than acting as fallbacks ([6.2](#62-top-level-project_key-and-story_key-override-per-test-values)).
- Manual tests require structured `steps` and create/reuse Xray Preconditions, while Cucumber tests require `Scenario:` / `Scenario Outline:` Gherkin with 2-space indented `Given`/`When`/`Then` lines and ignore separate `pre_condition` fields ([6.3](#63-manual-vs-cucumber-formatting-and-preconditions)).
- Execution failures are recorded per test for Xray GraphQL calls without rollback, whereas an uncaught network exception during Jira linking aborts the remaining batch ([6.4](#64-partial-failures-deduplication-and-no-rollback)).

---

## 2. How to use

### 2.1 Calling the tool in aava

*These are sample values. Enter actual values to run tool in AAVA*

**`project_key`**
```
PROJ
```

**`story_key`**
```
PROJ-101
```

**`tests_json`**
```json
[
  {
    "test_case_id": "TC-001",
    "test_representation": "manual",
    "summary": "Verify user login with valid credentials",
    "description": "Confirm registered users can sign in.",
    "pre_condition": "User account exists and is active.",
    "steps": [
      {
        "action": "Enter valid email and password and click Sign In",
        "data": "user@example.com",
        "expected_result": "User is redirected to the dashboard"
      }
    ]
  },
  {
    "test_case_id": "TC-002",
    "test_representation": "cucumber",
    "summary": "Reject login with invalid password",
    "description": "Verify authentication failure handling.",
    "gherkin": "Scenario: Login fails with wrong password\n  Given a registered user on the login page\n  When the user submits an incorrect password\n  Then an invalid credentials error is displayed"
  }
]
```

### 2.2 Calling the tool in an agent

`tests_json` changes on every call and is normally the finalized test suite drafted by an upstream QA/test-generation agent. `project_key` is typically fixed for the workflow, while `story_key` is supplied per Story/Feature call (or both can be passed as `""` when supplied on each test item inside `tests_json`). Jira and Xray credentials and base URLs are loaded from AWS Secrets Manager at module import, so the agent never passes credentials or URLs.

```python
project_key = "{{project_key}}"
story_key = "{{story_key}}"
tests_json = {{validated_tests_json}}
```

---

## 3. Parameters

The tool schema (`XrayJiraCompleteTraceabilitySchema`) exposes three top-level parameters (`project_key`, `story_key`, `tests_json`). All three define Pydantic defaults (`""`, `""`, `"[]"`), though at runtime `tests_json` must resolve to at least one valid test and `project_key` must resolve for every test. The `tests_json[].*` rows below describe fields inside each test object passed to `tests_json`.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| `project_key` | `str` |  | Target Jira project key for the batch, e.g. `PROJ`. Default `""`. When non-empty, overrides `project_key` / `project` inside individual test objects. |
| `story_key` | `str` |  | Jira Feature or Story key to link each created Test to (`Relates`), e.g. `PROJ-101`. Default `""`. When non-empty, overrides `parent_feature_key` / `story_key` inside individual test objects. If empty everywhere, Tests are created without a Jira story link. |
| `tests_json` | `Any` |  | Default `"[]"`. Accepts a JSON string (unwrapped up to twice if double-encoded), a `dict` (single test or wrapper dict with key `tests`, `test_cases`, or `data`), or a `list` of test `dict`s or JSON-encoded test strings. |
| `tests_json[].test_representation` | `str` | ✓ | Alias: `test_type`. Accepted values (case-insensitive): `manual`, `cucumber`, or `gherkin` (mapped to `cucumber`). `review` or any other value fails validation. |
| `tests_json[].summary` | `str` | ✓ | Alias: `title`. Non-empty Jira/Xray Test summary. |
| `tests_json[].project_key` | `str` | ✓* | Alias: `project`. Used only when top-level `project_key` is empty. *Required if top-level `project_key` is `""`. |
| `tests_json[].parent_feature_key` | `str` |  | Alias: `story_key`. Jira Feature or Story key used only when top-level `story_key` is empty. |
| `tests_json[].description` | `str` |  | Alias: `objective`. Test description sent to Jira/Xray. Default `""`. |
| `tests_json[].test_case_id` | `str` |  | Optional caller identifier echoed in `validation_errors` and `"created"` result objects. |
| `tests_json[].pre_condition` | `str`, `list`, or `dict` |  | Aliases: `precondition`, `preconditions`. Used only for `manual` tests to create/link a `Manual` Xray Precondition. A `dict` reads `summary`/`title` and `definition`/`description` (falling back to JSON of the dict); a `list` joins lines with `\n`. Missing `summary` defaults to `"Precondition: <first_line[:77]>"`. |
| `tests_json[].steps` | `str`, `dict`, or `list` | ✓* | *Required when representation is `manual`. JSON string, single step `dict`, or non-empty `list` of step `dict`s. Each step requires non-empty `action` and `expected_result` (alias `result`), plus optional `data` (alias `test_data`, default `""`). |
| `tests_json[].gherkin` | `str` | ✓* | Aliases: `gherkin_definition`, `scenario`. *Required when representation is `cucumber`. Must start with `Scenario:` or `Scenario Outline:` and contain `\n  Given `, `\n  When `, and `\n  Then `. |

---

## 4. Secrets & configuration

| Value | Source | Notes |
|-------|--------|-------|
| Jira API token | AWS Secrets Manager — the secret named in `SECRET_NAME`, key `api_key` | Used as the password in Jira HTTP Basic Authentication. Checked as required at import. |
| Jira account email | AWS Secrets Manager — the secret named in `SECRET_NAME`, key `id` | Used as the username in Jira HTTP Basic Authentication. Reported as `user_email` if missing at import. |
| Jira base URL | AWS Secrets Manager — the secret named in `SECRET_NAME`, key `base_url` or `jira_base_url` | `base_url` takes precedence. Whitespace and trailing `/` are removed; `https://` is added if neither `http://` nor `https://` is present. Reported as `jira_base_url` if missing at import. |
| Xray client ID | AWS Secrets Manager — the secret named in `SECRET_NAME`, key `xray_client_id` | Sent to `/api/v2/authenticate`. Checked as required at import. |
| Xray client secret | AWS Secrets Manager — the secret named in `SECRET_NAME`, key `xray_client_secret` | Sent to `/api/v2/authenticate`. Checked as required at import. |
| Xray base URL | AWS Secrets Manager — the secret named in `SECRET_NAME`, key `xray_base_url` (optional) | Defaults to `https://eu.xray.cloud.getxray.app` when absent or empty. Whitespace and trailing `/` are removed. |
| `SECRET_NAME` | Code — `AWSSecretReaderPodIdentity` | `SETUP-REQUIRED:` must match the name of the secret in your AWS Secrets Manager (`<name-of-secret-in-aws-secrets-manager>`). The secret must be a JSON object. |
| `AWS_REGION` | Code — `AWSSecretReaderPodIdentity` | `SETUP-REQUIRED:` set to `us-east-1` in code. Change it to the AWS region the secret lives in. |
| AWS credentials | Pod Identity (IAM role on the pod) | No AWS keys in code. The role needs `secretsmanager:GetSecretValue` on the secret named in `SECRET_NAME`. |

Before deploying to a new environment, review every value tagged `SETUP-REQUIRED:` in `tool-L0-xray-writer.py`.

---

## 5. Import modules required

| Module | Package | Used for |
|--------|---------|----------|
| `json` | `stdlib` | Parsing the AWS secret, parsing `tests_json` / `steps`, and serializing JSON outputs |
| `time` | `stdlib` | Imported at module level (currently unused) |
| `typing` | `stdlib` | Type hints (`Any`, `Dict`, `List`, `Optional`, `Type`) |
| `boto3` | `boto3` | AWS Secrets Manager client |
| `requests` | `requests` | Xray Cloud REST/GraphQL and Jira REST calls |
| `urllib3` | `urllib3` | Disabling `InsecureRequestWarning` |
| `botocore.exceptions` | `botocore` | Handling `ClientError` from AWS Secrets Manager |
| `crewai.tools` | `crewai` | `BaseTool` base class |
| `pydantic` | `pydantic` | Input schemas (`BaseModel`, `Field`) |

---

## 6. Nuances

### 6.1 All-or-nothing batch validation

Before calling Xray authentication or creating any issue, the tool normalizes `tests_json` (unwrapping up to two JSON-string layers and checking dict wrappers `tests`, `test_cases`, or `data`) and validates every test object. Any test with `test_representation` set to `review`, an unknown representation, a missing `summary`/`title`, a missing `project_key`, invalid manual steps, or invalid Gherkin causes the entire run to fail immediately with `validation_errors` and zero creations. **Do:** filter out `review` tests and verify all required fields in `tests_json` before calling the tool.

### 6.2 Top-level `project_key` and `story_key` override per-test values

Resolution uses `default_project or test.get("project_key") or test.get("project")` and `default_story or test.get("parent_feature_key") or test.get("story_key")`. When non-empty `project_key` or `story_key` arguments are passed at the top level, they override any per-test values across the whole batch. If no story key resolves at either level, Tests are still created in Xray with `story_link: null`. **Do:** pass `project_key=""` and/or `story_key=""` when a single batch targets multiple projects or multiple parent stories.

### 6.3 Manual vs Cucumber formatting and preconditions

Manual tests require `steps` with non-empty `action` and `expected_result` (or `result`); if `pre_condition` is supplied, the tool creates a separate `Manual` Xray Precondition issue (cached in-memory by exact `definition` within the same invocation) and links it via `addPreconditionsToTest`. Cucumber tests require `gherkin` starting with `Scenario:` or `Scenario Outline:` and containing the exact substrings `"\n  Given "`, `"\n  When "`, and `"\n  Then "` (newline followed by two spaces); any `pre_condition` field on a Cucumber test is ignored during creation so the Gherkin stays unchanged. **Do:** indent Cucumber `Given`/`When`/`Then` lines by exactly two spaces and keep starting state inside the Gherkin for Cucumber tests.

### 6.4 Partial failures, deduplication, and no rollback

Once validation passes, tests are processed sequentially with single-attempt POST requests (`_post_once`, no automatic retries). If `createPrecondition` or `createTest` returns a non-200 status, GraphQL `errors`, or an unexpected body, that item is recorded as `"failed"` and the loop continues; an already-created Precondition is not rolled back if `createTest` fails. If Jira `issueLink` returns a non-201 HTTP status, the Test stays `"created"` with the error text in `story_link`, whereas an uncaught network exception inside `_jira_link` aborts the remaining batch and returns only a top-level `"failed"` JSON error. The tool never checks Jira or Xray for previously created tests, so re-running creates duplicates. **Do:** check every entry in `results` (including `precondition_link` and `story_link`) and query Xray/Jira before re-running partial or aborted batches.

---

## 7. Appendix

### 7.1 API workflow

| Step | API call | Purpose |
|------|----------|---------|
| 1 | `secretsmanager:GetSecretValue` (once, at module import) | Read `api_key`, `id`, `base_url`/`jira_base_url`, `xray_client_id`, `xray_client_secret`, and optional `xray_base_url` |
| 2 | `POST {xray_base_url}/api/v2/authenticate` (once per invocation, after validation) | Exchange `xray_client_id` and `xray_client_secret` for an Xray Cloud Bearer token |
| 3 | `POST {xray_base_url}/api/v2/graphql` — `createPrecondition` (per unique `definition` on `manual` tests) | Create a `Manual` Xray Precondition issue and cache its `key` and `issueId` |
| 4 | `POST {xray_base_url}/api/v2/graphql` — `createTest` (once per test) | Create a `Manual` (with `steps`) or `Cucumber` (with `gherkin`) Xray Test issue |
| 5 | `POST {xray_base_url}/api/v2/graphql` — `addPreconditionsToTest` (per `manual` test with a precondition) | Link the Precondition issue to the newly created Xray Test |
| 6 | `POST {jira_base_url}/rest/api/2/issueLink` (per created Test with a resolved story key) | Link `test_key` (`inwardIssue`) to `story_key` (`outwardIssue`) using link type `Relates` |

### 7.2 Returns

**Success**
```json
{
  "status": "success",
  "created_count": 2,
  "failed_count": 0,
  "results": [
    {
      "summary": "Verify user login with valid credentials",
      "test_case_id": "TC-001",
      "status": "created",
      "test_key": "PROJ-210",
      "test_type": "Manual",
      "precondition_key": "PROJ-209",
      "precondition_link": "linked",
      "story_link": "Linked PROJ-210 to PROJ-101"
    },
    {
      "summary": "Reject login with invalid password",
      "test_case_id": "TC-002",
      "status": "created",
      "test_key": "PROJ-211",
      "test_type": "Cucumber",
      "precondition_key": null,
      "precondition_link": null,
      "story_link": "Linked PROJ-211 to PROJ-101"
    }
  ]
}
```
`status` is `"success"` when `failed_count == 0`, `"partial"` when both created and failed counts are non-zero, or `"failed"` when `created_count == 0`. `precondition_link` is `"linked"`, `"failed"`, or `null`. `story_link` is `"Linked <test_key> to <story>"`, `"Link failed HTTP <status>: <text>"`, or `null`.

**Error**
```json
{
  "status": "failed",
  "error": "Batch validation failed No tests were created",
  "validation_errors": [
    {
      "index": 1,
      "test_case_id": "TC-001",
      "error": "Cucumber gherkin is missing required keywords: ['Given']"
    }
  ],
  "results": []
}
```
```json
{
  "status": "partial",
  "created_count": 1,
  "failed_count": 1,
  "results": [
    {
      "summary": "Test with bad precondition",
      "status": "failed",
      "stage": "create_precondition",
      "error": "HTTP 400: ..."
    },
    {
      "summary": "Test with GraphQL failure",
      "test_type": "Manual",
      "status": "failed",
      "stage": "create_test",
      "error": [{"message": "..."}]
    }
  ]
}
```

| Error | Cause | Fix |
|-------|-------|-----|
| `{"status": "failed", "error": "No valid tests found", "results": []}` | `tests_json` is empty, unparseable, or contains no test dicts | Pass a non-empty JSON list/dict or valid JSON string of test objects |
| `Batch validation failed No tests were created` (`test_representation review cannot be published`) | One or more tests have `test_representation` / `test_type` set to `review` | Exclude or finalize `review` test cases before calling the tool |
| `Batch validation failed No tests were created` (`test_representation must be manual or cucumber`) | `test_representation` / `test_type` is missing or unsupported | Set `test_representation` to `manual`, `cucumber`, or `gherkin` |
| `Batch validation failed No tests were created` (`Test is missing summary or title`) | Neither `summary` nor `title` is non-empty | Provide `summary` (or `title`) on every test |
| `Batch validation failed No tests were created` (`Test '<summary>' is missing project_key`) | Top-level `project_key` and per-test `project_key` / `project` are all empty | Supply `project_key` at the top level or on each test |
| `Batch validation failed No tests were created` (Manual step errors) | `steps` is invalid JSON, not a list/dict, empty, not an object, or missing `action` / `expected_result` (`result`) | Supply a non-empty `steps` list where every step has `action` and `expected_result` |
| `Batch validation failed No tests were created` (Gherkin errors) | `gherkin` is empty, does not start with `Scenario:` / `Scenario Outline:`, or lacks `\n  Given `, `\n  When `, or `\n  Then ` | Format Gherkin starting with `Scenario:` or `Scenario Outline:` and 2-space indented `Given`/`When`/`Then` lines |
| `{"status": "failed", "error": "Xray authentication failed HTTP <status>: <text>", "results": []}` | Xray rejected `xray_client_id` / `xray_client_secret` or wrong `xray_base_url` | Verify Xray credentials and `xray_base_url` in the secret |
| `results[].stage = "create_precondition"` (`HTTP <status>` / GraphQL `errors` / `Unexpected Xray response`) | Xray rejected `createPrecondition` or omitted `key` | Inspect `error`, verify project permissions and Precondition issue type in Jira/Xray |
| `results[].stage = "create_test"` (`HTTP <status>` / GraphQL `errors` / `Unexpected Xray response`) | Xray rejected `createTest` or omitted `key` | Inspect `error`, verify project key, Test issue type, and payload formatting |
| `results[].precondition_link = "failed"` | `addPreconditionsToTest` returned non-200 or GraphQL `errors` | Link `precondition_key` to `test_key` manually in Xray |
| `results[].story_link = "Link failed HTTP <status>: <text>"` | Jira `/rest/api/2/issueLink` returned non-201 (e.g., invalid `story_key`, missing `Link issues` permission, or missing `Relates` link type) | Verify `story_key`, Jira permissions, and `Relates` link type; link manually |
| `{"status": "failed", "error": "<exception>", "results": []}` | Unhandled exception (e.g., network/timeout error in Xray auth or Jira `_jira_link`) | Check network access and endpoint URLs; inspect Xray/Jira before re-running |
| `RuntimeError: Error retrieving secret: ...` / `RuntimeError: Unexpected error: ...` / `RuntimeError: Secret '...' is missing keys: [...]` | Secret could not be read, was not a JSON object, or missed required keys at module import | Fix `SECRET_NAME`, `AWS_REGION`, Pod Identity IAM permissions, and secret keys |

### 7.3 Known limitations

- Create-and-link only: cannot read, update, execute, transition, unlink, or delete Xray Tests, Preconditions, or Jira issues.
- Supports only `Manual` (step-based) and `Cucumber` (Gherkin) test types; `Generic` Xray tests and `review` items are not supported.
- Creates Xray Preconditions only for `Manual` tests (not `Cucumber` tests), and always uses `preconditionType: "Manual"`.
- Sets only Jira `project`, `summary`, and `description` on created issues; does not set labels, priority, assignee, components, or custom fields.
- Creates at most one `"Relates"` Jira issue link per Test (to `story_key` / `parent_feature_key`); other link types and parent fields are not supported.
- Credentials and Jira/Xray base URLs cannot be supplied or overridden via tool parameters.
- Does not check Jira or Xray for existing Tests/Preconditions across calls (only deduplicates identical precondition definitions within one batch).

### 7.4 Security & resilience

**Security**
- Jira and Xray credentials and base URLs are loaded once at module import from AWS Secrets Manager via Pod Identity; none can be passed in tool inputs.
- TLS certificate verification is disabled (`verify=False`) on all `requests.post` calls to Xray and Jira, and `urllib3` `InsecureRequestWarning` is suppressed at import time.
- No separate stdout or file logging is performed, though raw HTTP error bodies and GraphQL error objects are returned in `results` / `error`. Credentials and bearer tokens are not returned.

**Resilience**

| Concern | Current state | Recommendation |
|---------|---------------|----------------|
| Timeout | Explicit scalar timeouts are configured: `30`s for Xray auth and Jira `issueLink`, `60`s for Xray GraphQL calls (`_post_once`). | Use explicit `(connect, read)` timeouts (e.g., `(5, 30)`) across all HTTP calls. |
| Retry | None; `_post_once` intentionally does not retry mutations to avoid duplicate issues, and `_jira_link` makes a single request. | Keep create mutations single-attempt unless idempotency checks are added; handle transient 429/5xx on auth or linking carefully. |
| Concurrency | Tests run sequentially in a single loop, reusing one Xray bearer token and an in-call precondition cache per invocation. | Keep sequential execution or add bounded concurrency with thread-safe precondition caching and rate-limit handling. |
| Input validation | Full pre-flight batch validation (`normalize_tests` and `validate_test`) rejects malformed payloads and `review` items before any write; project and story keys are not regex-checked, and `_jira_link` exceptions are not isolated per test. | Validate Jira project/story key formats during pre-flight validation, catch `_jira_link` exceptions per test, and enable `verify=True`. |
