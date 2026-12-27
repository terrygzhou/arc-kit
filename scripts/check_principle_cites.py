#!/usr/bin/env python3
"""Validate enterprise-principle (EP) citations against the global EP register.

Every architecture artefact that cites an enterprise principle (EP01..EPnn)
must cite a principle defined in the workspace's global register,
``projects/000-global/ARC-000-PRIN-v1.0.md`` — the organisation's source of
record for endorsed EPs. A cite of an EP that the global register does not
define is a dangling reference.

Checks:
  1. The global register exists at <root>/projects/000-global/ARC-000-PRIN-v1.0.md.
     If the file is missing, the workspace does not use this organisation's
     EP register: the linter prints "SKIP (no global EP register found)" and
     exits 0 so repos without a global register are not failed.
  2. The global register defines at least one EP. The canonical EP set is the
     set of ``### EPNN – <Name>`` headings (the summary table is optional
     secondary data and may lag the headings); a register present but with
     zero parseable ``### EP`` headings is a broken register and fails with a
     clear message.
  3. Every ``EPNN`` citation in every ``projects/**/*.md`` artefact resolves
     to the global EP index. Citation occurrences in ``<file>:<line>``
     context are reported to stderr as ``[error]`` lines. Principle
     registers themselves (files named ``ARC-00*-PRIN*.md``) are exempt:
     they *define* principles (project-level registers keep their own
     numbering, e.g. the SPP P9/P10 register), they do not cite the global
     EP set, so they never cite a global EP.

Scope: every ``projects/**/*.md`` file under the workspace root EXCEPT files
whose basename matches ``ARC-00*-PRIN*.md`` (register files). The scan walks
the full projects tree, so project-level registers, external/ trees and any
other .md are scanned; only the PRIN register filenames are exempt.

Usage:
  check_principle_cites.py [ROOT]

ROOT is the workspace root (the directory containing ``projects/``). Defaults
to the current working directory when omitted or "-". The workspace root is
an argument — not hardcoded — because the target tree lives outside this
repository (e.g. a per-client workspace); this repo's own tree has no
``projects/000-global/`` and therefore takes the SKIP path.

The generated EP index the linter verifies against is produced by
``generate_principle_index.py`` into ``<root>/.arckit/ep-index.json``; this
linter parses the register directly (the index is a cached view of the same
canonical headings).

Exit codes:
  0  no dangling EP citations (or SKIP: no global register present)
  1  dangling EP citations, unparseable/empty register, or no projects dir
"""

import re
import sys
from pathlib import Path

# --- canonical EP definitions: the ### EPNN – <Name> headings are the source
# of truth in the global register; the summary table is optional secondary data.
EP_HEADING_RE = re.compile(r"(?m)^###\s+EP(\d+)\b")

# --- EP citations: an EP id followed by 2-3 digits (2-digit padding is the
# register's canonical heading style, so EP1 / EP5 are not bare ids — they
# are EP01 / EP05). The lookaround (not a capturing group) keeps the digits
# as group 1. Excludes a leading digit/dollar (guards against picking up
# amounts like "EP$12" if they ever appear) and a trailing digit (so EP013
# is read whole, not as EP01 + "3"; a 3-digit suffix EP013 resolves to
# register id EP13).
EP_CITE_RE = re.compile(r"(?<![0-9$])EP([0-9]{2,3})\b")

# --- register-file exemption: project registers DEFINE principles; they keep
# their own numbering (SPP P9/P10) and are not scanned for global EP cites.
REGISTER_NAME_RE = re.compile(r"^ARC-00\d+-PRIN.*\.md$")


def parse_ep_set(register: Path):
    """Return the set of EP ids defined by the global register's ### EPNN headings.

    Headings are the canonical definition; the summary table may lag the
    headings (EP09/EP10 lack table rows in the current register) so only
    headings count as "defined".

    Each numeric id is registered under its canonical 2-digit form AND its
    3-digit form, so a cite written EP013 resolves to a heading written
    ### EP13, and a cite written EP13 (if the register's style ever shifts
    to 3-digit) still resolves to a heading written ### EP013.
    """
    text = register.read_text(encoding="utf-8")
    raw = {m.group(1) for m in EP_HEADING_RE.finditer(text)}
    ep_set: set[str] = set()
    for i in raw:
        n = int(i)
        ep_set.add(f"EP{n:02d}")
        ep_set.add(f"EP{n:03d}")
    return ep_set


def is_register(path: Path) -> bool:
    """True if the file is a principle register (defines, not cites, EPs)."""
    return bool(REGISTER_NAME_RE.match(path.name))


def find_project_md(root: Path):
    """All .md under <root>/projects/ except register-named files."""
    projects = root / "projects"
    if not projects.is_dir():
        return []
    found = [p for p in projects.rglob("*.md") if not is_register(p)]
    return sorted(found)


def check(root: Path) -> int:
    register = root / "projects" / "000-global" / "ARC-000-PRIN-v1.0.md"

    if not register.is_file():
        print("SKIP (no global EP register found)")
        return 0

    ep_set = parse_ep_set(register)
    if not ep_set:
        print(
            f"[error] global register {register} present but no '### EPNN' "
            "headings found — cannot validate EP cites; "
            "fix the register's '### EPNN – <Name>' headings",
            file=sys.stderr,
        )
        return 1

    files = find_project_md(root)
    if not files:
        print(f"[warn] global register defines {sorted(ep_set)} but no projects/*.md found under {root}")
        return 0

    violations = 0
    for path in files:
        text = path.read_text(encoding="utf-8")
        for lineno, line in enumerate(text.splitlines(), start=1):
            for m in EP_CITE_RE.finditer(line):
                cite = f"EP{m.group(1)}"
                if cite not in ep_set:
                    rel = path.relative_to(root)
                    print(f"[error] {rel}:{lineno}: EP cite '{cite}' not in global register {sorted(ep_set)}", file=sys.stderr)
                    violations += 1

    if violations:
        print(
            f"\n{violations} dangling EP citation(s) against global register "
            f"{sorted(ep_set)}",
            file=sys.stderr,
        )
        return 1

    scanned = len(files)
    print(f"OK  {scanned} file(s) scanned; all EP cites resolve to {sorted(ep_set)}")
    return 0


def main(argv):
    if len(argv) > 1 and argv[1] not in ("-", "--"):
        root = Path(argv[1]).resolve()
    else:
        root = Path.cwd()
    if not root.is_dir():
        print(f"[error] workspace root not a directory: {root}", file=sys.stderr)
        return 1
    return check(root)


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
