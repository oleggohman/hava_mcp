#!/usr/bin/env python3
"""Verify the skills still match the server's actual tools.

Catches the ways skill docs rot as tools change: a tool that no longer exists,
a new tool nobody documented, a parameter renamed out from under the prose, a
stale tool count, or a destructive tool missing from the confirm-first list.

Exit code 1 on any problem, so scripts/build.sh and CI can gate on it.
"""

from __future__ import annotations

import asyncio
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
# Every skill folder ships, so every one is checked.
SKILLS = sorted(p.parent for p in (ROOT / "skills").glob("*/SKILL.md"))
MANIFEST = ROOT / "packaging/plugin/.claude-plugin/plugin.json"

# Words in backticks that are not tools or parameters.
NOT_PARAMS = {
    "markdown", "json", "png", "pdf", "vsdx", "csv", "infrastructure", "extended",
    "security", "container", "list", "field", "value", "pending", "importing",
    "active", "type", "name", "source", "region", "vpc", "cluster", "roles",
    "uv", "claude", "login", "logout", "status", "serve", "true", "false",
}


def manifest_config() -> tuple[dict, set[str]]:
    """The plugin manifest and its userConfig option names.

    The skill talks the user through /plugin configure, so it legitimately
    names config options that are not tool parameters - and must name the ones
    the manifest actually declares.
    """
    manifest = json.loads(MANIFEST.read_text())
    return manifest, set(manifest.get("userConfig", {}))


async def main() -> int:
    from hava_mcp import __version__
    from hava_mcp.server import mcp

    tools = await mcp.list_tools()
    live = {t.name: t for t in tools}
    params = {n: set((t.inputSchema or {}).get("properties", {})) for n, t in live.items()}
    problems: list[str] = []
    _, options = manifest_config()
    all_params = {p for ps in params.values() for p in ps} | options
    destructive = {n for n, t in live.items() if t.annotations.destructiveHint}
    documented: list[str] = []
    all_cited: set[str] = set()

    for folder in SKILLS:
        label = folder.name
        skill = (folder / "SKILL.md").read_text()
        reference = (folder / "references/tools.md").read_text()

        # 1. each reference comes from this server version and tool count
        documented += re.findall(r"^### `(hava_[a-z_]+)`", reference, re.M)
        stated = re.search(r"(\d+)\s+tools\)", reference)
        if not stated or int(stated.group(1)) != len(live):
            problems.append(f"{label}: tools.md tool count is not {len(live)}")
        if f"hava-mcp {__version__}" not in reference:
            problems.append(f"{label}: tools.md was generated for a different version (expected {__version__})")

        if not re.search(r'^metadata:\n  version: "\d+"$', skill, re.M):
            problems.append(f"{label}: SKILL.md has no metadata.version")
        for extra in sorted((folder / "references").glob("*.md")):
            for name in sorted(set(re.findall(r"`(hava_[a-z_]+)`", extra.read_text())) - set(live)):
                problems.append(f"{label}: {extra.name} references `{name}`, which is not a tool")

        # 2. every tool and parameter the skill names exists
        cited = set(re.findall(r"`(hava_[a-z_]+)`", skill))
        all_cited |= cited
        for name in sorted(cited - set(live)):
            problems.append(f"{label}: SKILL.md references `{name}`, which is not a tool")
        backticked = set(re.findall(r"`([a-z_]{3,})`", skill)) - cited - NOT_PARAMS
        for token in sorted(backticked - all_params):
            problems.append(f"{label}: SKILL.md mentions `{token}`, which is not a parameter of any tool")

        # 3. destructive tools called out as needing confirmation
        section = skill.split("## Confirm before these", 1)
        if len(section) < 2:
            problems.append(f"{label}: SKILL.md has no 'Confirm before these' section")
        else:
            confirmed = set(re.findall(r"`(hava_[a-z_]+)`", section[1].split("\n## ", 1)[0]))
            own = set(re.findall(r"^### `(hava_[a-z_]+)`", reference, re.M))
            for name in sorted((destructive & own) - confirmed):
                problems.append(f"{label}: destructive tool `{name}` is not listed under 'Confirm before these'")

        # 4. no references to retired auth tooling
        for retired in ("hava_login", "hava_logout", "hava-mcp login", "keychain", "api_token file"):
            for part, text in (("SKILL.md", skill), ("tools.md", reference)):
                if retired in text:
                    problems.append(f"{label}: {part} still references retired '{retired}'")

    # 5. together the references cover the live tool set, each tool once
    for name in sorted(set(live) - set(documented)):
        problems.append(f"no tools.md covers `{name}` - re-run scripts/gen_tools_reference.py")
    for name in sorted(set(documented) - set(live)):
        problems.append(f"tools.md documents `{name}`, which no longer exists")
    for name in sorted({n for n in documented if documented.count(n) > 1}):
        problems.append(f"`{name}` is documented in both skills")

    # 6. tools that require a confirm flag must actually have one
    for name in sorted(destructive):
        if "confirm" not in params[name]:
            problems.append(f"`{name}` is marked destructive but has no `confirm` parameter")

    if problems:
        print(f"skill check FAILED ({len(problems)} problem(s)):", file=sys.stderr)
        for p in problems:
            print(f"  - {p}", file=sys.stderr)
        return 1
    print(
        f"    skill check OK - {len(live)} tools, {len(destructive)} destructive, "
        f"{len(all_cited)} cited across {len(SKILLS)} skills"
    )
    return 0


raise SystemExit(asyncio.run(main()))
