---
name: hava-mcp-skill
metadata:
  version: "7"
description: Set up, repair and administer the Hava MCP server in Claude Desktop, Claude Code or Codex, and connect cloud accounts to Hava. Use when someone wants to connect or onboard an AWS account to Hava (access keys from an AWS credentials file profile, or a cross-account role), rotate a source's credentials, install or configure the Hava extension or plugin, set or replace the Hava API token, use a self-hosted Hava endpoint, turn on read-only mode, or manage Hava sources, teams, projects, members or API tokens. Also use when the hava_* tools are missing, hava_auth_status reports no token, a Hava tool fails with 401 or 403, or someone asks what the Hava MCP can do. Do NOT use for finding, analysing or exporting diagrams (use hava-diagrams).
---

# HAVA MCP Skill: setup, accounts and administration

This skill covers the MCP server itself: getting it running, connecting cloud
accounts to Hava, and administering the Hava account. Once diagrams exist, the
`hava-diagrams` skill covers finding, analysing and exporting them.

Parameters of the tools used here: `references/tools.md`.

**Never ask the user to paste a token or cloud key into the conversation.** It
would be stored in the transcript. Tell them where to enter it themselves. If
they paste one anyway, don't use it: tell them to revoke it and create a new
one, then continue with the safe route. The one exception is under "Rotating a
source's credentials".

## Start here

| situation | go to |
|---|---|
| no `hava_*` tools, or no token configured | "Install and configure" |
| tools work, an AWS account must be added | "Connect an AWS account" |
| list, re-import, rename, rotate or remove a connected account | "Manage connected accounts" |
| teams, projects, members, API tokens | "Administer Hava" |

If the `hava_*` tools are available, call `hava_auth_status` with `verify=true`
first: it reports the endpoint, where the token came from, and a live check.

## Install and configure

The server needs macOS, `uv` (`brew install uv`), and a Hava API token. The user
gets the token from <https://app.hava.io/settings/profile>: avatar → **Personal
Settings** → **API Tokens** → **Display Token**. API access needs a Hava
Teams/Business plan or a self-hosted install; other plans return 401 whatever
the token says.

First find out which package the user has. Use one only: two copies conflict, and
settings don't carry over between them.

**`.mcpb` extension** (Claude Desktop chat)

1. Double-click the `hava-mcp-<version>.mcpb` file, or use Settings →
   Extensions → Advanced settings → Install Extension.
2. The user enters the token in the **Hava API token** field. To change it
   later: Settings → Extensions → Hava Cloud Diagrams → Configure.
3. Start a new chat and run `hava_auth_status`.

An extension carries tools only, so skills are uploaded to Claude separately.

**Plugin** (Claude Code, and Cowork in Claude Desktop)

1. `claude plugin list` in a terminal shows the installed plugin as
   `cloudzone-hava@<marketplace>`.
2. The user starts `claude` in a terminal, runs
   `/plugin configure cloudzone-hava@<marketplace>` inside it, and enters the
   token. This is also the way for Cowork.
3. Start a new session and run `hava_auth_status`.

**Codex**: follow `references/codex.md`. Codex never prompts for the token, so
the steps are different.

**Read-only mode** is a switch in the same settings (in Codex, a file). It leaves
19 read-only tools. Everything else is hidden, including exports, syncs and the
tools that connect accounts.

**Self-hosted Hava**: set `HAVA_ENDPOINT` to its base URL in the server's
environment (in Codex, a file). The default is `https://api.hava.io`.

If tools are still missing:

1. Check that the extension or plugin is enabled, and that only one is installed.
2. Check that `uv` is installed: `command -v uv`.
3. Start a new chat once more: the first launch downloads Python packages and
   can be slow.
4. In Claude Desktop, read `~/Library/Logs/Claude/main.log` and look for lines
   with `[UtilityProcess stderr]`. The extension's own log is often empty.

## Connect an AWS account

Two methods. Recommend the role; use keys when the user asks for them or cannot
create a role.

| method | tool | what you need from the user |
|---|---|---|
| cross-account role (preferred) | `hava_create_source` | display name, role ARN, external ID. Hava's "Add Environment" prompt guides the user through creating the role and shows the external ID |
| access keys | `hava_create_aws_key_source` | display name, **profile name** in their AWS credentials file |

With access keys:

1. Ask which profile to use. Never guess or fall back to the default profile: it
   may hold admin keys. Suggest a dedicated read-only IAM user. If they don't
   know the name, `aws configure list-profiles` in their terminal lists names
   without showing keys.
2. If the keys are not in a file yet, have the user add the profile themselves,
   in their own editor or with `aws configure --profile <name>` in their own
   terminal. Never open or print the credentials file.
3. Tell the user that the profile's access key and secret will be sent to Hava
   and stored there, and get a clear yes.
4. Call `hava_create_aws_key_source` with `name` and `profile`. Pass
   `credentials_file` only when it is not `~/.aws/credentials`, and `project_id`
   only when they want a specific project.
5. Creating the source starts the import, so don't sync it as well. Check it
   with `hava_get_source`, which shows its state and last sync time; a large
   account can take many minutes, so don't poll in a loop. Once it has synced,
   hand over to `hava-diagrams`.

The server reads the file on the machine it runs on, so this works the same in
Claude Desktop, Claude Code and Codex.

| problem | what to do |
|---|---|
| temporary (session token), SSO, assume-role or credential-process profile is rejected | only long-lived IAM user keys work: offer the role method or a dedicated IAM user |
| creation times out | check `hava_list_sources` before retrying, or the account may be connected twice |
| `hava_create_aws_key_source` is missing | the server is older than 0.5.0 or in read-only mode |

Hava may later show the access key ID, never the secret, in source listings.
Azure and GCP accounts must be added in the Hava UI.

## Manage connected accounts

| the ask | tool |
|---|---|
| "which cloud accounts are connected?" | `hava_list_sources`, `hava_get_source` |
| "re-import this account" | `hava_sync_source` — slow, adds a version to every diagram in the source |
| "rename it" | `hava_rename_source` |
| "rotate its credentials" | see "Rotating a source's credentials" |
| "disconnect it" | `hava_delete_source` — see "Confirm before these" |

### Rotating a source's credentials

- **Cross-account role**: `hava_update_source_credentials` is fine. The role ARN
  and external ID are not secrets.
- **AWS keys, Azure, GCP**: that tool takes the secrets as arguments, so they
  stay in the transcript. Send the user to the source's settings in the Hava
  web app instead. Use the tool only if they insist after you have told them
  this.

## Administer Hava

| the ask | tool |
|---|---|
| "who has access?" | `hava_list_teams`, `hava_get_team`, `hava_list_projects`, `hava_get_project` |
| create or change a team | `hava_create_team`, `hava_update_team` — `roles` grants account-wide permissions and **replaces** the list |
| add people | `hava_add_team_member`, `hava_add_project_member`; `hava_invite_team_member` **emails a real person** |
| create or change a project | `hava_create_project`, `hava_update_project` |
| "audit our API tokens" | `hava_list_api_tokens` |
| "create an API token" | `hava_create_api_token` — **the token is shown in the conversation** |

Get a clear yes before inviting anyone, granting roles, or creating an API
token. Never repeat a secret back. Creating or deleting an API token here does
not change the token this server uses: that is set under "Install and configure".

## Confirm before these

These need `confirm=true`. Say what will be affected, in the user's own terms,
and wait for a clear yes:

- `hava_delete_source` — **the most destructive call here.** Removes the cloud
  source *and every diagram and version history derived from it*. The cloud
  account itself is untouched.
- `hava_delete_team` — per Hava's docs this also removes the team's members
  **from the account**, so it can revoke people's access entirely.
- `hava_delete_api_token` — instant and irreversible. It may be the token this
  server uses, which would break every later call.
- `hava_delete_project`, `hava_remove_team_member`, `hava_remove_project_member`.
