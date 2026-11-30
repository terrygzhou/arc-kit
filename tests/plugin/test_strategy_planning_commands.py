"""Strategy/planning command-set regression tests.

Covers the five commands that form the strategy-planning spine of ArcKit:
wardley, roadmap, strategy, plan, maturity-model. A regression in any of
these (broken frontmatter, missing $ARGUMENTS, dangling handoff, missing
template, missing doc-type registration) fails here instead of silently
shipping.

Checks per command:
  - frontmatter parses; description present; effort in the valid set
  - handoffs reference existing command files
  - body contains $ARGUMENTS
  - the command's artifact type is registered in config/doc-types.mjs
  - the template the command reads exists and is non-empty
  - the artifact type appears in the /arckit:pages known-artifact table
"""

import glob
import os
import re
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
COMMANDS_DIR = REPO_ROOT / "plugins" / "arckit-claude" / "commands"
TEMPLATES_DIR = REPO_ROOT / "plugins" / "arckit-claude" / "templates"
DOC_TYPES = REPO_ROOT / "plugins" / "arckit-claude" / "config" / "doc-types.mjs"
PAGES_CMD = COMMANDS_DIR / "pages.md"

VALID_EFFORT = {"low", "medium", "high", "max", "xhigh"}

# command name -> (artifact doc-type code, template file)
STRATEGY_COMMANDS = {
    "wardley":        ("WARD",  "wardley-map-template.md"),
    "roadmap":        ("ROAD",  "roadmap-template.md"),
    "strategy":       ("STRAT", "architecture-strategy-template.md"),
    "plan":           ("PLAN",  "project-plan-template.md"),
    "maturity-model": ("MMOD",  "maturity-model-template.md"),
}


def parse_command(path):
    content = path.read_text(encoding="utf-8")
    assert content.startswith("---"), f"{path.name}: missing frontmatter"
    parts = content.split("---", 2)
    fm = yaml.safe_load(parts[1])
    return fm, parts[2]


def existing_commands():
    return {Path(p).stem for p in glob.glob(str(COMMANDS_DIR / "*.md"))}


@pytest.fixture(params=sorted(STRATEGY_COMMANDS), ids=sorted(STRATEGY_COMMANDS))
def cmd(request):
    name = request.param
    path = COMMANDS_DIR / f"{name}.md"
    assert path.exists(), f"{name}.md missing"
    fm, body = parse_command(path)
    return name, fm, body


def test_description_present(cmd):
    name, fm, _ = cmd
    assert fm.get("description", "").strip(), f"{name}: missing description"


def test_effort_valid(cmd):
    name, fm, _ = cmd
    assert fm.get("effort") in VALID_EFFORT, f"{name}: invalid effort {fm.get('effort')!r}"


def test_arguments_placeholder(cmd):
    name, _, body = cmd
    assert "$ARGUMENTS" in body, f"{name}: body missing $ARGUMENTS"


def test_handoffs_reference_existing_commands(cmd):
    name, fm, _ = cmd
    handoffs = fm.get("handoffs") or []
    assert isinstance(handoffs, list)
    existing = existing_commands()
    for h in handoffs:
        assert h.get("command") in existing, (
            f"{name}: handoff '{h.get('command')}' has no matching command file"
        )
        assert h.get("description", "").strip(), f"{name}: handoff missing description"


def test_artifact_registered_in_doc_types(cmd):
    name, _, _ = cmd
    code, _ = STRATEGY_COMMANDS[name]
    text = DOC_TYPES.read_text(encoding="utf-8")
    assert re.search(rf"'{code}':", text), f"{name}: doc-type {code} not in doc-types.mjs"


def test_artifact_in_pages_table(cmd):
    name, _, _ = cmd
    code, _ = STRATEGY_COMMANDS[name]
    text = PAGES_CMD.read_text(encoding="utf-8")
    assert f"ARC-*-{code}-*.md" in text, f"{name}: {code} missing from pages.md table"


def test_template_exists_and_nonempty(cmd):
    name, _, _ = cmd
    _, template = STRATEGY_COMMANDS[name]
    path = TEMPLATES_DIR / template
    assert path.exists(), f"{name}: template {template} missing"
    assert path.read_text(encoding="utf-8").strip(), f"{name}: template {template} is empty"


def test_command_references_its_template(cmd):
    name, _, body = cmd
    _, template = STRATEGY_COMMANDS[name]
    assert template in body, f"{name}: body does not reference template {template}"


# ── Cross-command chain sanity ────────────────────────────────────────────────

def test_strategy_chain_links():
    """wardley → roadmap → plan and maturity-model → roadmap/strategy are wired."""
    wardley_fm, _ = parse_command(COMMANDS_DIR / "wardley.md")
    wardley_handoffs = {h["command"] for h in wardley_fm.get("handoffs", [])}
    assert "roadmap" in wardley_handoffs
    assert "strategy" in wardley_handoffs

    roadmap_fm, _ = parse_command(COMMANDS_DIR / "roadmap.md")
    roadmap_handoffs = {h["command"] for h in roadmap_fm.get("handoffs", [])}
    assert "plan" in roadmap_handoffs

    maturity_fm, _ = parse_command(COMMANDS_DIR / "maturity-model.md")
    maturity_handoffs = {h["command"] for h in maturity_fm.get("handoffs", [])}
    assert "roadmap" in maturity_handoffs
    assert "strategy" in maturity_handoffs

    strategy_fm, _ = parse_command(COMMANDS_DIR / "strategy.md")
    strategy_handoffs = {h["command"] for h in strategy_fm.get("handoffs", [])}
    assert "roadmap" in strategy_handoffs


# ── Strategy-plan umbrella command ────────────────────────────────────────────

def test_strategy_plan_frontmatter():
    path = COMMANDS_DIR / "strategy-plan.md"
    assert path.exists(), "strategy-plan.md missing"
    fm, body = parse_command(path)
    assert fm.get("description", "").strip()
    assert fm.get("effort") in VALID_EFFORT
    assert "$ARGUMENTS" in body


def test_strategy_plan_handoffs_reference_existing_commands():
    fm, _ = parse_command(COMMANDS_DIR / "strategy-plan.md")
    existing = existing_commands()
    handoffs = fm.get("handoffs") or []
    assert isinstance(handoffs, list) and handoffs
    for h in handoffs:
        assert h.get("command") in existing
        assert h.get("description", "").strip()


def test_strategy_plan_chain_matches_readme():
    """The umbrella's stage chain (intake → maturity → Wardley → roadmap → strategy)
    matches the README's documented Phase 7 umbrella path."""
    fm, body = parse_command(COMMANDS_DIR / "strategy-plan.md")
    handoff_cmds = [h["command"] for h in fm.get("handoffs", [])]
    # Order matters: maturity → wardley → roadmap → strategy
    assert handoff_cmds == ["maturity-model", "wardley", "roadmap", "strategy"]

    readme = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    assert "/arckit:strategy-plan" in readme
    # README documents the same stage order
    idx_intake = readme.index("Stage 0: Intake")
    idx_maturity = readme.index("`/arckit:maturity-model`", idx_intake)
    idx_wardley = readme.index("`/arckit:wardley`", idx_maturity)
    idx_roadmap = readme.index("`/arckit:roadmap`", idx_wardley)
    idx_strategy = readme.index("`/arckit:strategy`", idx_roadmap)
    assert idx_intake < idx_maturity < idx_wardley < idx_roadmap < idx_strategy

    # Body references each stage in the same order
    for stage in ["maturity-model", "wardley", "roadmap", "strategy"]:
        assert f"/arckit:{stage}" in body
    # Stage headings appear in chain order
    idx = [body.index(f"## Step {i}:") for i in range(4)]
    assert idx == sorted(idx)


def test_strategy_plan_is_workflow_command():
    """Umbrella is a workflow command: no artifact of its own."""
    fm, body = parse_command(COMMANDS_DIR / "strategy-plan.md")
    assert "workflow command" in body.lower() or "does not render an artefact" in body.lower()
