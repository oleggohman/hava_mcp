# Hava MCP tools reference

Generated from the bundled server (hava-mcp 0.5.1, 48 tools). This file covers 27 of them; the rest are in the `hava-mcp-skill` skill. Descriptions are the server's own; parameters are top-level inputs (`*` = required). `[W]` changes something in Hava, `[!]` is destructive and needs `confirm=true`.

## Contents

- **Cloud sources**: `hava_list_sources`, `hava_get_source`, `hava_sync_source` `[W]`, `hava_create_source` `[W]`, `hava_create_aws_key_source` `[W]`, `hava_update_source_credentials` `[W]`, `hava_rename_source` `[W]`, `hava_delete_source` `[!]`
- **Teams and members**: `hava_list_teams`, `hava_get_team`, `hava_create_team` `[W]`, `hava_update_team` `[W]`, `hava_delete_team` `[!]`, `hava_add_team_member` `[W]`, `hava_invite_team_member` `[W]`, `hava_remove_team_member` `[!]`
- **Projects and members**: `hava_list_projects`, `hava_get_project`, `hava_create_project` `[W]`, `hava_update_project` `[W]`, `hava_delete_project` `[!]`, `hava_add_project_member` `[W]`, `hava_remove_project_member` `[!]`
- **API tokens**: `hava_list_api_tokens`, `hava_create_api_token` `[W]`, `hava_delete_api_token` `[!]`
- **Authentication**: `hava_auth_status`

## Cloud sources

### `hava_list_sources`

List the cloud accounts (AWS/Azure/GCP/Kubernetes sources) connected to Hava.

Parameters:

- `response_format` (any): 'markdown' or 'json'.

### `hava_get_source`

Get one cloud source, including when it last synced.

Parameters:

- `source_id`* (string): The source's UUID, from hava_list_sources.
- `response_format` (any): 'markdown' or 'json'.

### `hava_sync_source` `[W]`

Re-import a cloud account so its diagrams reflect current infrastructure.

Parameters:

- `source_id`* (string): The source's UUID.
- `metadata` (null|object): Optional metadata attached to the job and to the resources/diagrams it creates, e.g. {"build_no": 10}.
- `wait_seconds` (integer): Seconds to wait for the import. 0 returns the job ID immediately, which is usually right - a full import can take many minutes.
- `response_format` (any): 'markdown' or 'json'.

### `hava_create_source` `[W]`

Connect an AWS account to Hava using a cross-account IAM role.

Parameters:

- `name`* (string): Display name for the source.
- `role_arn`* (string): ARN of the IAM role Hava assumes, e.g. arn:aws:iam::123456789012:role/Hava.
- `external_id`* (string): External ID for the role trust policy (MD5 of your Hava account ID, shown in Hava's 'Add Environment' prompt).
- `project_id` (null|string): Project UUID to add the source to. Defaults to the Default project.
- `response_format` (any): 'markdown' or 'json'.

### `hava_create_aws_key_source` `[W]`

Connect an AWS account to Hava using an IAM user's access keys.

Parameters:

- `name`* (string): Display name for the source.
- `profile`* (string): Profile name in the AWS credentials file whose access keys to use. Always ask the user which profile; never guess.
- `credentials_file` (string): Path of the AWS shared credentials file the keys are read from.
- `project_id` (null|string): Project UUID to add the source to. Defaults to the Default project.
- `response_format` (any): 'markdown' or 'json'.

### `hava_update_source_credentials` `[W]`

Replace a source's cloud credentials (and optionally its name).

Parameters:

- `source_id`* (string): The source's UUID.
- `type`* (string) — one of: AWS::Keys, AWS::CrossAccountRole, Azure::Credentials, GCP::ServiceAccountCredentials: The source's type (see hava_get_source). Decides which credential fields apply.
- `name` (null|string): Optional new display name.
- `role_arn` (null|string): AWS::CrossAccountRole: new role ARN.
- `external_id` (null|string): AWS::CrossAccountRole: new external ID.
- `access_key` (null|string): AWS::Keys: new access key ID.
- `secret_key` (null|string): AWS::Keys / Azure::Credentials: new secret. A SECRET.
- `subscription_id` (null|string): Azure::Credentials: subscription ID.
- `tenant_id` (null|string): Azure::Credentials: tenant ID.
- `client_id` (null|string): Azure::Credentials: client ID.
- `service_account_json` (null|string): GCP::ServiceAccountCredentials: new key file JSON text. A SECRET.
- `response_format` (any): 'markdown' or 'json'.

### `hava_rename_source` `[W]`

Rename a connected cloud source.

Parameters:

- `source_id`* (string): The source's UUID.
- `name`* (string): The new display name for the source.
- `response_format` (any): 'markdown' or 'json'.

### `hava_delete_source` `[!]`

Disconnect a cloud source, deleting all its resources and diagrams.

Parameters:

- `source_id`* (string): The source's UUID.
- `confirm` (boolean): Must be true. This also deletes every resource and diagram from this source.

## Teams and members

### `hava_list_teams`

List the teams in a Hava account, with their roles and members.

Parameters:

- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.
- `page` (integer|null): 1-based page number.
- `page_size` (integer): Teams per page.
- `page_token` (null|string): next_page_token from a previous call.
- `response_format` (any): 'markdown' or 'json'.

### `hava_get_team`

Get one team with its roles and full member list.

Parameters:

- `team_id`* (string): The team's UUID.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.
- `response_format` (any): 'markdown' or 'json'.

### `hava_create_team` `[W]`

Create a team in the Hava account.

Parameters:

- `name`* (string): Name for the new team.
- `roles` (array<string>|null): Roles granted to the team, e.g. ['Admin']. Omit for a team with no elevated roles.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.
- `response_format` (any): 'markdown' or 'json'.

### `hava_update_team` `[W]`

Rename a team or change the roles it grants.

Parameters:

- `team_id`* (string): The team's UUID.
- `name`* (string): The team name. Hava requires it on every update, so pass the current name when only changing roles.
- `roles` (array<string>|null): Replacement roles list, e.g. ['Admin'].
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.
- `response_format` (any): 'markdown' or 'json'.

### `hava_delete_team` `[!]`

Delete a team, which also removes its members from the Hava account.

Parameters:

- `team_id`* (string): The team's UUID.
- `confirm` (boolean): Must be true. Per Hava's docs this also removes the team's members from the account.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.

### `hava_add_team_member` `[W]`

Add an existing Hava user to a team by email.

Parameters:

- `team_id`* (string): The team's UUID.
- `email`* (string): Email address of an existing Hava user.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.

### `hava_invite_team_member` `[W]`

Invite someone to Hava by email and add them to a team.

Parameters:

- `team_id`* (string): The team's UUID.
- `email`* (string): Email address to invite.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.

### `hava_remove_team_member` `[!]`

Remove a user from a team, revoking the access that team grants.

Parameters:

- `team_id`* (string): The team's UUID.
- `user_id`* (string): The user's UUID, from hava_get_team.
- `confirm` (boolean): Must be true. This revokes a person's access.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.

## Projects and members

### `hava_list_projects`

List the projects in a Hava account.

Parameters:

- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.
- `page` (integer|null): 1-based page number.
- `page_size` (integer): Projects per page.
- `page_token` (null|string): next_page_token from a previous call.
- `response_format` (any): 'markdown' or 'json'.

### `hava_get_project`

Get one project with its description and members.

Parameters:

- `project_id`* (string): The project's UUID.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.
- `response_format` (any): 'markdown' or 'json'.

### `hava_create_project` `[W]`

Create a project for grouping environments and scoping access.

Parameters:

- `name`* (string): Name for the new project.
- `description` (null|string): What the project is for.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.
- `response_format` (any): 'markdown' or 'json'.

### `hava_update_project` `[W]`

Rename a project or change its description.

Parameters:

- `project_id`* (string): The project's UUID.
- `name` (null|string): New name.
- `description` (null|string): New description.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.
- `response_format` (any): 'markdown' or 'json'.

### `hava_delete_project` `[!]`

Delete a project, removing its grouping and per-project access.

Parameters:

- `project_id`* (string): The project's UUID.
- `confirm` (boolean): Must be true.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.

### `hava_add_project_member` `[W]`

Give a user access to a project.

Parameters:

- `project_id`* (string): The project's UUID.
- `user_id`* (string): The user's UUID, from hava_list_teams.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.

### `hava_remove_project_member` `[!]`

Revoke a user's access to a project.

Parameters:

- `project_id`* (string): The project's UUID.
- `user_id`* (string): The user's UUID.
- `confirm` (boolean): Must be true. This revokes a person's access.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.

## API tokens

### `hava_list_api_tokens`

List the account's API tokens with their names and last-used times.

Parameters:

- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.
- `page` (integer|null): 1-based page number.
- `page_size` (integer): Tokens per page.
- `page_token` (null|string): next_page_token from a previous call.
- `response_format` (any): 'markdown' or 'json'.

### `hava_create_api_token` `[W]`

Generate a new API token. The secret is shown once and cannot be retrieved later.

Parameters:

- `name`* (string): A name describing what the token is for, e.g. 'CI pipeline'.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.
- `response_format` (any): 'markdown' or 'json'.

### `hava_delete_api_token` `[!]`

Revoke an API token. Anything using it breaks immediately.

Parameters:

- `token_id`* (string): The token's UUID, from hava_list_api_tokens.
- `confirm` (boolean): Must be true. Anything using this token stops working immediately.
- `account_id` (null|string): Hava account UUID. Defaults to the account the API token belongs to.

## Authentication

### `hava_auth_status`

Report which Hava API token is in use, where it came from, and whether it works.

Parameters:

- `verify` (boolean): Call the Hava API to confirm the token still works.
