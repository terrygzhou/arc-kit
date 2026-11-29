"""Recipe dual-interpreter parity test (EYWA-43, task 3).

Recipe YAML is interpreted by two independent code paths:

* **Python CLI** -- ``src/arckit_cli/recipe.py``: schema validation
  (``_validate_raw``/``validate_recipe``) plus dependency-DAG / wave
  computation (``compute_waves``) driving ``arckit build``.
* **Claude skill** -- the ``arckit-build`` skill
  (``plugins/arckit-claude/skills/arckit-build/SKILL.md``) documents the
  same recipe schema ("Recipe schema (v1)") and the wave algorithm its
  orchestrator follows; the executable embodiment of that skill-side
  validator is ``scripts/check_recipes.py`` (run separately in CI by the
  "Recipe sanity linter" step).

``recipe.py``'s own header docstring concedes the two implementations must
be kept in sync by hand. This test is the guardrail:

1. **Schema contract parity** -- every canonical recipe satisfies the
   top-level + per-target contract that BOTH interpreters document
   (SKILL.md table vs ``_validate_raw``), and the SKILL.md filename-stem
   rule.
2. **Wave parity** -- on the maximal view (every optional target enabled),
   ``recipe.py::compute_waves`` and the skill-side algorithm produce the
   identical wave ordering for every recipe.
3. **Skill doc -> shipped YAML round-trip** -- every recipe named in
   SKILL.md's built-in-recipes table resolves to a shipped YAML file that
   the Python CLI can load and validate.
4. **Reject-parity (round-trip, negative direction)** -- both
   interpreters reject the same malformed inputs (unresolved dep, cycle,
   duplicate ID, missing top-level key).

``recipe.py`` is loaded by file path (not via the ``arckit_cli`` package)
so the test runs under bare ``pytest`` with only ``pyyaml`` installed --
no typer/rich/platformdirs -- which is how CI runs it (``lint-markdown.yml``).
"""

from __future__ import annotations

import fnmatch
import importlib.util
import re
import sys
from pathlib import Path

import pytest
import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
SKILL_MD = REPO_ROOT / "plugins" / "arckit-claude" / "skills" / "arckit-build" / "SKILL.md"

# The canonical recipe set, same globs as scripts/check_recipes.py. The
# nested mirrors under plugins/arckit-claude/plugins/** are byte-identical
# copies synced by scripts/sync-claude-plugin-layout.py and are NOT
# re-validated here.
RECIPE_GLOBS = [
    "plugins/arckit-*/recipes/*.yaml",
    "plugins/arckit-claude/skills/arckit-build/recipes/*.yaml",
]

# SKILL.md "Recipe schema (v1)": required per-target fields (the `Required`
# column of its schema table).
SKILL_REQUIRED_TARGET_FIELDS = ("id", "skill", "args", "output", "deps")
# SKILL.md top-level contract (check_recipes.py REQUIRED_TOP_KEYS +
# defaults.version).
REQUIRED_TOP_KEYS = {"recipe", "schema_version", "targets", "defaults"}
# Both interpreters currently implement schema v1 only.
SUPPORTED_SCHEMA_VERSION = 1

# Claude Code's concurrent-subagent cap (same constant as check_recipes.py).
CONCURRENCY_CAP = 20


def _load_recipe_module():
    """Load src/arckit_cli/recipe.py directly (no arckit_cli package import)."""
    path = REPO_ROOT / "src" / "arckit_cli" / "recipe.py"
    spec = importlib.util.spec_from_file_location("_arckit_recipe_parity", path)
    if spec is None or spec.loader is None:
        raise ImportError(f"could not build an import spec for {path}")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def recipe_mod():
    return _load_recipe_module()


# --- skill-side reference interpreter ------------------------------------
# Verbatim mirror of scripts/check_recipes.py::compute_waves (the skill's
# documented wave algorithm, "Dep resolution" section of SKILL.md). CI
# runs check_recipes.py separately; if the two drift, this test and that
# linter disagree on the truth -- keep them in lockstep.


def skill_waves(targets, target_id_set):
    """(waves, unresolved) using the skill-side algorithm. `unresolved` is
    non-empty only when a cycle or unsatisfiable dep leaves targets that can
    never enter a wave. Mirrors check_recipes.py::compute_waves exactly."""
    deps = {}
    for t in targets:
        resolved = set()
        for dep in t.get("deps") or []:
            if "*" in dep:
                resolved |= {tid for tid in target_id_set if fnmatch.fnmatch(tid, dep)}
            elif dep in target_id_set:
                resolved.add(dep)
        deps[t["id"]] = resolved - {t["id"]}

    pending, done, waves = set(target_id_set), set(), []
    while pending:
        wave = sorted(tid for tid in pending if deps[tid] <= done)
        if not wave:
            return waves, sorted(pending)
        waves.append(wave)
        pending -= set(wave)
        done |= set(wave)
    return waves, []


def skill_validate(recipe_path: Path) -> list[str]:
    """Skill-side schema validation (SKILL.md v1 table + check_recipes.py
    rules). Returns error strings; empty list means accepted."""
    raw = yaml.safe_load(recipe_path.read_text(encoding="utf-8"))
    errors: list[str] = []
    if not isinstance(raw, dict):
        return ["top-level must be a mapping"]

    missing = REQUIRED_TOP_KEYS - set(raw.keys())
    if missing:
        errors.append(f"missing required top-level keys: {sorted(missing)}")
        return errors
    if "version" not in raw.get("defaults", {}):
        errors.append("defaults.version is required")

    targets = raw.get("targets", [])
    if not isinstance(targets, list):
        errors.append("targets must be a list")
        return errors

    ids = [t.get("id") for t in targets if isinstance(t, dict)]
    dupes = {i for i in ids if ids.count(i) > 1}
    if dupes:
        errors.append(f"duplicate target ids: {sorted(dupes)}")

    idset = set(ids)
    for t in targets:
        if not isinstance(t, dict) or "id" not in t:
            errors.append(f"target missing id: {t!r}")
            continue
        for field in SKILL_REQUIRED_TARGET_FIELDS:
            if field not in t:
                errors.append(f"target '{t['id']}' missing required field '{field}'")
        output = t.get("output")
        if isinstance(output, dict):
            for key in ("project", "type"):
                if key not in output:
                    errors.append(f"target '{t['id']}' output missing '{key}'")
        for dep in t.get("deps") or []:
            if "*" in dep:
                if not any(fnmatch.fnmatch(tid, dep) for tid in idset if tid):
                    errors.append(f"target '{t['id']}': glob dep {dep!r} matches no target")
            elif dep not in idset:
                errors.append(f"target '{t['id']}': dep {dep!r} not a target in this recipe")
    return errors


# --- recipe discovery ------------------------------------------------------


def _recipe_paths() -> list[Path]:
    paths: list[Path] = []
    for pattern in RECIPE_GLOBS:
        paths.extend(sorted(REPO_ROOT.glob(pattern)))
    # De-dup (the two globs do not overlap, but be explicit about it).
    seen: set[Path] = set()
    out: list[Path] = []
    for p in paths:
        rp = p.resolve()
        if rp not in seen:
            seen.add(rp)
            out.append(p)
    return out


CANONICAL_RECIPES = _recipe_paths()
assert CANONICAL_RECIPES, "no canonical recipe YAMLs found under plugins/"


# --- 1. schema contract parity ----------------------------------------------


@pytest.mark.parametrize("path", CANONICAL_RECIPES, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_recipe_passes_both_schema_validators(recipe_mod, path: Path):
    """The recipe satisfies the documented contract on BOTH sides.

    Python side: load_recipe (raises on _validate_raw failure) +
    validate_recipe (DAG sanity). Skill side: SKILL.md v1 table via
    skill_validate.
    """
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))

    # Python interpreter must accept the recipe.
    recipe = recipe_mod.load_recipe(str(path))
    py_errors = recipe_mod.validate_recipe(recipe)
    assert not py_errors, f"{path}: Python interpreter rejected the recipe: {py_errors}"

    # Skill interpreter must accept it.
    sk_errors = skill_validate(path)
    assert not sk_errors, f"{path}: skill interpreter rejected the recipe: {sk_errors}"

    # SKILL.md: `recipe` "must match filename stem".
    assert raw["recipe"] == path.stem, (
        f"{path}: recipe name {raw['recipe']!r} does not match filename stem {path.stem!r}"
    )
    # Both interpreters implement schema v1.
    assert raw["schema_version"] == SUPPORTED_SCHEMA_VERSION, (
        f"{path}: schema_version {raw['schema_version']} != v{SUPPORTED_SCHEMA_VERSION}"
    )
    # defaults.version is the substitution source for {V} on both sides.
    assert "version" in raw["defaults"], f"{path}: defaults.version missing"


@pytest.mark.parametrize("path", CANONICAL_RECIPES, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_wave_parity_maximal_view(recipe_mod, path: Path):
    """On the maximal view (every optional target enabled), the two
    interpreters decompose the dependency DAG into identical waves."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))
    idset = {t["id"] for t in raw["targets"]}
    opt_ids = set(raw.get("optional_targets") or {})

    recipe = recipe_mod.load_recipe(str(path))
    py_waves = [
        [t.id for t in wave.targets]
        for wave in recipe_mod.compute_waves(recipe, enabled=opt_ids)
    ]

    sk_waves, unresolved = skill_waves(raw["targets"], idset)
    assert not unresolved, f"{path}: skill-side cycle/unresolved deps: {unresolved}"
    assert py_waves == sk_waves, (
        f"{path}: wave mismatch between interpreters:\n"
        f"  python (recipe.py): {py_waves}\n  skill  (SKILL.md): {sk_waves}"
    )

    # Sanity: the maximal view schedules every target exactly once, and no
    # wave exceeds the concurrent-subagent cap that arckit-build is bound by.
    scheduled = [tid for wave in py_waves for tid in wave]
    assert set(scheduled) == idset and len(scheduled) == len(idset), (
        f"{path}: maximal view must schedule every target exactly once"
    )
    assert all(len(w) <= CONCURRENCY_CAP for w in py_waves), (
        f"{path}: wave wider than the {CONCURRENCY_CAP}-agent cap; arckit-build "
        "is halt-on-fail, so such a wave cannot run"
    )


# --- 2. wave parity -----------------------------------------------------------


def _default_view_active_set(raw: dict) -> set:
    """The target set the default build view activates: non-optional targets
    plus default-on optional targets, after cascade removal of targets whose
    required deps no longer resolve (mirrors the cascade step in
    recipe.py::compute_waves -- a default-on target required-depending on a
    default-off optional target is dropped, e.g. uk-saas SVCASS->AIP)."""
    targets = raw["targets"]
    opt = raw.get("optional_targets") or {}
    active = {
        t["id"]
        for t in targets
        if t["id"] not in opt or opt.get(t["id"], {}).get("default", False)
    }
    by_id = {t["id"]: t for t in targets}
    changed = True
    while changed:
        changed = False
        for tid in list(active):
            for dep in by_id[tid].get("deps") or []:
                if not {i for i in active if fnmatch.fnmatch(i, dep)}:
                    active.discard(tid)
                    changed = True
                    break
    return active


@pytest.mark.parametrize("path", CANONICAL_RECIPES, ids=lambda p: str(p.relative_to(REPO_ROOT)))
def test_default_view_active_set(recipe_mod, path: Path):
    """The Python default view (no --enable/--exclude) activates exactly the
    non-optional targets plus the default-on optional targets, after cascade
    removal -- the active set SKILL.md's optional_targets contract implies."""
    raw = yaml.safe_load(path.read_text(encoding="utf-8"))

    recipe = recipe_mod.load_recipe(str(path))
    default_waves = recipe_mod.compute_waves(recipe)
    active = {t.id for wave in default_waves for t in wave.targets}

    expected = _default_view_active_set(raw)
    assert active == expected, (
        f"{path}: default view activated {sorted(active)}, expected {sorted(expected)}"
    )


# --- 3. skill doc -> shipped YAML round-trip -------------------------------


def _skill_builtin_recipe_names() -> list[str]:
    """Recipe names from SKILL.md's built-in-recipes table."""
    lines = SKILL_MD.read_text(encoding="utf-8").splitlines()
    names: list[str] = []
    in_table = False
    for line in lines:
        if line.startswith("**Built-in recipes**"):
            in_table = True
            continue
        if in_table:
            m = re.match(r"^\|\s*`([\w-]+)`\s*\|", line)
            if m:
                names.append(m.group(1))
            elif line.startswith("|") and names:
                # end of table (header/body lines all start with `name`);
                # stop at the first non-recipe row.
                in_table = False
    assert names, "SKILL.md built-in recipes table not found"
    return names


def test_skill_builtin_recipes_resolve_and_load(recipe_mod):
    """Every recipe SKILL.md ships in its table resolves to a YAML the
    Python CLI can load (the 'vice-versa' half of the round-trip)."""
    names = _skill_builtin_recipe_names()
    for name in names:
        matches = [p for p in CANONICAL_RECIPES if p.stem == name]
        assert matches, (
            f"SKILL.md lists built-in recipe {name!r} but no shipped "
            f"plugins/arckit-*/recipes/{name}.yaml (or skills/arckit-build/recipes/) exists"
        )
        recipe = recipe_mod.load_recipe(str(matches[0]))
        assert not recipe_mod.validate_recipe(recipe), (
            f"SKILL.md lists {name!r} but the Python CLI rejects it"
        )


# --- 4. reject-parity (round-trip, negative direction) ---------------------

_BAD_CASES = {
    "unresolved_dep": {
        "recipe": "bad",
        "schema_version": 1,
        "defaults": {"version": "1.0"},
        "targets": [
            {"id": "A", "skill": "arckit:adr", "args": "", "output": {"project": "P", "type": "ADR"}, "deps": []},
            {"id": "B", "skill": "arckit:adr", "args": "", "output": {"project": "P", "type": "ADR"}, "deps": ["NOPE"]},
        ],
    },
    "cycle": {
        "recipe": "bad",
        "schema_version": 1,
        "defaults": {"version": "1.0"},
        "targets": [
            {"id": "A", "skill": "arckit:adr", "args": "", "output": {"project": "P", "type": "ADR"}, "deps": ["B"]},
            {"id": "B", "skill": "arckit:adr", "args": "", "output": {"project": "P", "type": "ADR"}, "deps": ["A"]},
        ],
    },
    "duplicate_id": {
        "recipe": "bad",
        "schema_version": 1,
        "defaults": {"version": "1.0"},
        "targets": [
            {"id": "A", "skill": "arckit:adr", "args": "", "output": {"project": "P", "type": "ADR"}, "deps": []},
            {"id": "A", "skill": "arckit:adr", "args": "", "output": {"project": "P", "type": "ADR"}, "deps": []},
        ],
    },
    "missing_top_key": {
        "recipe": "bad",
        "schema_version": 1,
        "targets": [
            {"id": "A", "skill": "arckit:adr", "args": "", "output": {"project": "P", "type": "ADR"}, "deps": []},
        ],
    },
}


@pytest.mark.parametrize("case", sorted(_BAD_CASES), ids=lambda c: c)
def test_both_interpreters_reject_malformed_recipes(recipe_mod, tmp_path: Path, case: str):
    """Round-trip, negative direction: the malformed recipe is rejected by
    the Python CLI AND by the skill-side validator -- no interpreter
    silently accepts what the other would halt on."""
    payload = yaml.safe_dump(_BAD_CASES[case], sort_keys=False)
    bad = tmp_path / "bad.yaml"
    bad.write_text(payload, encoding="utf-8")

    # Python side: load fails (missing top-level key) or validate/compute
    # fails (dep errors / cycle).
    py_rejected = False
    try:
        recipe = recipe_mod.load_recipe(str(bad))
        if case in ("unresolved_dep", "duplicate_id"):
            py_rejected = bool(recipe_mod.validate_recipe(recipe))
        if not py_rejected:
            recipe_mod.compute_waves(recipe)  # cycle raises ValueError
    except (ValueError, FileNotFoundError):
        py_rejected = True
    assert py_rejected, f"{case}: Python interpreter accepted the malformed recipe"

    # Skill side: schema-level reject, or the wave algorithm reports
    # unresolved targets (cycle) / the validator reports the dep error.
    sk_errors = skill_validate(bad)
    if not sk_errors:
        raw = yaml.safe_load(payload)
        idset = {t["id"] for t in raw["targets"]}
        _, unresolved = skill_waves(raw["targets"], idset)
        sk_errors = [f"unresolved targets: {unresolved}"] if unresolved else []
    assert sk_errors, f"{case}: skill interpreter accepted the malformed recipe"


# --- keep the skill-side mirror honest --------------------------------------


def test_skill_waves_mirror_matches_check_recipes_source():
    """Guards against the hand-mirrored skill_waves() drifting from
    scripts/check_recipes.py::compute_waves (the executable skill-side
    truth). The mirror is small; a re-alignment is a one-block copy."""
    check_src = (REPO_ROOT / "scripts" / "check_recipes.py").read_text(encoding="utf-8")
    mirror_src = Path(__file__).read_text(encoding="utf-8")
    mirror_block = mirror_src[mirror_src.index("def skill_waves("):]
    mirror_block = mirror_block[: mirror_block.index("\n\ndef skill_validate")]
    # The mirror must reproduce the algorithm's load-bearing lines verbatim.
    for marker in (
        'resolved |= {tid for tid in target_id_set if fnmatch.fnmatch(tid, dep)}',
        "deps[t[\"id\"]] = resolved - {t[\"id\"]}",
        "wave = sorted(tid for tid in pending if deps[tid] <= done)",
    ):
        assert marker in mirror_block, f"skill_waves mirror lost algorithm line: {marker!r}"
        assert marker in check_src, f"check_recipes.py no longer contains {marker!r} -- re-align the mirror"
