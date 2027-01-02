"""Tests for the arckit-zachman overlay: 7 commands, 7 templates, registry.

Mirrors the registration-point discipline of the other overlays (every
point that fails silently when missed gets a guard here):

  - all 7 codes in doc-types.mjs DOC_TYPES, all category Architecture,
    none in MULTI_INSTANCE_TYPES (single-instance, project-root artefacts)
  - all 7 codes in the /arckit:pages allow-list (dual registration)
  - plugin manifest shape (name/version/defaultEnabled/dependency) + VERSION
  - 7 commands: frontmatter doc-type matches, effort high, handoffs resolve
    to real command files, intake + pinned include + SVG clause present
  - 7 templates: docType header, DOC-CONTROL marker, pinned include, SVG
    delivery clause, quality gates Z1-Z6
  - interrogative templates: exactly 6 perspective coverage rows + 6 model
    detail sections, one per perspective; exactly 6 cell-diagram sections
    (one per perspective, 36 in total) with cell-specific PlantUML tokens;
    umbrella template: 36-cell matrix linking Populated cells to cell diagrams
  - references/zachman-reference.md: all 6 perspectives, all 6
    interrogatives, all 7 codes, gates Z1-Z6, interrogative->ArchiMate map
  - recipe targets match the 7 commands/codes
  - fixture renders: zachman-layer-map.puml carries the pinned include and
    one element per interrogative; committed .svg is self-contained
"""

import json
import re
import subprocess
import sys
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]

DOC_TYPES_MJS = REPO_ROOT / "plugins" / "arckit-claude" / "config" / "doc-types.mjs"
PAGES_CMD = REPO_ROOT / "plugins" / "arckit-claude" / "commands" / "pages.md"
PLUGIN_ROOT = REPO_ROOT / "plugins" / "arckit-zachman"
MANIFEST = PLUGIN_ROOT / ".claude-plugin" / "plugin.json"
REFERENCE = PLUGIN_ROOT / "references" / "zachman-reference.md"
RECIPE = PLUGIN_ROOT / "recipes" / "zachman-full.yaml"
FIXTURE_DIR = REPO_ROOT / "tests" / "fixtures" / "archimate" / "zachman"
FIXTURE_PUML = FIXTURE_DIR / "zachman-layer-map.puml"
FIXTURE_SVG = FIXTURE_DIR / "zachman-layer-map.svg"

PINNED_INCLUDE = "!include <archimate/Archimate>"

# command filename -> (doc-type, interrogative name)
COMMANDS = {
    "zachman": ("ZACH", "Framework Overview"),
    "zachman-what": ("ZWHA", "What"),
    "zachman-how": ("ZHOW", "How"),
    "zachman-where": ("ZWHR", "Where"),
    "zachman-who": ("ZWHO", "Who"),
    "zachman-when": ("ZWHEN", "When"),
    "zachman-why": ("ZWHY", "Why"),
}
CODES = tuple(code for code, _ in COMMANDS.values())
INTERROGATIVES = ("What", "How", "Where", "Who", "When", "Why")
PERSPECTIVES = (
    "Scope", "Business Model", "System Model",
    "Technology Model", "Detailed Representation", "Functional / Operational",
)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def frontmatter_of(path: Path) -> dict:
    text = read(path)
    match = re.match(r"^---\n(.*?)\n---\n", text, re.DOTALL)
    assert match, f"{path.name}: YAML frontmatter missing"
    fm = yaml.safe_load(match.group(1))
    assert isinstance(fm, dict), f"{path.name}: frontmatter is not a mapping"
    return fm


# --- registry ---------------------------------------------------------------

def test_all_codes_registered_in_doc_types():
    text = read(DOC_TYPES_MJS)
    for code in CODES:
        assert re.search(
            rf"^\s*'{code}':\s*\{{[^}}]*category:\s*'Architecture'",
            text, re.MULTILINE,
        ), f"{code} missing from DOC_TYPES (category: Architecture)"


def test_no_code_is_multi_instance():
    match = re.search(
        r"export\s+const\s+MULTI_INSTANCE_TYPES\s*=\s*new\s+Set\(\s*\[(.*?)\]\s*\)",
        read(DOC_TYPES_MJS), re.DOTALL,
    )
    assert match, "MULTI_INSTANCE_TYPES set not found"
    members = set(re.findall(r"['\"]([A-Z0-9-]+)['\"]", re.sub(r"//[^\n]*", "", match.group(1))))
    for code in CODES:
        assert code not in members, f"{code} must be single-instance"


def test_all_codes_in_pages_allow_list():
    text = read(PAGES_CMD)
    for code in CODES:
        assert f"| | {code} | `ARC-*-{code}-*.md` |" in text, \
            f"{code} missing from /arckit:pages allow-list (dual registration)"


def test_marketplace_entry():
    data = json.loads(read(REPO_ROOT / ".claude-plugin" / "marketplace.json"))
    entries = {e["name"]: e for e in data["plugins"]}
    assert "arckit-zachman" in entries
    entry = entries["arckit-zachman"]
    assert entry["source"] == "./plugins/arckit-zachman"
    assert entry["version"] == "6.12.0"


# --- manifest ---------------------------------------------------------------

def test_manifest_shape():
    manifest = json.loads(read(MANIFEST))
    assert manifest["name"] == "arckit-zachman"
    assert manifest["version"] == "6.12.0"
    assert manifest["defaultEnabled"] is False
    assert manifest["dependencies"] == [{"name": "arckit", "version": "=6.12.0"}]
    assert read(PLUGIN_ROOT / "VERSION").strip() == "6.12.0"


# --- commands ---------------------------------------------------------------

@pytest.mark.parametrize("cmd,code", [(c, v[0]) for c, v in sorted(COMMANDS.items())])
def test_command_frontmatter(cmd, code):
    path = PLUGIN_ROOT / "commands" / f"{cmd}.md"
    assert path.is_file(), f"missing {path}"
    fm = frontmatter_of(path)
    assert fm.get("doc-type") == code, f"{cmd}: doc-type must be {code}"
    assert fm.get("effort") == "high", f"{cmd}: effort must be high"
    assert "$ARGUMENTS" in read(path), f"{cmd}: missing $ARGUMENTS placeholder"
    assert PINNED_INCLUDE in read(path), f"{cmd}: missing pinned include"


@pytest.mark.parametrize("cmd", sorted(COMMANDS))
def test_command_handoffs_resolve(cmd):
    fm = frontmatter_of(PLUGIN_ROOT / "commands" / f"{cmd}.md")
    for handoff in fm.get("handoffs", []):
        target = handoff["command"]
        assert (REPO_ROOT / "plugins" / "arckit-claude" / "commands" / f"{target}.md").is_file() \
            or (PLUGIN_ROOT / "commands" / f"{target}.md").is_file(), \
            f"{cmd}: handoff target {target} does not exist"


@pytest.mark.parametrize("cmd", sorted(COMMANDS))
def test_command_intake_and_svg_clauses(cmd):
    text = read(PLUGIN_ROOT / "commands" / f"{cmd}.md")
    assert "intake interview" in text, f"{cmd}: missing intake interview"
    assert "plantuml-1.2026.8.jar -tsvg" in text, f"{cmd}: missing SVG render clause"
    assert "LAYOUT_TOP_DOWN" in text, f"{cmd}: missing LAYOUT_TOP_DOWN discipline"
    assert "12 elements per" in text, f"{cmd}: missing <=12 element rule"
    assert "12 elements per cell diagram" in text or "12 elements per layer" in text, \
        f"{cmd}: element ceiling must be per cell diagram (or per layer for the umbrella)"
    assert "references/zachman-reference.md" in text, f"{cmd}: must load zachman-reference.md"


# --- templates --------------------------------------------------------------

@pytest.mark.parametrize("cmd,code", [(c, v[0]) for c, v in sorted(COMMANDS.items())])
def test_template_shell(cmd, code):
    path = PLUGIN_ROOT / "templates" / f"{cmd}-template.md"
    assert path.is_file(), f"missing {path}"
    text = read(path)
    assert text.startswith(f"docType: {code}"), f"{cmd}: must open with docType: {code}"
    assert "<!-- DOC-CONTROL-HEADER -->" in text, f"{cmd}: missing Document Control marker"
    assert PINNED_INCLUDE in text, f"{cmd}: missing pinned include"
    assert "plantuml-1.2026.8.jar -tsvg" in text, f"{cmd}: missing SVG render clause"
    assert "self-contained `.svg`" in text, f"{cmd}: missing self-contained svg note"
    for gate in ("Z1", "Z2", "Z3", "Z4", "Z5", "Z6"):
        assert f"| {gate} |" in text, f"{cmd}: missing quality gate {gate}"
    assert "Generated by" in text, f"{cmd}: missing generation footer"


@pytest.mark.parametrize("cmd", ["zachman-what", "zachman-how", "zachman-where",
                                 "zachman-who", "zachman-when", "zachman-why"])
def test_interrogative_template_has_six_perspectives(cmd):
    text = read(PLUGIN_ROOT / "templates" / f"{cmd}-template.md")
    # exactly one coverage row + one model-detail section per perspective
    assert len(re.findall(r"^\| [1-6] \|", text, re.MULTILINE)) == 6, \
        f"{cmd}: Perspective Coverage must have exactly 6 rows"
    for i, perspective in enumerate(PERSPECTIVES, start=1):
        assert f"### Perspective {i} — {perspective}" in text, \
            f"{cmd}: missing model detail for perspective {i} ({perspective})"
        assert f"{{{{coverage_{i}_status}}}}" in text or f"{{coverage_{i}_status}}" in text, \
            f"{cmd}: missing coverage token for perspective {i}"
    assert "Perspective Coverage" in text


@pytest.mark.parametrize("cmd", ["zachman-what", "zachman-how", "zachman-where",
                                 "zachman-who", "zachman-when", "zachman-why"])
def test_interrogative_template_has_six_cell_diagrams(cmd):
    text = read(PLUGIN_ROOT / "templates" / f"{cmd}-template.md")
    # exactly one cell-diagram section per perspective (FR-21)
    headings = re.findall(r"^### Cell Diagram — Perspective (\d+):", text, re.MULTILINE)
    assert headings == ["1", "2", "3", "4", "5", "6"], \
        f"{cmd}: expected six cell-diagram sections (1-6), found {headings}"
    # one pinned PlantUML block per cell diagram, with cell-specific tokens
    assert text.count("```plantuml") == 6, f"{cmd}: expected six plantuml blocks"
    assert text.count(PINNED_INCLUDE) >= 6, f"{cmd}: every cell diagram needs the pinned include"
    for i, perspective in enumerate(PERSPECTIVES, start=1):
        assert f"### Cell Diagram — Perspective {i}: {perspective}" in text, \
            f"{cmd}: missing cell diagram for perspective {i} ({perspective})"
        assert f"{{cell_diagram_{i}_status}}" in text, f"{cmd}: missing cell_diagram_{i}_status token"
        for kind in ("elements", "relationships", "layout"):
            assert f"{{{{plantuml_cell_{i}_{kind}}}}}" in text, \
                f"{cmd}: missing plantuml_cell_{i}_{kind} token"
        # the cell-diagram title names the perspective and its canonical model
        title = re.search(rf"^### Cell Diagram — Perspective {i}: .+ — (.+)$", text, re.MULTILINE)
        assert title and title.group(1).strip(), f"{cmd}: cell diagram {i} must name its canonical model"
    # Deferred/TBD carry no model elements; Populated render to their own .svg
    assert "Deferred/TBD" in text and "no model elements" in text, \
        f"{cmd}: cell diagrams must state the Deferred/TBD no-elements rule"
    assert "-cell-" in text and "self-contained" in text, \
        f"{cmd}: cell diagrams must render to per-cell self-contained .svg files (FR-25)"


@pytest.mark.parametrize("cmd", ["zachman-what", "zachman-how", "zachman-where",
                                 "zachman-who", "zachman-when", "zachman-why"])
def test_interrogative_command_has_six_cell_diagrams(cmd):
    text = read(PLUGIN_ROOT / "commands" / f"{cmd}.md")
    assert "six cell-diagram sections" in text, f"{cmd}: must require six cell-diagram sections"
    assert "12 elements per cell diagram" in text, f"{cmd}: ceiling is per cell diagram"
    assert "-cell-{row}.svg" in text or "<artefact-base>-cell-" in text, \
        f"{cmd}: must name per-cell .svg files (FR-25)"


def test_umbrella_template_links_populated_cells_to_cell_diagrams():
    text = read(PLUGIN_ROOT / "templates" / "zachman-template.md")
    assert "cell-diagram section" in text, "umbrella must link Populated cells to cell diagrams (FR-24)"
    assert "no diagram link" in text, "umbrella non-Populated cells must show disposition only"


def test_reference_has_cell_diagram_section():
    text = read(REFERENCE)
    assert "## Cell diagrams" in text, "reference must define the per-cell diagram rules"
    assert "-cell-<row>.svg" in text, "reference must name the per-cell .svg convention"


def test_umbrella_template_has_36_cell_matrix():
    text = read(PLUGIN_ROOT / "templates" / "zachman-template.md")
    for perspective in PERSPECTIVES:
        assert perspective in text, f"umbrella template missing {perspective}"
    for interrogative in INTERROGATIVES:
        assert interrogative in text, f"umbrella template missing {interrogative}"
    # 36 cell tokens: {cell_<row>_<interrogative>}
    tokens = re.findall(r"\{cell_(\d+)_(what|how|where|who|when|why)\}", text)
    assert len(tokens) == 36, f"expected 36 cell tokens, found {len(tokens)}"
    assert set(r for r, _ in tokens) == {"1", "2", "3", "4", "5", "6"}
    assert set(c for _, c in tokens) == {"what", "how", "where", "who", "when", "why"}


# --- reference --------------------------------------------------------------

def test_reference_covers_full_matrix():
    text = read(REFERENCE)
    for perspective in PERSPECTIVES:
        assert perspective in text, f"reference missing perspective {perspective}"
    for interrogative in INTERROGATIVES:
        assert interrogative in text, f"reference missing interrogative {interrogative}"
    for code in CODES:
        assert code in text, f"reference missing doc-type {code}"
    for gate in ("Z1", "Z2", "Z3", "Z4", "Z5", "Z6"):
        assert f"**{gate}" in text or f"| **{gate}" in text, f"reference missing gate {gate}"
    assert "6 × 6" in text
    # interrogative -> ArchiMate mapping names the primary families
    for macro in ("Application_DataObject", "Business_Process", "Technology_Node",
                  "Business_Role", "Implementation_Event", "Motivation_Goal"):
        assert macro in text, f"reference ArchiMate mapping missing {macro}"


# --- recipe -----------------------------------------------------------------

def test_reference_cites_official_sources():
    # FR-26 / AC-11.1: dual row naming (legacy label + reification
    # transformation), official citations, and the 1987/1992/v3 chronology.
    text = read(REFERENCE)
    for term in ("Identification", "Definition", "Representation",
                 "Specification", "Configuration", "Instantiation",
                 "ZACHMAN-01-2008-001", "Sowa", "1992", "1987"):
        assert term in text, f"reference missing official-source term: {term}"
    assert "5 rows" in text or "5 × 3" in text or "5 rows × 3" in text, \
        "reference must state the 1987 form was 5 rows × 3 interrogatives"
    assert "postdates 1992" in text, "reference must mark Row 6 as post-1992"


@pytest.mark.parametrize("cmd", list(COMMANDS))
def test_command_cites_sowa_and_zachman_2008(cmd):
    text = read(PLUGIN_ROOT / "commands" / f"{cmd}.md")
    assert "Sowa" in text and "1992" in text, f"{cmd}: missing Sowa & Zachman (1992) citation"
    assert "ZACHMAN-01-2008-001" in text, f"{cmd}: missing Zachman (2008) citation"


def test_recipe_covers_all_commands():
    targets = yaml.safe_load(read(RECIPE))["targets"]
    # FR-19 / AC-9.1: exactly seven targets — the umbrella plus the six
    # interrogatives, no eighth target (in particular no PRIN).
    assert len(targets) == 7, f"recipe must have exactly 7 targets, got {len(targets)}"
    by_id = {t["id"]: t for t in targets}
    assert set(by_id) == set(CODES), f"recipe target ids must be exactly {sorted(CODES)}, got {sorted(by_id)}"
    assert "PRIN" not in by_id, "recipe must not carry a PRIN target"
    for cmd, (code, _name) in COMMANDS.items():
        assert code in by_id, f"recipe missing target {code}"
        assert by_id[code]["skill"] == f"arckit-zachman:{cmd}", \
            f"recipe {code}: skill must be arckit-zachman:{cmd}"
        assert by_id[code]["output"]["type"] == code
    # FR-20 / AC-9.2: every target is independent — empty deps everywhere,
    # including ZHOW (no ZWHA dependency) and no PRIN dependency.
    for code, target in by_id.items():
        assert target.get("deps") == [], \
            f"recipe {code}: deps must be empty [], got {target.get('deps')!r}"
        assert "PRIN" not in str(target), f"recipe {code}: must not mention PRIN"


# --- --next-version (FR-18 / AC-8.4) ----------------------------------------

BASH_HELPERS = (
    REPO_ROOT / "scripts" / "bash" / "generate-document-id.sh",
    REPO_ROOT / "plugins" / "arckit-claude" / "scripts" / "bash" / "generate-document-id.sh",
)
PYTHON_HELPERS = (
    REPO_ROOT / "scripts" / "python" / "generate-document-id.py",
    REPO_ROOT / "plugins" / "arckit-claude" / "scripts" / "python" / "generate-document-id.py",
)


def _run(helper: Path, *args: str) -> str:
    cmd = ["bash", str(helper), *args] if helper.suffix == ".sh" else [sys.executable, str(helper), *args]
    result = subprocess.run(cmd, capture_output=True, text=True, check=True)
    return result.stdout.strip()


@pytest.mark.parametrize("helper", BASH_HELPERS, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_next_version_bash_first_run_is_1_0(helper, tmp_path):
    assert _run(helper, "001", "ZWHA", "--next-version", str(tmp_path)) == "ARC-001-ZWHA-v1.0"


@pytest.mark.parametrize("helper", BASH_HELPERS, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_next_version_bash_rerun_bumps_minor(helper, tmp_path):
    (tmp_path / "ARC-001-ZWHA-v1.0.md").touch()
    assert _run(helper, "001", "ZWHA", "--next-version", str(tmp_path)) == "ARC-001-ZWHA-v1.1"
    (tmp_path / "ARC-001-ZWHA-v1.1.md").touch()
    assert _run(helper, "001", "ZWHA", "--next-version", str(tmp_path)) == "ARC-001-ZWHA-v1.2"


@pytest.mark.parametrize("helper", BASH_HELPERS, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_next_version_bash_ignores_other_projects_and_types(helper, tmp_path):
    for name in ("ARC-001-ZWHA-v1.9.md", "ARC-001-ZWHA-v2.0.md",
                 "ARC-002-ZWHA-v9.9.md", "ARC-001-ZACH-v9.9.md",
                 "ARC-001-ZWHA-v1.x.md"):
        (tmp_path / name).touch()
    assert _run(helper, "001", "ZWHA", "--next-version", str(tmp_path)) == "ARC-001-ZWHA-v2.1"


@pytest.mark.parametrize("helper", BASH_HELPERS, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_next_version_bash_explicit_version_wins(helper, tmp_path):
    (tmp_path / "ARC-001-ZWHA-v2.0.md").touch()
    assert _run(helper, "001", "ZWHA", "3.2", "--next-version", str(tmp_path)) == "ARC-001-ZWHA-v3.2"
    assert _run(helper, "001", "ZWHA", "1.0", "--next-version", str(tmp_path)) == "ARC-001-ZWHA-v1.0"


@pytest.mark.parametrize("helper", PYTHON_HELPERS, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_next_version_python_first_run_is_1_0(helper, tmp_path):
    assert _run(helper, "001", "ZWHA", "--next-version", str(tmp_path)) == "ARC-001-ZWHA-v1.0"


@pytest.mark.parametrize("helper", PYTHON_HELPERS, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_next_version_python_rerun_bumps_minor(helper, tmp_path):
    (tmp_path / "ARC-001-ZWHA-v1.0.md").touch()
    assert _run(helper, "001", "ZWHA", "--next-version", str(tmp_path)) == "ARC-001-ZWHA-v1.1"
    (tmp_path / "ARC-001-ZWHA-v1.1.md").touch()
    assert _run(helper, "001", "ZWHA", "--next-version", str(tmp_path)) == "ARC-001-ZWHA-v1.2"


@pytest.mark.parametrize("helper", PYTHON_HELPERS, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_next_version_python_ignores_other_projects_and_types(helper, tmp_path):
    for name in ("ARC-001-ZWHA-v1.9.md", "ARC-001-ZWHA-v2.0.md",
                 "ARC-002-ZWHA-v9.9.md", "ARC-001-ZACH-v9.9.md",
                 "ARC-001-ZWHA-v1.x.md"):
        (tmp_path / name).touch()
    assert _run(helper, "001", "ZWHA", "--next-version", str(tmp_path)) == "ARC-001-ZWHA-v2.1"


@pytest.mark.parametrize("helper", PYTHON_HELPERS, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_next_version_python_explicit_version_wins(helper, tmp_path):
    (tmp_path / "ARC-001-ZWHA-v2.0.md").touch()
    assert _run(helper, "001", "ZWHA", "3.2", "--next-version", str(tmp_path)) == "ARC-001-ZWHA-v3.2"
    assert _run(helper, "001", "ZWHA", "1.0", "--next-version", str(tmp_path)) == "ARC-001-ZWHA-v1.0"


@pytest.mark.parametrize("cmd", list(COMMANDS))
def test_commands_use_next_version(cmd):
    code, _name = COMMANDS[cmd]
    text = read(PLUGIN_ROOT / "commands" / f"{cmd}.md")
    # No explicit version positional argument: {CODE} is followed directly
    # by --next-version "{project_path}", so re-runs bump instead of
    # overwriting v1.0.
    assert f'generate-document-id.sh" {{P}} {code} --next-version "{{project_path}}"' in text, \
        f"{cmd}: must call generate-document-id.sh {{P}} {code} --next-version \"{{project_path}}\" with no explicit version"


def test_helper_path_exists_in_packaged_plugin():
    # The commands reference ${CLAUDE_PLUGIN_ROOT}/scripts/... — that is
    # the packaged core plugin the Zachman overlay depends on, plus the
    # scripts/ mirror. All four copies must exist and carry --next-version.
    for helper in (*BASH_HELPERS, *PYTHON_HELPERS):
        assert helper.is_file(), f"helper missing: {helper.relative_to(REPO_ROOT)}"
        assert "--next-version" in read(helper), f"{helper.relative_to(REPO_ROOT)}: missing --next-version"


# --- fixture ----------------------------------------------------------------

def test_fixture_puml_one_element_per_interrogative():
    text = read(FIXTURE_PUML)
    assert PINNED_INCLUDE in text
    assert "LAYOUT_TOP_DOWN()" in text
    for macro, alias in (
        ("Motivation_Goal", "why"), ("Business_Process", "how"),
        ("Business_Actor", "who"), ("Application_DataObject", "what"),
        ("Technology_Node", "where"), ("Implementation_Event", "when"),
    ):
        assert f"{macro}({alias}," in text, f"fixture missing {macro}({alias})"
    assert "Rel_Realization" in text and "Rel_Triggering" in text


def test_fixture_svg_self_contained_and_stacked():
    assert FIXTURE_SVG.is_file(), "fixture .svg not rendered — re-run plantuml -tsvg"
    svg = read(FIXTURE_SVG)
    for word in INTERROGATIVES:
        assert word in svg, f"fixture SVG missing label word {word}"
    assert "No such internal sprite" not in svg and "Assumed diagram type" not in svg
    urls = sorted(set(re.findall(r"https?://[^\s\"'<>]+", svg)))
    assert all("w3.org" in u for u in urls), f"non-W3C external URLs: {urls}"
    # layer stack: Motivation above Function/People above Data above Network above Time
    def y_of(word):
        m = re.search(rf'<text[^>]*y="([\d.]+)"[^>]*>([^<]*{word}[^<]*)<', svg)
        assert m, f"no text element for {word}"
        return float(m.group(1))
    assert y_of("Motivation") < y_of("Function")
    assert y_of("Function") < y_of("Data")
    assert y_of("Data") < y_of("Network")
    assert y_of("Network") < y_of("Time")


# --- What (Data) row-scoped macros — EYWA-453 -------------------------------

# Physical rows (4-5) use Technology_DataStore; Row 3 stays Application_DataObject.
# The template, reference, and command must all carry the split, and the
# cell-3/4/5 render-truth fixtures must prove it against the pinned jar.

WHAT_TEMPLATE = PLUGIN_ROOT / "templates" / "zachman-what-template.md"
WHAT_COMMAND = PLUGIN_ROOT / "commands" / "zachman-what.md"
ARCHIMATE_REF = REPO_ROOT / "plugins" / "arckit-claude" / "skills" / "plantuml-syntax" / "references" / "archimate.md"


def _cell_diagram_section(text: str, perspective: int) -> str:
    """Return the PlantUML block of one `### Cell Diagram — Perspective N` section."""
    match = re.search(
        rf"^### Cell Diagram — Perspective {perspective}:.*?\n```plantuml\n(.*?)```",
        text,
        re.MULTILINE | re.DOTALL,
    )
    assert match, f"cell-diagram section for perspective {perspective} not found"
    return match.group(1)


def _element_count(puml_text: str) -> int:
    """Count element macro calls (excludes Rel_* edges and Lay_* placement)."""
    return len(re.findall(
        r"^\s*(?:Application|Business|Technology|Motivation|Strategy|"
        r"Implementation|Physical|Other)_\w+\(",
        puml_text,
        re.MULTILINE,
    ))


def test_what_template_reference_and_command_promote_datastore():
    for path in (WHAT_TEMPLATE, REFERENCE, WHAT_COMMAND):
        text = read(path)
        assert "Technology_DataStore" in text, f"{path.name}: must promote Technology_DataStore"
        # the row split must be explicit, not just the macro name
        assert "perspectives 4" in text, f"{path.name}: must scope Technology_DataStore to perspectives 4-5"
    assert "Technology_DataStore" in read(ARCHIMATE_REF), \
        "archimate.md must document the local Technology_DataStore macro"


def test_what_template_cell_3_stays_application_cell_4_5_use_datastore():
    text = read(WHAT_TEMPLATE)
    cell_3 = _cell_diagram_section(text, 3)
    assert "Application_DataObject" in cell_3, "Row 3 (logical) must stay Application_DataObject"
    assert "Technology_DataStore(" not in cell_3, "Row 3 must not use the physical macro"
    for perspective in (4, 5):
        section = _cell_diagram_section(text, perspective)
        assert "Technology_DataStore" in section, \
            f"perspective {perspective} cell diagram must use Technology_DataStore"


@pytest.mark.parametrize("row", [3, 4, 5])
def test_zwha_physical_fixture_renders_with_row_scoped_macros(row):
    puml = FIXTURE_DIR / f"zwha-cell-{row}.puml"
    svg = FIXTURE_DIR / f"zwha-cell-{row}.svg"
    assert puml.is_file(), f"missing {puml.name}"
    assert svg.is_file(), f"{svg.name} not rendered — re-run plantuml -tsvg"
    text = read(puml)
    assert PINNED_INCLUDE in text and "LAYOUT_TOP_DOWN()" in text
    assert _element_count(text) <= 12, f"cell {row} fixture exceeds the 12-element gate"
    if row == 3:
        assert "Application_DataObject(" in text, "Row 3 fixture must use Application_DataObject"
        assert "Technology_DataStore(" not in text, "Row 3 fixture must stay logical"
    else:
        assert "Technology_DataStore(" in text, f"Row {row} fixture must use Technology_DataStore"
        assert "Application_Component(" not in text, f"Row {row} fixture must not use Application_Component"
        assert "!unquoted procedure Technology_DataStore" in text, \
            f"Row {row} fixture must define the local macro (no stdlib DataStore)"
    svg_text = read(svg)
    urls = sorted(set(re.findall(r"https?://[^\s\"'<>]+", svg_text)))
    assert all("w3.org" in u for u in urls), f"cell {row} SVG not self-contained: {urls}"
    assert "No such internal sprite" not in svg_text and "Assumed diagram type" not in svg_text


def test_zwha_cell_4_fixture_names_the_physical_stores():
    text = read(FIXTURE_DIR / "zwha-cell-4.puml")
    assert 'Technology_DataStore(postgres, "PostgreSQL 16")' in text
    assert 'Technology_DataStore(minio, "MinIO")' in text


def test_zwha_cell_5_fixture_carries_ddl_retention_constraints():
    text = read(FIXTURE_DIR / "zwha-cell-5.puml")
    for entity in ("LedgerEntry", "Bill", "PaymentTransaction", "DepositRecord", "AuditLog"):
        assert f'"{entity} —' in text, f"Row 5 fixture missing persisted entity {entity}"
    assert "DDL" in text and "retention" in text, "Row 5 fixture must carry DDL/retention constraints"
