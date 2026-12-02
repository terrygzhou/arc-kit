"""Tests for /arckit:strategy-umbrella — the guided strategy umbrella command.

Mirrors the registration-point discipline of test_strategy_roadmap_conformance.py:
every point that fails silently when missed gets a guard here.

  - commands/strategy-umbrella.md frontmatter (description, effort: max,
    handoffs strategy/roadmap/backlog/traceability) + single-call intake
  - docs/guides/strategy-umbrella.md (+ plugin-tree copy, site link, llms.txt,
    OAA pointer)
  - 85 .md files in plugins/arckit-claude/commands/
  - CLI `arckit strategy` command registered and surfaced in --help
"""

import re
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]

COMMAND = REPO_ROOT / "plugins/arckit-claude/commands/strategy-umbrella.md"
GUIDE = REPO_ROOT / "docs/guides/strategy-umbrella.md"
PLUGIN_GUIDE = REPO_ROOT / "plugins/arckit-claude/docs/guides/strategy-umbrella.md"
LLMS_TXT = REPO_ROOT / "docs/llms.txt"
OAA_MAPPING = REPO_ROOT / "docs/OAA-PLUGIN-MAPPING.md"
README_MD = REPO_ROOT / "docs/README.md"
COMMANDS_DIR = REPO_ROOT / "plugins/arckit-claude/commands"
CLI_INIT = REPO_ROOT / "src/arckit_cli/__init__.py"


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def frontmatter_of(path: Path) -> dict:
    text = read(path)
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, f"{path.name}: YAML frontmatter missing or unparseable"
    fm = yaml.safe_load(match.group(1))
    assert isinstance(fm, dict), f"{path.name}: frontmatter is not a mapping"
    return fm


# --- command contract -------------------------------------------------------


def test_command_exists():
    assert COMMAND.is_file(), "strategy-umbrella.md missing"


def test_command_frontmatter_declares_max_effort_and_description():
    fm = frontmatter_of(COMMAND)
    assert fm.get("effort") == "max", f"effort frontmatter: {fm.get('effort')!r}"
    assert "description" in fm, "description frontmatter missing"


def test_command_frontmatter_handoffs():
    fm = frontmatter_of(COMMAND)
    handoffs = fm.get("handoffs")
    assert isinstance(handoffs, list) and handoffs, "handoffs frontmatter missing or not a list"
    commands = {entry.get("command") for entry in handoffs if isinstance(entry, dict)}
    missing = {"strategy", "roadmap", "backlog", "traceability"} - commands
    assert not missing, f"handoff commands missing: {sorted(missing)}"
    for entry in handoffs:
        assert isinstance(entry.get("description"), str) and entry["description"], \
            f"handoff entry missing description: {entry}"


def test_command_intake_single_call_max_two_rounds():
    body = read(COMMAND)
    assert "single AskUserQuestion call" in body, \
        "intake interview must ask all questions in a single AskUserQuestion call"
    assert "Maximum 2 rounds" in body, "intake gathering rules missing the max-2-rounds bound"


def test_command_states_umbrella_not_artifact():
    body = read(COMMAND)
    assert "not a new artifact" in body or "not a new artifact type" in body, \
        "umbrella must state it is not a new artifact type"


def test_command_lists_chain_and_traceability():
    body = read(COMMAND)
    for token in ("STRAT", "ROAD", "BKLG", "TRAC", "PRIN", "STKE"):
        assert token in body, f"chain token {token!r} missing from umbrella command"


def test_command_loads_intake_instructions():
    body = read(COMMAND)
    assert "intake-instructions.md" in body


# --- docs lockstep --------------------------------------------------------------


def test_guide_exists():
    assert GUIDE.is_file(), "docs/guides/strategy-umbrella.md missing"
    text = read(GUIDE)
    assert "/arckit:strategy-umbrella" in text


def test_plugin_guide_tree_copy_is_identical():
    assert PLUGIN_GUIDE.is_file(), \
        "plugins/arckit-claude/docs/guides/strategy-umbrella.md missing — the guide ships to extensions"
    assert PLUGIN_GUIDE.read_bytes() == GUIDE.read_bytes(), \
        "plugin-tree guide copy drifted from the root copy"


def test_llms_txt_has_umbrella_entry():
    assert "/arckit:strategy-umbrella" in read(LLMS_TXT), \
        "docs/llms.txt missing the /arckit:strategy-umbrella command entry"


def test_oaa_mapping_pointer_mentions_umbrella():
    assert "strategy-umbrella" in read(OAA_MAPPING), \
        "OAA-PLUGIN-MAPPING.md missing the strategy-umbrella pointer"


def test_readme_lists_umbrella():
    assert "/arckit:strategy-umbrella" in read(README_MD), \
        "docs/README.md missing the /arckit:strategy-umbrella command entry"


# --- command count ----------------------------------------------------------------


def test_commands_directory_has_85_md_files():
    count = len(list(COMMANDS_DIR.glob("*.md")))
    assert count == 85, f"expected 85 command files, found {count}"


# --- CLI surfacing ----------------------------------------------------------------


def test_cli_strategy_command_registered():
    text = read(CLI_INIT)
    assert "def strategy(" in text, "arckit strategy command missing from CLI"
    assert '@app.command()' in text


def test_cli_strategy_command_surfaced_in_help():
    from typer.testing import CliRunner
    from arckit_cli import app

    runner = CliRunner()
    result = runner.invoke(app, ["--help"])
    assert result.exit_code == 0
    assert "strategy" in result.output, "arckit strategy not surfaced in --help"


def test_cli_strategy_command_prints_plan():
    from typer.testing import CliRunner
    from arckit_cli import app

    runner = CliRunner()
    result = runner.invoke(app, ["strategy", "001"])
    assert result.exit_code == 0
    assert "Strategy Umbrella" in result.output
    assert "Traceability chain" in result.output
    assert "/arckit:strategy" in result.output
    assert "/arckit:roadmap" in result.output
    assert "/arckit:backlog" in result.output
    assert "/arckit:traceability" in result.output
