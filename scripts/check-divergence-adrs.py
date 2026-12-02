#!/usr/bin/env python3
"""Flag fork-divergence axes that lack a matching ADR in docs/adr/.

ArcKit is a fork of tractorjuice/arc-kit. Each deliberate divergence axis
(conversational intake, standards command sets, BYO-LLM, ArchiMate, the
strategy-planner orchestrator, ...) ships with an ADR in docs/adr/. This gate
enforces that convention:

  1. Every command in plugins/arckit-claude/commands/ whose frontmatter tags
     include `fork-divergence` MUST cite an ADR (`ADR-NNN`) in its body, and
     the referenced ADR file MUST exist in docs/adr/.
  2. Every ADR file in docs/adr/ADR-*.md MUST be referenced by at least one
     command, doc, script, or test in the repo (no orphan ADRs).

Exit 0 when every divergence axis is covered, 1 otherwise.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
COMMANDS = ROOT / "plugins" / "arckit-claude" / "commands"
ADR_DIR = ROOT / "docs" / "adr"

errors: list[str] = []


def frontmatter(path: Path) -> str:
    text = path.read_text(encoding="utf-8")
    m = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    return m.group(1) if m else ""


def has_fork_divergence_tag(fm: str) -> bool:
    m = re.search(r"^tags:\s*\[(.*?)\]", fm, re.M | re.DOTALL)
    if not m:
        return False
    tags = [t.strip().strip("'\"") for t in m.group(1).split(",")]
    return "fork-divergence" in tags


def main() -> int:
    # 1. Every fork-divergence command cites an existing ADR.
    for cmd in sorted(COMMANDS.glob("*.md")):
        fm = frontmatter(cmd)
        if not has_fork_divergence_tag(fm):
            continue
        body = cmd.read_text(encoding="utf-8")
        adrs = set(re.findall(r"ADR-(\d{3})", body))
        if not adrs:
            errors.append(
                f"{cmd.relative_to(ROOT)}: tagged fork-divergence but cites no ADR "
                f"(add `ADR-NNN` to the body and file the ADR in docs/adr/)"
            )
            continue
        for n in sorted(adrs):
            matches = list(ADR_DIR.glob(f"ADR-{n}-*.md"))
            if not matches:
                errors.append(
                    f"{cmd.relative_to(ROOT)}: cites ADR-{n} but docs/adr/ADR-{n}-*.md "
                    f"does not exist"
                )

    # 2. Every ADR file is referenced somewhere in the repo.
    for adr in sorted(ADR_DIR.glob("ADR-*.md")):
        n = adr.stem.split("-")[1]
        needle = f"ADR-{n}"
        refs = 0
        for path in ROOT.rglob("*"):
            if not path.is_file():
                continue
            if ".git" in path.parts or "node_modules" in path.parts:
                continue
            if path == adr:
                continue
            try:
                if needle in path.read_text(encoding="utf-8", errors="ignore"):
                    refs += 1
            except OSError:
                continue
        if refs == 0:
            errors.append(
                f"docs/adr/{adr.name}: orphan ADR — no command, doc, script, or test "
                f"references {needle}"
            )

    if errors:
        print(f"FAIL: {len(errors)} divergence-ADR error(s):", file=sys.stderr)
        for e in errors:
            print(f"  {e}", file=sys.stderr)
        return 1

    print("Divergence-ADR check OK: every fork-divergence command cites an existing ADR; no orphan ADRs.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
