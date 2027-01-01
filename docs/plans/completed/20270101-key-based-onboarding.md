# Key-based AWS account onboarding

## Overview
- Add `hava_create_aws_key_source`: connect a new AWS account to Hava using an IAM user's access keys (`AWS::Keys`).
- The keys are read by the server from a local AWS credentials file, by default the standard `~/.aws/credentials`, which the user says is the usual source. They are never tool arguments, and this tool's output contains neither value. Known limit: Hava itself reports the access key ID (an identifier, not the secret) as a source's `info`, so the existing `hava_get_source` / `hava_list_sources` may show it later; the secret key is never returned.
- `hava_create_source` (cross-account role) is unchanged and stays the recommended method.

## Context (from discovery)
- `src/hava_mcp/tools/sources.py`: source tools, `_credential_body`, `_source_result`. `POST /sources` accepts `{name, type: "AWS::Keys", access_key, secret_key, project_id?}` (`reference/hava-openapi-1.1.6.json`, `SourcesAWSKey`).
- `src/hava_mcp/client.py`: `_error_details` copies up to 500 chars of Hava's error body into the error text, so an echoed key would leak.
- `src/hava_mcp/app.py`: `handle_errors` returns `str(exc)` for any exception. `configparser` parse errors quote the offending line, so they must never reach it.
- `tests/test_new_tools.py`: `test_create_source_has_no_secret_parameters` pins the existing tool's schema; it must keep passing unmodified.
- Tool count (47 -> 48; read-only stays 19) is stated in tests, docs and manifests.
- `scripts/check_skill.py` rule 5: a backticked lowercase token in `SKILL.md` must be a real tool parameter, so do not backtick `aws_access_key_id` and similar there.

## Development Approach
- **testing approach**: TDD. Watch each test fail for the expected reason before implementing.
- Complete each task, with the full suite passing, before the next. Never run tests in parallel.
- Run tests with `.venv/bin/python -m pytest -q` from the worktree root.
- Do not change existing tools' behaviour or parameters.
- Implementation tasks do not bump, tag, build or push; the user later asked for a 0.5.0 release in the same branch.

## Testing Strategy
- Unit tests with `respx` and `tmp_path` only; never read the real `~/.aws`.
- Fake keys must not match secret scanners (no `AKIA` + 16 chars). Use values such as `test-access-id` and `test/secret+value`.

## Progress Tracking
- Mark items `[x]` when done; prefix new tasks with ➕ and blockers with ⚠️.

## Solution Overview
- **Separate tool**, not extra parameters on `hava_create_source`: each tool keeps a clear required set and the existing no-secret guard stays intact.
- **File only, no env var**: Codex does not pass the shell environment to the server, and the Claude packages forward only declared variables.
- **`credentials_file` defaults to `~/.aws/credentials`; `profile` is required**: the standard file is the common case (user decision), but the profile is never guessed, because a silent `default` could hand over unrelated admin keys. The tool description tells the model to confirm the profile with the user.
- **Temporary credentials rejected**: Hava's API has no session token field, so they would fail once expired.

## Technical Details
Tool parameters: `name` (required), `profile` (required), `credentials_file` (optional, default `~/.aws/credentials`), `project_id` (optional), `response_format`.
Annotations: title "Connect an AWS account via access keys", `read_only=False`, `idempotent=False`.

Helper in `sources.py`: `_read_aws_keys(credentials_file: str, profile: str) -> dict[str, str]`, returning `access_key` and `secret_key`.
- `Path(...).expanduser()`; must be a regular file (`is_file()`) of at most 64 KiB (guards against a wrong path). Both calls sit inside the guarded block.
- Read as `utf-8-sig`; parse with `configparser.RawConfigParser(default_section=...)`, using a `default_section` name that cannot occur so `[DEFAULT]` values are not inherited.
- Catch `OSError`, `RuntimeError` (from `expanduser`), `UnicodeDecodeError`, `configparser.Error` and raise a fixed-text `HavaError` after the `except` block has ended, so it has no `__cause__` or `__context__`. Messages may name the path and profile, never file content.
- Missing profile, missing or blank `aws_access_key_id` / `aws_secret_access_key`, or a non-blank `aws_session_token` each raise a specific `HavaError`. The missing-key message says the profile needs static access keys (SSO, assume-role and `credential_process` profiles have none) and points to the cross-account role.
- Reject key values containing whitespace: `configparser` silently joins indented continuation lines into the value.

Client: `HavaClient.request(..., redact: Sequence[str] = ())`. `_error_details` / `_describe_error` replace every non-empty redact value with `[redacted]` **before** the 500-char truncation, so a key cut by the limit cannot partly leak. When redact values are given and the error body is not JSON, the body is omitted (`response body omitted`), because it could echo a value in any encoding. Default behaviour is unchanged.

Flow: read keys -> `_credential_body("AWS::Keys", keys, require_all=True)` -> add `name`, `type`, optional `project_id` -> `POST /sources` with `redact` -> `_source_result` -> `render_source_detail` / JSON -> replace both key values with `[redacted]` in the rendered text (covers `info`, the `name` fallback and nested values).

## What Goes Where
- **Implementation Steps**: code, tests and docs in this repo.
- **Post-Completion**: live check against a real Hava account, release.

## Implementation Steps

### Task 1: Redact secrets from API error text

**Files:**
- Modify: `src/hava_mcp/client.py`
- Modify: `tests/test_client.py`

- [x] write failing tests: a 422 JSON body and a plain-text body echoing a redact value yield `[redacted]`; a value straddling the 500-char limit does not partly leak; a non-JSON body is omitted whatever encoding it echoes the value in
- [x] write a test that error text is unchanged when `redact` is not passed
- [x] add the `redact` keyword to `request` and apply it before truncation
- [x] run the full test suite - must pass before task 2

### Task 2: Read a key pair from an AWS credentials file

**Files:**
- Modify: `src/hava_mcp/tools/sources.py`
- Modify: `tests/test_new_tools.py`

- [x] write failing tests for `_read_aws_keys`: picks the named profile among several; expands `~` (with `HOME` set to `tmp_path`); keeps `%`, `/` and `+` in values
- [x] write failing tests for errors: missing file, directory, oversized file, non-UTF-8, malformed line, duplicate section, unknown profile, missing or blank key, session token present, indented continuation line after a key, `[DEFAULT]` not inherited
- [x] assert in the malformed cases that no file content appears in the message and `__cause__` is `None`
- [x] implement `_read_aws_keys`
- [x] run the full test suite - must pass before task 3

### Task 3: Add the `hava_create_aws_key_source` tool

**Files:**
- Modify: `src/hava_mcp/tools/sources.py`
- Modify: `tests/test_new_tools.py`
- Modify: `tests/test_tools.py`
- Modify: `tests/test_read_only_mode.py`
- Modify: `tests/test_stdio_protocol.py`

- [x] write failing tests: exact `POST /sources` body with and without `project_id`; neither key appears in markdown or JSON output, with the mock returning the access key ID in both `info` and `name` and no `display_name`
- [x] write a failing test: omitting `credentials_file` reads `~/.aws/credentials` under a `HOME` set to `tmp_path`
- [x] write failing tests: a 422 echoing both keys leaks neither; a bad file makes no HTTP request
- [x] write a failing schema test: properties are exactly `name`, `profile`, `credentials_file`, `project_id`, `response_format`, with only `name` and `profile` required
- [x] add the tool to the expected names in `tests/test_tools.py`; set the full count to 48 in `tests/test_read_only_mode.py` and `tests/test_stdio_protocol.py`, and assert the tool is hidden in read-only mode
- [x] implement the tool; its docstring recommends the cross-account role, asks for a dedicated read-only IAM user, and says never to paste keys into the chat
- [x] update the module docstring, and the `hava_create_source` docstring to point to the new tool instead of the Hava UI for AWS keys (Azure and GCP still need the UI)
- [x] correct the `hava_update_source_credentials` docstring, which wrongly says `hava_create_source` has the same secret caveat
- [x] run the full test suite - must pass before task 4

### Task 4: Update docs, skill and manifests

**Files:**
- Modify: `scripts/gen_tools_reference.py`
- Modify (generated): `skills/hava-diagrams/references/tools.md`
- Modify: `skills/hava-diagrams/SKILL.md`
- Modify: `README.md`, `packaging/plugin/README.md`, `packaging/codex/README.md`
- Modify: `packaging/codex/plugin.json`, `packaging/mcpb/manifest.json`
- Modify: `packaging/BUILD_NOTES.md`

- [x] add the tool to the "Cloud sources" group and regenerate `tools.md` with `.venv/bin/python scripts/gen_tools_reference.py`
- [x] `SKILL.md`: bump `version` to 4, count to 48, add the tool to the chooser table and the secrets section (role preferred; uses an existing profile in the user's AWS credentials file; ask which profile; never ask for, open or print the keys)
- [x] correct the data and secrets statements: `packaging/plugin/README.md` ("deliberately not exposed" around line 20 and the data list around line 80), `packaging/codex/README.md` (Data section around line 83), `README.md` ("Tools that handle secrets"). State that the chosen profile's key pair is read locally and sent to the configured Hava endpoint
- [x] update the test count stated in `README.md` ("133 offline tests")
- [x] READMEs and manifests: count to 48, tool listed, with a short example credentials file using obvious placeholders and `chmod 600`
- [x] `BUILD_NOTES.md`: add an "Unreleased" entry; leave historical 47-tool entries unchanged
- [x] verify: `.venv/bin/python scripts/check_skill.py` passes, both JSON files parse, and `git grep -nIw 47 -- ':!uv.lock' ':!reference'` shows only the two historical `BUILD_NOTES.md` mentions
- [x] run the full test suite - must pass before task 5

### Task 5: Verify acceptance criteria
- [x] verify every Overview requirement is implemented
- [x] run the full suite: `.venv/bin/python -m pytest -q`
- [x] with a throwaway script outside the repo, start `python -m hava_mcp` over stdio with a dummy `HAVA_API_TOKEN`, `HAVA_ENDPOINT=http://127.0.0.1:<port>` and a temporary `credentials_file`, against a local stub server (leave `scripts/probe_tools.py` alone): the stub receives the right body and the output contains no key
- [x] confirm `git diff main` and the untracked files contain nothing resembling a real key

### Task 6: [Final] Close out the plan
- [x] confirm the README matches the final behaviour
- [x] move this plan to `docs/plans/completed/`

## Post-Completion
- Connect a real test account with a read-only IAM user and confirm that the import starts.
- Release: version bump, build, tag and the post-merge Trivy scan.
