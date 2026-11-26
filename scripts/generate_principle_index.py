#!/usr/bin/env python3
"""Generate a machine-readable enterprise-principle (EP) index from the global
EP register.

Parses ``<root>/projects/000-global/ARC-000-PRIN-v1.0.md`` and writes
``<root>/.arckit/ep-index.json`` — a cached, machine-readable view of the
organisation's endorsed EP set (id + name, in definition order). The linter
``check_principle_cites.py`` parses the register directly; this index is the
artifact tooling that needs a stable EP lookup (dashboards, docs generators,
the /arckit PRIN intake) can consume without re-scanning the markdown.

Checks:
  1. The global register exists; otherwise the script prints "SKIP (no global
     EP register found)" and exits 0 so repos without a global register are
     not failed.
  2. The register defines at least one ``### EPNN – <Name>`` heading (the
     canonical "defined" source); a register present but with zero parseable
     headings is a broken register and fails with a clear message. The
     summary table is NOT used as the definition source — it is optional
     secondary data and may lag the headings (EP09/EP10 lack table rows in
     the current register).

Output (``<root>/.arckit/ep-index.json``):
  {
    "source": "projects/000-global/ARC-000-PRIN-v1.0.md",
    "generated": "<ISO-8601 UTC timestamp>",
    "count": 10,
    "principles": [
      {"id": "EP01", "name": "Business First"},
      ...
    ]
  }

``.arckit/`` is created at runtime and is never committed; gitignore the
directory if it does not exist yet.

Usage:
  generate_principle_index.py [ROOT]

ROOT is the workspace root (the directory containing ``projects/``). Defaults
to the current working directory when omitted or "-". The workspace root is
an argument — not hardcoded — because the target tree lives outside this
repository; this repo's own tree has no ``projects/000-global/`` and
therefore takes the SKIP path.

Exit codes:
  0  index written (or SKIP: no global register present)
  1  register present but no parseable EP headings, or I/O error
"""

import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

# --- canonical EP definitions: the ### EPNN – <Name> headings. (?m) inline
# flag makes ^ anchor to each line start; the name is the em-dash-separated
# remainder of the heading line.
EP_HEADING_RE = re.compile(r"(?m)^###\s+(EP\d+)\s*[-\u2013\u2014]\s*(.+?)\s*$")
# Canonical ids are 2-digit zero-padded (EP01..EP99); a 3-digit heading id
# (EP013) is kept as-is so it matches a 3-digit EP013 cite in artefacts.
def _canonical_ep_id(digits: str) -> str:
    n = int(digits)
    return f"EP{n:03d}" if n >= 100 else f"EP{n:02d}"

RELATIVE_SOURCE = "projects/000-global/ARC-000-PRIN-v1.0.md"


def parse_eps(register: Path):
    """Return ordered (id, name) pairs from the register's ### EPNN headings.

    Heading ids are canonicalised: 2-digit padding for values < 100
    (the register's canonical style), 3-digit for values >= 100, so a
    heading written ``### EP13`` and one written ``### EP013`` both index
    as ``EP013``/``EP13`` respectively — the id an artefact cite must
    match.
    """
    text = register.read_text(encoding="utf-8")
    eps = []
    for m in EP_HEADING_RE.finditer(text):
        raw = m.group(1)
        digits = raw[2:]
        eps.append({"id": _canonical_ep_id(digits), "name": m.group(2).strip()})
    return eps


def generate(root: Path) -> int:
    register = root / "projects" / "000-global" / "ARC-000-PRIN-v1.0.md"

    if not register.is_file():
        print("SKIP (no global EP register found)")
        return 0

    eps = parse_eps(register)
    if not eps:
        print(
            f"[error] global register {register} present but no "
            "'### EPNN' headings found — cannot generate EP index; "
            "fix the register's '### EPNN – <Name>' headings",
            file=sys.stderr,
        )
        return 1

    index = {
        "source": RELATIVE_SOURCE,
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "count": len(eps),
        "principles": eps,
    }

    out_dir = root / ".arckit"
    out_path = out_dir / "ep-index.json"
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")

    print(f"OK  {out_path}  ({len(eps)} EPs: {[e['id'] for e in eps]})")
    return 0


def main(argv):
    if len(argv) > 1 and argv[1] not in ("-", "--"):
        root = Path(argv[1]).resolve()
    else:
        root = Path.cwd()
    if not root.is_dir():
        print(f"[error] workspace root not a directory: {root}", file=sys.stderr)
        return 1
    return generate(root)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
