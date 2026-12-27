"""Tests for /arckit:adr-lifecycle and the ADR lifecycle command.

  - commands/adr-lifecycle.md frontmatter (description, argument-hint, tags)
  - intake interview instruction present
  - lifecycle states documented (Proposed, Accepted, Superseded, Deprecated)
  - handoffs to adr and pages
"""

import re
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMAND = REPO_ROOT / "plugins/arckit-claude/commands/adr-lifecycle.md"


def _read(path):
    return path.read_text(encoding="utf-8")


def _frontmatter(path):
    body = _read(path)
    m = re.match(r"^---\n(.*?)\n---\n", body, re.DOTALL)
    assert m, f"{path}: no YAML frontmatter"
    return yaml.safe_load(m.group(1))


def test_adr_lifecycle_command_exists():
    assert COMMAND.exists(), "adr-lifecycle.md missing"


def test_adr_lifecycle_frontmatter():
    fm = _frontmatter(COMMAND)
    assert fm is not None
    assert "ADR" in fm.get("description", "") or "adr" in fm.get("description", "").lower()
    assert "argument-hint" in fm
    assert "tags" in fm


def test_adr_lifecycle_has_intake_interview():
    body = _read(COMMAND)
    assert "Run the intake interview per" in body, "adr-lifecycle.md missing intake-interview instruction"


def test_adr_lifecycle_documents_states():
    body = _read(COMMAND)
    for state in ("Proposed", "Accepted", "Superseded", "Deprecated"):
        assert state in body, f"adr-lifecycle.md missing state: {state}"


def test_adr_lifecycle_has_handoffs():
    body = _read(COMMAND)
    assert "/arckit:adr" in body
    assert "/arckit:pages" in body


def test_adr_lifecycle_has_actions():
    body = _read(COMMAND)
    for action in ("create", "transition", "supersede", "deprecate", "list", "check"):
        assert action in body.lower(), f"adr-lifecycle.md missing action: {action}"
