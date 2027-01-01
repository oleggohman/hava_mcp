---
name: hava-mcp-skill
metadata:
  version: "6"
description: Find, analyse, compare and export Hava.io cloud architecture diagrams for AWS, Azure, GCP and Kubernetes accounts. Use whenever someone asks for a cloud architecture diagram, a network/VPC topology picture, a security-group view, an inventory of cloud resources, an "architecture doc" or a Visio/PNG/PDF export of infrastructure — and also when they ask what an environment contains, what changed in it over time, want to annotate, share or embed a diagram, or want to refresh diagrams after a deploy. Do NOT use for installing or configuring the Hava MCP, connecting cloud accounts, or managing Hava teams, projects or API tokens (use hava-setup), for drawing diagrams by hand, or for live cloud API queries.
---

# HAVA MCP Skill: cloud architecture diagrams

Hava continuously imports connected cloud accounts and generates architecture
diagrams from the real configuration. Nothing here changes cloud
infrastructure, but several tools do change things inside Hava.

Parameters of the diagram tools: `references/tools.md`.

Missing `hava_*` tools, token errors, connecting a cloud account, and managing
teams, projects or API tokens belong to the `hava-setup` skill. If only the
export, create, note, share or sync tools are missing, the server is in
read-only mode.

## The one thing to understand first

Hava's UI says *diagram*; the API says **environment**, and each environment
holds several **views**:

| view | what it shows | availability |
|---|---|---|
| `infrastructure` | the clean topology diagram | always |
| `extended` | topology plus extra detail | always |
| `security` | security groups and open ports | AWS and Azure only |
| `container` | containerised workloads | only where containers were found |
| `list` | every resource, visualised or not | always |

**Exports act on a view, not on a diagram.** The normal flow is: find the
diagram → pick a view → export. Every listing already returns each view's
`view_id`, so you rarely need an extra lookup.

## Choosing a tool

| the ask | tool |
|---|---|
| "what diagrams do we have?" | `hava_list_diagrams` |
| "find the prod diagram" | `hava_find_diagrams` with `name_contains` |
| "which diagram has vpc-123?" | `hava_find_diagrams` with `resource_query` (see caveats) |
| "what's in this diagram?" | `hava_get_diagram`, `include_resources` if needed |
| "what's running in eu-west-1?" | `hava_list_resources` |
| "dump our whole inventory" | `hava_export_resources` with `save_to` |
| "what changed last week?" | `hava_list_diagram_versions`, then pass `revision_id` |
| "export it as PNG/PDF/Visio" | `hava_export_diagram` |
| "give me a shareable link" | `hava_create_diagram_share` — **publishes publicly** |
| "refresh after our deploy" | `hava_sync_source` with the `source_id` from `hava_get_diagram`; returns a `job_id` |
| "make a diagram of just these VPCs" | `hava_create_diagram` with a query |
| "add a note to this diagram" | `hava_create_diagram_note` |
| "what reports are there?" | `hava_list_reports`, `hava_get_report`, `hava_export_report` (needs a higher Hava plan, otherwise 403) |

Every tool takes `response_format`: `markdown` (default, compact) or `json`
when you need to pick fields out programmatically.

## Analysing a diagram

Answer from resource data, not from the diagram's name or picture.

1. Find the diagram, then check how old its data is: `hava_get_source`
   with the `source_id` from `hava_get_diagram` shows the last sync. State that date with any finding.
2. `hava_get_diagram` gives the views and a summary. Add `include_resources`
   when the question is about specific resources.
3. Pick the evidence for the question:

| question | evidence |
|---|---|
| what is in it, how big is it | `hava_get_diagram` for the count, `hava_list_resources` with the diagram's `source:` or `vpc:` for a breakdown by type |
| network layout | `infrastructure` view, exported as `json` or `csv` |
| exposure, open ports | `security` view (AWS and Azure only), exported as `json` or `csv` |
| what changed | `hava_list_diagram_versions`, then `hava_get_diagram` with `include_resources` for each `revision_id`, and compare; raise `resource_limit` if the result says it was truncated |

4. To read a view's data, call `hava_export_diagram` with `save_to`, say where the
   file is, and read it. If you cannot read local files, give the user the file
   and answer from `hava_get_diagram` with `include_resources`.
5. Report what the data shows, and say what Hava does not show. A resource
   missing from Hava may be unsupported or not yet imported, not absent.

## Export format and view compatibility

Validated before calling Hava, so a bad pair fails instantly with a message
naming what *would* work:

| format | views it accepts |
|---|---|
| `png`, `pdf` | infrastructure, extended, security, container — **not** list |
| `vsdx` (editable Visio) | infrastructure **only** |
| `csv`, `json` | every view |

Use `vsdx` when someone wants to edit the diagram, `pdf` for a document, `png`
to paste into a page, and `csv`/`json` when they want resource data rather than
a picture.

## Exports are asynchronous — budget for it

`hava_export_diagram` queues a job and polls it. `wait_seconds` defaults to
100, deliberately under the 120s tool timeout most clients enforce. Large
diagrams genuinely exceed that: a 461-resource VPC took over two minutes as
`vsdx`. When the budget runs out you get a `job_id` back — **that is not a
failure**. Call `hava_get_job` with it, optionally with its own `save_to` and a
larger `wait_seconds`.

Download URLs are short-lived signed CDN links. If the user wants to keep the
file, pass `save_to` rather than handing them a URL that will expire.

## Search query syntax (tested, not as documented)

Fields that **work** on `hava_list_resources` and `hava_find_diagrams`:
`source:<source_id>`, `region:<region>`, `vpc:<vpc-id>`, `cluster:"<arn>"`, and
tag filters such as `CostCenter:DEV`, combined with `AND`/`OR` and parentheses.

- **`type:` does not work**, despite appearing in Hava's docs — it returns zero
  results. Filter by type with `hava_list_resources`'s `type_contains`
  parameter instead.
- **`name:` does not work** either.
- Bare words (no `field:`) are rejected with a 422.

## Context discipline

- A broad resource query matches enormous sets — `region:eu-west-1` returned
  **13,979** resources on a real account. `hava_list_resources` leads with a
  per-type breakdown and caps the listing at `limit`; keep it small and read
  the breakdown rather than paging through everything.
- `hava_get_diagram` omits resources by default. Only pass `include_resources`
  when the resources are the point, and keep `resource_limit` modest.
- `hava_export_resources` is a bulk dump for a **file**. Always pass `save_to`.
- Prefer `hava_find_diagrams` over listing every page when the user named
  something.

## Confirm before these

These need `confirm=true` and should never be called speculatively. Say what will be affected, in the user's own terms, and
wait for a clear yes:

- `hava_delete_diagram` — permanent, takes the version history with it.
- `hava_delete_diagram_note` — permanent.

Also treat these as side effects worth flagging first, even though they are not
destructive:

- `hava_create_diagram_share` **publishes the diagram publicly.** Anyone with
  the URL can view the architecture without signing in — for production that
  means exposing network layout, security groups and resource names.
- `hava_sync_source` calls out to the cloud provider, can take many minutes,
  and adds a new version to every diagram in that source.
- Writing files: pass `save_to` when a file was asked for or you need to read an
  export, and say where it landed.
