#!/usr/bin/env python3
"""Assert every fork-divergence axis has a matching ADR in docs/adr/.

The fork (`terrygzhou/arc-kit`) deliberately diverges from upstream
`tractorjuice/arc-kit` along a small number of axes. Each axis has a matching
ADR in docs/adr/ (ADR-001..ADR-005). This gate exists so a new divergence axis
cannot ship without an ADR:

  1. Every ADR file in docs/adr/ must be listed in docs/adr/README.md (the index).
  2. Every ADR in docs/adr/README.md must have a corresponding file.
  3. Every ADR file must reference a command or artefact that exists in the repo
     (the ADR's "Auditability" section names the artefact; we check the command
     file exists).

A new divergence axis is a new command whose description mentions the fork or
the divergence (e.g. "strategy-planner", "BYO-LLM", "ArchiMate", "intake",
"standards"). The gate does not try to classify every command — it checks that
every ADR is indexed and that every ADR's referenced command exists.

Exit 0 when every ADR is indexed and every referenced command exists, 1 otherwise.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ADR_DIR = ROOT / "docs" / "adr"
ADR_INDEX = ADR_DIR / "README.md"
COMMANDS_DIR = ROOT / "plugins" / "arckit-claude" / "commands"

errors: list[str] = []


def adr_files() -> list[Path]:
    if not ADR_DIR.exists():
        return []
    return sorted(ADR_DIR.glob("ADR-*.md"))


def index_entries() -> set[str]:
    """Return the ADR filenames listed in docs/adr/README.md."""
    if not ADR_INDEX.exists():
        return set()
    text = ADR_INDEX.read_text()
    return set(re.findall(r"\]\((ADR-[^)]+\.md)\)", text))


def adr_command_refs(adr_path: Path) -> list[str]:
    """Extract command names referenced in the ADR's Auditability section."""
    text = adr_path.read_text()
    # Find the "Auditability" section
    m = re.search(r"## Auditability(.*?)(?:\n##|\Z)", text, re.DOTALL)
    if not m:
        return []
    section = m.group(1)
    # Extract backtick-quoted paths that look like commands
    refs = re.findall(r"`(plugins/arckit-claude/commands/[^`]+?\.md)`", section)
    # Also extract bare command names like "strategy-planner"
    refs += re.findall(r"`([a-z][a-z0-9-]+)\.md`", section)
    return refs


def main() -> int:
    adrs = adr_files()
    if not adrs:
        print("check-divergence-adr: no ADRs found in docs/adr/ (skipping)")
        return 0

    index = index_entries()

    # 1. Every ADR file must be listed in the index
    for adr in adrs:
        if adr.name not in index:
            errors.append(f"ADR {adr.name} is not listed in docs/adr/README.md")

    # 2. Every index entry must have a corresponding file
    for entry in index:
        if not (ADR_DIR / entry).exists():
            errors.append(f"docs/adr/README.md lists {entry} but the file does not exist")

    # 3. Every ADR's referenced command must exist
    for adr in adrs:
        for ref in adr_command_refs(adr):
            # ref may be a full path or a bare command name
            if ref.startswith("plugins/"):
                if not (ROOT / ref).exists():
                    errors.append(f"ADR {adr.name} references missing command {ref}")
            else:
                # bare command name like "strategy-planner"
                cmd = COMMANDS_DIR / f"{ref}.md"
                if not cmd.exists():
                    # Not a command file — could be a guide or artefact; only flag if it looks like a command
                    if ref.endswith(".md") or "-" in ref:
                        errors.append(f"ADR {adr.name} references missing command {ref}")

    if errors:
        for e in errors:
            print(f"check-divergence-adr: {e}", file=sys.stderr)
        return 1

    print(f"check-divergence-adr: OK — {len(adrs)} ADRs indexed, all referenced commands exist")
    return 0


if __name__ == "__main__":
    sys.exit(main())
