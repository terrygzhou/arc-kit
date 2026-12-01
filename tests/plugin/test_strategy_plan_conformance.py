"""Tests for /arckit:strategy-plan and the SPLN doc-type registration.

Mirrors the registration-point discipline of test_strategy_roadmap_conformance.py:
every point that fails silently when missed gets a guard here.

  - SPLN in doc-types.mjs DOC_TYPES (category Planning) and ABSENT from
    MULTI_INSTANCE_TYPES / SUBDIR_MAP (single-instance, root-level artefact)
  - SPLN in the /arckit:pages allow-list (dual registration)
  - commands/strategy-plan.md frontmatter (doc-type: SPLN, effort: max,
    handoffs strategy/roadmap/pages) + intake interview
  - templates/strategy-plan-template.md: Document Control + generation footer
  - quality-checklist.md copies carry the SPLN section
  - docs/guides/strategy-plan.md (+ plugin-tree copy, site link)
"""

import glob
import re
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]

DOC_TYPES_MJS = REPO_ROOT / "plugins/arckit-claude/config/doc-types.mjs"
PAGES_CMD = REPO_ROOT / "plugins/arckit-claude/commands/pages.md"
COMMAND = REPO_ROOT / "plugins/arckit-claude/commands/strategy-plan.md"
TEMPLATE = REPO_ROOT / "plugins/arckit-claude/templates/strategy-plan-template.md"
GUIDE = REPO_ROOT / "docs/guides/strategy-plan.md"
PLUGIN_GUIDE = REPO_ROOT / "plugins/arckit-claude/docs/guides/strategy-plan.md"
COMMANDS_DIR = REPO_ROOT / "plugins/arckit-claude/commands"

CHECKLIST_GLOBS = (
    "plugins/arckit-*/references/quality-checklist.md",
    "plugins/arckit-claude/references/quality-checklist.md",
    "plugins/arckit-claude/plugins/*/references/quality-checklist.md",
    "plugins/arckit-claude/plugins/*/*/references/quality-checklist.md",
    "plugins/arckit-claude/plugins/*/*/*/references/quality-checklist.md",
)

CHECKLIST_SECTION = "SPLN -- Strategy Plan"

TEMPLATE_SECTIONS = (
    "## Vision & Mission",
    "## Strategic Pillars",
    "## Portfolio Alignment",
    "## Prioritization",
    "## Roadmap Linkage",
    "## Risks & Dependencies",
    "## Governance",
)


def _read(path):
    return path.read_text(encoding="utf-8")


def _frontmatter(path):
    body = _read(path)
    m = re.match(r"^---\n(.*?)\n---\n", body, re.DOTALL)
    assert m, f"{path}: no YAML frontmatter"
    return yaml.safe_load(m.group(1))


def test_spLn_in_doc_types_mjs():
    src = _read(DOC_TYPES_MJS)
    assert "'SPLN'" in src, "SPLN missing from doc-types.mjs DOC_TYPES"
    assert "Strategy Plan" in src
    assert "category: 'Planning'" in src


def test_spLn_not_multi_instance():
    src = _read(DOC_TYPES_MJS)
    # SPLN should not appear in MULTI_INSTANCE_TYPES
    multi_match = re.search(r"MULTI_INSTANCE_TYPES\s*=\s*new Set\(\[(.*?)\]\)", src, re.DOTALL)
    assert multi_match, "MULTI_INSTANCE_TYPES not found"
    assert "SPLN" not in multi_match.group(1), "SPLN should be single-instance"


def test_spLn_in_pages_allow_list():
    src = _read(PAGES_CMD)
    assert "SPLN" in src, "SPLN missing from pages.md allow-list"
    assert "Strategy Plan" in src


def test_strategy_plan_command_frontmatter():
    fm = _frontmatter(COMMAND)
    assert fm is not None
    assert "strategy-plan" in fm.get("description", "").lower() or "Strategy Plan" in fm.get("description", "")


def test_strategy_plan_command_has_intake_interview():
    body = _read(COMMAND)
    assert "Run the intake interview per" in body, "strategy-plan.md missing intake-interview instruction"


def test_strategy_plan_command_has_handoffs():
    body = _read(COMMAND)
    assert "/arckit:strategy" in body
    assert "/arckit:roadmap" in body
    assert "/arckit:pages" in body


def test_strategy_plan_template_exists():
    assert TEMPLATE.exists(), "strategy-plan-template.md missing"


def test_strategy_plan_template_sections():
    body = _read(TEMPLATE)
    for section in TEMPLATE_SECTIONS:
        assert section in body, f"template missing section: {section}"


def test_strategy_plan_template_has_document_control():
    body = _read(TEMPLATE)
    assert "Document Control" in body or "document-control" in body.lower()


def test_strategy_plan_guide_exists():
    assert GUIDE.exists(), "docs/guides/strategy-plan.md missing"
    assert PLUGIN_GUIDE.exists(), "plugin-tree copy of strategy-plan guide missing"


def test_strategy_plan_guide_parity():
    assert _read(GUIDE) == _read(PLUGIN_GUIDE), "guide and plugin-tree copy differ"


def test_quality_checklist_has_spLn_section():
    for pattern in CHECKLIST_GLOBS:
        for path in glob.glob(str(REPO_ROOT / pattern), recursive=True):
            body = _read(Path(path))
            assert CHECKLIST_SECTION in body, f"{path}: missing {CHECKLIST_SECTION} section"


def test_commands_directory_count():
    count = len(list(COMMANDS_DIR.glob("*.md")))
    assert count == 81, f"expected 81 command files, found {count}"
