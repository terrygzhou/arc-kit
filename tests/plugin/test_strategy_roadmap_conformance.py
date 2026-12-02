"""Tests for /arckit:strategy-roadmap and the SROAD doc-type registration.

Mirrors the registration-point discipline of test_bmm_conformance.py: every
point that fails silently when missed gets a guard here.

  - SROAD in doc-types.mjs DOC_TYPES (category Planning) and ABSENT from
    MULTI_INSTANCE_TYPES / SUBDIR_MAP (single-instance, root-level artefact)
  - SROAD in the /arckit:pages allow-list (dual registration)
  - commands/strategy-roadmap.md frontmatter (doc-type: SROAD, effort: max,
    handoffs requirements/plan/backlog/traceability) + single-call intake
  - templates/strategy-roadmap-template.md: Document Control + generation footer
  - quality-checklist.md copies carry the SROAD section
  - docs/guides/strategy-roadmap.md (+ plugin-tree copy, site link, llms.txt,
    OAA pointer)
  - 85 .md files in plugins/arckit-claude/commands/
"""

import glob
import re
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]

DOC_TYPES_MJS = REPO_ROOT / "plugins/arckit-claude/config/doc-types.mjs"
PAGES_CMD = REPO_ROOT / "plugins/arckit-claude/commands/pages.md"
COMMAND = REPO_ROOT / "plugins/arckit-claude/commands/strategy-roadmap.md"
TEMPLATE = REPO_ROOT / "plugins/arckit-claude/templates/strategy-roadmap-template.md"
GUIDE = REPO_ROOT / "docs/guides/strategy-roadmap.md"
PLUGIN_GUIDE = REPO_ROOT / "plugins/arckit-claude/docs/guides/strategy-roadmap.md"
LLMS_TXT = REPO_ROOT / "docs/llms.txt"
OAA_MAPPING = REPO_ROOT / "docs/OAA-PLUGIN-MAPPING.md"
COMMANDS_DIR = REPO_ROOT / "plugins/arckit-claude/commands"
MIGRATE_SCRIPT = REPO_ROOT / "plugins/arckit-claude/scripts/bash/migrate-filenames.sh"

CHECKLIST_GLOBS = (
    "plugins/arckit-*/references/quality-checklist.md",
    "plugins/arckit-claude/references/quality-checklist.md",
    "plugins/arckit-claude/plugins/*/references/quality-checklist.md",
    "plugins/arckit-claude/plugins/*/*/references/quality-checklist.md",
    "plugins/arckit-claude/plugins/*/*/*/references/quality-checklist.md",
    "scripts/autoresearch/program.md",
)

CHECKLIST_SECTION = "SROAD -- Strategy Roadmap"

TEMPLATE_SECTIONS = (
    "## Executive Summary",
    "## Strategic Themes & Investment Areas",
    "## Capability Evolution",
    "## Timeline",
    "## Dependencies & Sequencing",
    "## Investment & Resource Planning",
    "## Governance & Decision Gates",
    "## Success Metrics & KPIs",
    "## Risks, Assumptions & Constraints",
    "## Traceability",
    "## Next Steps & Recommendations",
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def frontmatter_of(path: Path) -> dict:
    text = read(path)
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, f"{path.name}: YAML frontmatter missing or unparseable"
    fm = yaml.safe_load(match.group(1))
    assert isinstance(fm, dict), f"{path.name}: frontmatter is not a mapping"
    return fm


def mjs_multi_instance() -> set[str]:
    match = re.search(
        r"export\s+const\s+MULTI_INSTANCE_TYPES\s*=\s*new\s+Set\(\s*\[(.*?)\]\s*\)",
        read(DOC_TYPES_MJS),
        re.DOTALL,
    )
    assert match, "MULTI_INSTANCE_TYPES set not found in doc-types.mjs"
    body = re.sub(r"//[^\n]*", "", match.group(1))
    return set(re.findall(r"['\"]([A-Z0-9-]+)['\"]", body))


def mjs_subdir_map() -> dict[str, str]:
    match = re.search(
        r"export\s+const\s+SUBDIR_MAP\s*=\s*\{(.*?)\n\};",
        read(DOC_TYPES_MJS),
        re.DOTALL,
    )
    assert match, "SUBDIR_MAP not found in doc-types.mjs"
    return dict(re.findall(r"['\"]([A-Z0-9-]+)['\"]\s*:\s*['\"]([a-z0-9-]+)['\"]", match.group(1)))


# --- doc-type registration ------------------------------------------------


def test_sroad_registered_in_doc_types():
    assert re.search(
        r"^\s*'SROAD':\s*\{\s*name:\s*'Strategy Roadmap',\s*category:\s*'Planning'\s*\}",
        read(DOC_TYPES_MJS),
        re.MULTILINE,
    ), "SROAD missing from DOC_TYPES (name: Strategy Roadmap, category: Planning)"


def test_sroad_is_single_instance():
    assert "SROAD" not in mjs_multi_instance()


def test_sroad_has_no_subdir_mapping():
    assert "SROAD" not in mjs_subdir_map()


def test_sroad_does_not_collide_with_an_existing_code():
    codes = re.findall(r"^\s*'([A-Z0-9-]+)':\s*\{", read(DOC_TYPES_MJS), re.MULTILINE)
    assert codes.count("SROAD") == 1, f"SROAD declared {codes.count('SROAD')} times"


def test_sroad_in_pages_allowlist():
    assert re.search(r"\| *SROAD *\|", read(PAGES_CMD)), \
        "SROAD missing from the /arckit:pages allow-list"


def test_sroad_in_migrate_filenames():
    assert '["strategy-roadmap.md"]="SROAD"' in read(MIGRATE_SCRIPT)


# --- command contract -------------------------------------------------------


def test_command_exists():
    assert COMMAND.is_file(), "strategy-roadmap.md missing"


def test_command_frontmatter_declares_sroad_and_max_effort():
    fm = frontmatter_of(COMMAND)
    assert fm.get("doc-type") == "SROAD", f"doc-type frontmatter: {fm.get('doc-type')!r}"
    assert fm.get("effort") == "max", f"effort frontmatter: {fm.get('effort')!r}"
    assert "description" in fm, "description frontmatter missing"


def test_command_frontmatter_handoffs():
    fm = frontmatter_of(COMMAND)
    handoffs = fm.get("handoffs")
    assert isinstance(handoffs, list) and handoffs, "handoffs frontmatter missing or not a list"
    commands = {entry.get("command") for entry in handoffs if isinstance(entry, dict)}
    missing = {"requirements", "plan", "backlog", "traceability"} - commands
    assert not missing, f"handoff commands missing: {sorted(missing)}"
    for entry in handoffs:
        assert isinstance(entry.get("description"), str) and entry["description"], \
            f"handoff entry missing description: {entry}"


def test_command_intake_single_call_max_two_rounds():
    body = read(COMMAND)
    assert "single AskUserQuestion call" in body, \
        "intake interview must ask both questions in a single AskUserQuestion call"
    assert "Maximum 2 rounds" in body, "intake gathering rules missing the max-2-rounds bound"


def test_command_loads_template_and_references():
    body = read(COMMAND)
    assert "strategy-roadmap-template.md" in body
    assert "quality-checklist.md" in body
    assert "intake-instructions.md" in body


def test_command_states_synthesis_not_generation():
    body = read(COMMAND)
    assert "Synthesis" in body or "synthesis" in body


# --- template ---------------------------------------------------------------


def test_template_exists():
    assert TEMPLATE.is_file(), "strategy-roadmap-template.md missing"


def test_template_has_all_sections():
    text = read(TEMPLATE)
    missing = [s for s in TEMPLATE_SECTIONS if s not in text]
    assert not missing, f"missing sections in strategy-roadmap-template.md: {missing}"


def test_template_has_document_control_and_footer():
    text = read(TEMPLATE)
    assert "<!-- DOC-CONTROL-HEADER -->" in text
    assert "Revision History" in text
    assert "**Generated by**" in text and "ArcKit Version" in text


def test_template_has_mermaid_diagrams():
    text = read(TEMPLATE)
    assert "```mermaid" in text
    assert "gantt" in text.lower()
    assert "flowchart" in text.lower()


def test_template_has_no_unresolved_placeholders():
    text = read(TEMPLATE)
    stripped = re.sub(r"```.*?```", "", text, flags=re.DOTALL)
    found = set(re.findall(r"\{([a-z][a-z0-9_]*)\}", stripped))
    assert not found, f"unresolved placeholder tokens in strategy-roadmap-template.md: {sorted(found)}"


# --- quality checklist lockstep ---------------------------------------------


def test_every_quality_checklist_copy_has_sroad_section():
    copies = sorted(set(
        Path(p) for pattern in CHECKLIST_GLOBS
        for p in glob.glob(str(REPO_ROOT / pattern), recursive=True)
    ))
    assert copies, "no quality-checklist copies found — glob drift?"
    missing = []
    checked = 0
    for path in copies:
        text = read(path)
        if "Per-Type Checks" not in text:
            continue
        checked += 1
        if CHECKLIST_SECTION not in text:
            missing.append(str(path.relative_to(REPO_ROOT)))
    assert checked >= 31, f"expected >= 31 checklist copies, checked {checked}"
    assert not missing, f"missing '{CHECKLIST_SECTION}': {missing}"


# --- docs lockstep --------------------------------------------------------------


def test_guide_exists():
    assert GUIDE.is_file(), "docs/guides/strategy-roadmap.md missing"
    text = read(GUIDE)
    assert "/arckit:strategy-roadmap" in text


def test_plugin_guide_tree_copy_is_identical():
    assert PLUGIN_GUIDE.is_file(), \
        "plugins/arckit-claude/docs/guides/strategy-roadmap.md missing — the guide ships to extensions"
    assert PLUGIN_GUIDE.read_bytes() == GUIDE.read_bytes(), \
        "plugin-tree guide copy drifted from the root copy"


def test_llms_txt_has_sroad_entry():
    assert "/arckit:strategy-roadmap" in read(LLMS_TXT), \
        "docs/llms.txt missing the /arckit:strategy-roadmap command entry"


def test_oaa_mapping_pointer_mentions_sroad():
    assert "strategy-roadmap" in read(OAA_MAPPING), \
        "OAA-PLUGIN-MAPPING.md missing the SROAD pointer"


# --- command count ----------------------------------------------------------------


def test_commands_directory_has_85_md_files():
    count = len(list(COMMANDS_DIR.glob("*.md")))
    assert count == 85, f"expected 85 command files, found {count}"
