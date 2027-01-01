# Hava MCP tools reference

Generated from the bundled server (hava-mcp 0.5.2, 48 tools). This file covers 21 of them; the rest are in the `hava-mcp-skill` skill. Descriptions are the server's own; parameters are top-level inputs (`*` = required). `[W]` changes something in Hava, `[!]` is destructive and needs `confirm=true`.

## Contents

- **Find diagrams**: `hava_list_diagrams`, `hava_find_diagrams`
- **Inspect a diagram**: `hava_get_diagram`, `hava_list_diagram_versions`
- **Cloud resources**: `hava_list_resources`, `hava_export_resources` `[W]`
- **Export**: `hava_export_diagram` `[W]`, `hava_get_job`
- **Custom diagrams**: `hava_create_diagram` `[W]`, `hava_update_diagram` `[W]`, `hava_delete_diagram` `[!]`
- **Notes**: `hava_list_diagram_notes`, `hava_create_diagram_note` `[W]`, `hava_delete_diagram_note` `[!]`
- **Shares (public links)**: `hava_list_diagram_shares`, `hava_get_diagram_share`, `hava_create_diagram_share` `[W]`, `hava_update_diagram_share` `[W]`
- **Reports**: `hava_list_reports`, `hava_get_report`, `hava_export_report` `[W]`

## Find diagrams

### `hava_list_diagrams`

List all Hava diagrams (environments) in the account, one page at a time.

Parameters:

- `page` (integer|null): 1-based page number.
- `page_size` (integer): Diagrams per page. Hava enforces a floor of 10.
- `sort` (null|string): Field to sort by, e.g. 'name'.
- `sort_dir` (string) — one of: asc, desc: Sort direction.
- `page_token` (null|string): next_page_token from a previous call; overrides the other paging args.
- `response_format` (any): 'markdown' or 'json'.

### `hava_find_diagrams`

Find diagrams by name, or by the cloud resources they contain.

Parameters:

- `name_contains` (null|string): Case-insensitive substring of the diagram name, e.g. 'prod'.
- `resource_query` (null|string): Hava search syntax to match resources; returns the diagrams containing them. Examples: 'vpc:vpc-1234', 'type:ec2_instance AND region:us-east-1', '(vpc:vpc-1 OR vpc:vpc-2) AND CostCenter:DEV'.
- `limit` (integer): Maximum diagrams to return.
- `max_pages` (integer): Safety cap on pages scanned when filtering by name.
- `response_format` (any): 'markdown' or 'json'.

## Inspect a diagram

### `hava_get_diagram`

Get one diagram with its views, sources, and optionally its resources.

Parameters:

- `diagram_id`* (string): The diagram (environment) UUID.
- `revision_id` (null|string): A past version to inspect; see hava_list_diagram_versions.
- `include_resources` (boolean): Include the diagram's cloud resources (can be large).
- `resource_limit` (integer): Maximum resources to include.
- `response_format` (any): 'markdown' or 'json'.

### `hava_list_diagram_versions`

List the version history of a diagram, newest first by default.

Parameters:

- `diagram_id`* (string): The diagram (environment) UUID.
- `page` (integer|null): 1-based page number.
- `page_size` (integer): Versions per page.
- `sort_dir` (null|string): Sort direction.
- `page_token` (null|string): next_page_token from a previous call.
- `response_format` (any): 'markdown' or 'json'.

## Cloud resources

### `hava_list_resources`

Find cloud resources across all connected accounts using a Hava query.

Parameters:

- `query`* (string): Hava search query selecting resources. Fields verified against the live API: `source:<source_id>`, `region:<region>`, `vpc:<vpc-id>`, `cluster:"<arn>"`, and tag filters such as `CostCenter:DEV`, comb…
- `type_contains` (null|string): Client-side filter on resource type, e.g. 'EC2::Instance' or 'RDS'.
- `limit` (integer): Maximum resources to list.
- `response_format` (any): 'markdown' or 'json'.

### `hava_export_resources` `[W]`

Export the full resource inventory for one or more cloud sources as JSON.

Parameters:

- `source_ids` (null|string): Comma-separated source IDs to export. Omit for every connected source.
- `save_to` (null|string): Local file or directory to write the JSON to. Strongly recommended - the payload is large.
- `wait_seconds` (integer): Seconds to wait if Hava queues this as a job.
- `response_format` (any): 'markdown' or 'json'.

## Export

### `hava_export_diagram` `[W]`

Export one view of a Hava diagram to PNG, PDF, VSDX, CSV, or JSON.

Parameters:

- `export_format`* (string) — one of: pdf, png, vsdx, csv, json: Export format: 'png' or 'pdf' (images), 'vsdx' (editable Visio), 'csv' or 'json' (data).
- `diagram_id` (null|string): The diagram (environment) UUID. Required unless view_id is given.
- `view` (string) — one of: infrastructure, extended, security, container, list: Which view to export: infrastructure, extended, security, container, list.
- `view_id` (null|string): Export this view UUID directly, skipping lookup by diagram_id + view.
- `revision_id` (null|string): Export a past version; see hava_list_diagram_versions.
- `save_to` (null|string): Local file or directory to save the export to. Omit to just return the download URL.
- `connections` (boolean|null): Draw connections between resources.
- `labels` (boolean|null): Draw resource name labels.
- `isometric` (boolean|null): Render the 3D isometric layout instead of flat topology.
- `timestamp` (boolean|null): Stamp the generation time on the diagram (PNG/PDF only).
- `hide_resource_groups` (boolean|null): Azure only: group by Virtual Network instead of Resource Group.
- `hide_empty_networks` (boolean|null): Hide VPCs/VNets that contain no visible resources.
- `wait_seconds` (integer): How long to poll the export job before returning its job ID. The default stays under the 120s tool timeout most MCP clients use, so a slow export hands back a job ID instead of timing out.
- `response_format` (any): 'markdown' or 'json'.

### `hava_get_job`

Check an asynchronous Hava job and collect its result.

Parameters:

- `job_id`* (string): The job UUID returned by an export or sync.
- `wait_seconds` (integer): Seconds to keep polling before answering. 0 = check once.
- `save_to` (null|string): If the job is finished, save its artifact to this local file or directory.
- `response_format` (any): 'markdown' or 'json'.

## Custom diagrams

### `hava_create_diagram` `[W]`

Create a new custom diagram from a Hava search query.

Parameters:

- `query`* (string): Hava search query defining what the diagram contains. Fields verified against the live API: `source:<source_id>`, `region:<region>`, `vpc:<vpc-id>`, `cluster:"<arn>"`, and tag filters such as `CostCe…
- `name` (null|string): Name for the new diagram.
- `wait_seconds` (integer): Seconds to wait for the initial build before returning.
- `response_format` (any): 'markdown' or 'json'.

### `hava_update_diagram` `[W]`

Change the query or name of a custom diagram, triggering a rebuild.

Parameters:

- `diagram_id`* (string): The custom diagram's UUID.
- `query`* (string): The new search query. Required by Hava even when only renaming. Fields verified against the live API: `source:<source_id>`, `region:<region>`, `vpc:<vpc-id>`, `cluster:"<arn>"`, and tag filters such…
- `name` (null|string): New name for the diagram.
- `response_format` (any): 'markdown' or 'json'.

### `hava_delete_diagram` `[!]`

Permanently delete a custom diagram and its entire version history.

Parameters:

- `diagram_id`* (string): The custom diagram's UUID.
- `confirm` (boolean): Must be true. Deletion is permanent and takes the version history with it.

## Notes

### `hava_list_diagram_notes`

List the notes people have left on a diagram.

Parameters:

- `diagram_id`* (string): The diagram (environment) UUID.
- `page` (integer|null): 1-based page number.
- `page_size` (integer): Notes per page.
- `page_token` (null|string): next_page_token from a previous call.
- `response_format` (any): 'markdown' or 'json'.

### `hava_create_diagram_note` `[W]`

Add a note to a diagram, optionally tagging teammates.

Parameters:

- `diagram_id`* (string): The diagram (environment) UUID.
- `note`* (string): The note text.
- `tagged_user_ids` (array<string>|null): User IDs to tag, which notifies them in Hava. Get IDs from hava_list_teams.
- `response_format` (any): 'markdown' or 'json'.

### `hava_delete_diagram_note` `[!]`

Delete a note from a diagram. Permanent.

Parameters:

- `diagram_id`* (string): The diagram (environment) UUID.
- `note_id`* (string): The note's UUID, from hava_list_diagram_notes.
- `confirm` (boolean): Must be true. Deleting a note is permanent.

## Shares (public links)

### `hava_list_diagram_shares`

List the embeddable shares that exist for a diagram.

Parameters:

- `diagram_id`* (string): The diagram (environment) UUID.
- `page` (integer|null): 1-based page number.
- `page_size` (integer): Shares per page.
- `page_token` (null|string): next_page_token from a previous call.
- `response_format` (any): 'markdown' or 'json'.

### `hava_get_diagram_share`

Get the details and configuration of one diagram share.

Parameters:

- `diagram_id`* (string): The diagram (environment) UUID.
- `share_id`* (string): The share's UUID.
- `response_format` (any): 'markdown' or 'json'.

### `hava_create_diagram_share` `[W]`

Create a publicly accessible, embeddable link to a diagram.

Parameters:

- `diagram_id`* (string): The diagram (environment) UUID.
- `share_type` (string) — one of: full, light, png: 'full' (interactive), 'light' (read-only interactive) or 'png' (static image).
- `config` (null|object): Share options, mainly for PNG shares (e.g. which view and render flags).
- `wait_seconds` (integer): Seconds to wait when Hava queues share generation as a job.
- `response_format` (any): 'markdown' or 'json'.

### `hava_update_diagram_share` `[W]`

Change the configuration of an existing share (PNG render options).

Parameters:

- `diagram_id`* (string): The diagram (environment) UUID.
- `share_id`* (string): The share's UUID.
- `config`* (object): The replacement share configuration. Used to change PNG share render options.
- `response_format` (any): 'markdown' or 'json'.

## Reports

### `hava_list_reports`

List the reports available in the Hava account.

Parameters:

- `page` (integer|null): 1-based page number.
- `page_size` (integer): Reports per page.
- `sort` (null|string): Field to sort by.
- `sort_dir` (null|string): Sort direction.
- `page_token` (null|string): next_page_token from a previous call.
- `response_format` (any): 'markdown' or 'json'.

### `hava_get_report`

Get one report's details and contents.

Parameters:

- `report_id`* (string): The report's UUID, from hava_list_reports.
- `response_format` (any): 'markdown' or 'json'.

### `hava_export_report` `[W]`

Export a report to PDF, waiting for the job and returning a download link.

Parameters:

- `report_id`* (string): The report's UUID.
- `export_option` (null|string): Hava's report render option: 'show' or 'hide' detail.
- `save_to` (null|string): Local file or directory to save the PDF to.
- `wait_seconds` (integer): Polling budget for the export job.
- `response_format` (any): 'markdown' or 'json'.
