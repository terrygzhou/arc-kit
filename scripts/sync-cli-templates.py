#!/usr/bin/env python3
"""Sync the CLI-scaffolded template tree (.arckit/templates/) from plugin sources.

The ``arckit init`` CLI copies a shipped template tree into new projects
(``src/arckit_cli/__init__.py``: non-Codex assistants use
``data_paths["templates"]`` -> ``.arckit/templates``; Codex uses the
generated ``extensions/arckit-codex/templates``). The legacy shared tree at
repo root ``.arckit/templates/`` is the union of the 14 plugins the
dual-tree parity test pins (``tests/plugin/test_template_consistency.py``).

That tree is TRACKED in git (it is the source of truth the CLI copies from
and the tree ``tests/plugin/test_template_consistency.py`` asserts — a clean
checkout must be self-sufficient for the suite and for
``arckit init --ai opencode/copilot``). This script (re)generates it
deterministically from the plugin sources:

    python scripts/sync-cli-templates.py            # (re)generate the tree
    python scripts/sync-cli-templates.py --check    # exit 1 on drift (CI guard)

``scripts/converter.py`` invokes it at the end of its main flow, so the
documented ``python scripts/converter.py`` pre-step materializes the tree
even if it was deleted (e.g. on a machine that built the wheel from a
checkout missing the tracked files).

Excluded sources and why (the 14-plugin set is pinned by the parity test;
the same exclusions as the converter's PLUGIN_SOURCES apply, plus):
  - arckit-fde        : standalone site-generator tooling plugin — its
                       templates/ dir is site assets (html/css/svgs), not
                       governance templates.
  - arckit-oaa, arckit-it4it : community overlays; their commands reference
                       their own plugin-bundled templates/ via
                       ${CLAUDE_PLUGIN_ROOT}/templates/ (merged into the
                       Codex extension by the converter), not the shared CLI
                       tree.
  - arckit-uk-gcloud  : PROPRIETARY overlay — must not enter the shared
                       distribution.
arckit-repo IS included: /arckit:repo-audit writes a CDAU artefact from
codebase-audit-template.md, which must mirror into the CLI tree like any
other governance template (tests/plugin/test_template_consistency.py).
"""

from __future__ import annotations

import argparse
import os
import shutil
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
CLI_TEMPLATES_DIR = REPO_ROOT / ".arckit" / "templates"

# The 14-plugin source set, pinned by tests/plugin/test_template_consistency.py
# (its PLUGIN_SOURCES). Converters merge oaa/it4it into the Codex extension,
# but the CLI tree must stay exactly the test's union — see module docstring.
PLUGIN_SOURCES = [
    "plugins/arckit-uae",
    "plugins/arckit-fr",
    "plugins/arckit-ca",
    "plugins/arckit-eu",
    "plugins/arckit-at",
    "plugins/arckit-au",
    "plugins/arckit-au-energy",
    "plugins/arckit-us",
    "plugins/arckit-uk-finance",
    "plugins/arckit-uk-nhs",
    "plugins/arckit-togaf-adm",
    "plugins/arckit-agent-architecture",
    "plugins/arckit-repo",
    "plugins/arckit-claude",  # core last: on any filename collision core wins
]


def _merge_into(dst: Path, plugin_dirs: list[Path]) -> int:
    """Merge every plugin's templates/ dir into dst (deterministic).

    Mirrors the converter's merge semantics: entries are walked in sorted
    order; same-named subdirs (e.g. ``_partials``) are replaced by the
    merged content of later writers. Returns the number of files merged.
    """
    if dst.is_dir():
        shutil.rmtree(dst)
    dst.mkdir(parents=True)
    merged = 0
    for plugin in plugin_dirs:
        src = plugin / "templates"
        if not src.is_dir():
            continue
        for entry in sorted(src.iterdir()):
            target = dst / entry.name
            if entry.is_file():
                shutil.copy2(entry, target)
                merged += 1
            else:
                if target.is_dir():
                    shutil.rmtree(target)
                shutil.copytree(entry, target)
                merged += sum(len(files) for _, _, files in os.walk(target))
    return merged


def _drift_report() -> list[str]:
    """List files that differ between a fresh merge and the tracked tree."""
    import tempfile

    with tempfile.TemporaryDirectory(prefix="cli-templates-check-") as tmp:
        expected_dir = Path(tmp) / "expected"
        _merge_into(expected_dir, [REPO_ROOT / s for s in PLUGIN_SOURCES])

        missing: list[str] = []
        differ: list[str] = []
        stray: list[str] = []

        expected_files = {
            p.relative_to(expected_dir) for p in expected_dir.rglob("*") if p.is_file()
        }
        actual_files = (
            {p.relative_to(CLI_TEMPLATES_DIR) for p in CLI_TEMPLATES_DIR.rglob("*") if p.is_file()}
            if CLI_TEMPLATES_DIR.is_dir()
            else set()
        )

        for rel in sorted(expected_files - actual_files):
            missing.append(str(rel))
        for rel in sorted(expected_files & actual_files):
            if (expected_dir / rel).read_bytes() != (CLI_TEMPLATES_DIR / rel).read_bytes():
                differ.append(str(rel))
        for rel in sorted(actual_files - expected_files):
            stray.append(str(rel))

        lines: list[str] = []
        if missing:
            lines.append(
                f"{len(missing)} file(s) missing from .arckit/templates/ "
                f"(e.g. {missing[0]}{', ...' if len(missing) > 1 else ''})"
            )
        if differ:
            lines.append(
                f"{len(differ)} file(s) out of date "
                f"(e.g. {differ[0]}{', ...' if len(differ) > 1 else ''})"
            )
        if stray:
            lines.append(
                f"{len(stray)} stray file(s) in .arckit/templates/ "
                f"not produced by any plugin source "
                f"(e.g. {stray[0]}{', ...' if len(stray) > 1 else ''})"
            )
        return lines


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sync .arckit/templates/ from plugins/*/templates/"
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="exit 1 if .arckit/templates/ has drift vs the plugin sources (CI guard)",
    )
    args = parser.parse_args()

    plugin_dirs = [REPO_ROOT / s for s in PLUGIN_SOURCES]
    missing_src = [d for d in plugin_dirs if not (d / "templates").is_dir()]
    if missing_src:
        print(
            f"ERROR: missing plugin template sources: {[str(d) for d in missing_src]}",
            file=sys.stderr,
        )
        return 2

    if args.check:
        lines = _drift_report()
        if lines:
            print("FAIL: .arckit/templates/ has drift vs plugins/*/templates/:", file=sys.stderr)
            for line in lines:
                print(f"  {line}", file=sys.stderr)
            print(
                "\nFix: python scripts/sync-cli-templates.py && git add .arckit/templates/",
                file=sys.stderr,
            )
            return 1
        print(f"OK: .arckit/templates/ in sync with {len(PLUGIN_SOURCES)} plugin source(s)")
        return 0

    count = _merge_into(CLI_TEMPLATES_DIR, plugin_dirs)
    print(
        f"OK: .arckit/templates/ regenerated from {len(PLUGIN_SOURCES)} plugin "
        f"source(s) ({count} files)"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
