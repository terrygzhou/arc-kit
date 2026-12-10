"""Rule-table schema + determinism regression tests for `risk derive`.

Covers the openspec change `risk-derive-per-item`:

1. The `risk` command documents the `.arckit/risk-rules.yaml` rule-table
   schema (a "Rule table" section) and the `derive` sub-action, including the
   no-artefact clause.
2. The fixture rule table under `tests/plugin/fixtures/risk-derive/` conforms
   to that schema (structure, value ranges, 4T vocabulary, category
   declarations, trigger coverage).
3. Derivation is deterministic: applying the rule table to the fixture
   register twice produces a byte-identical derived table, every emitted row
   records the rule that fired and its evidence basis, and the roll-up flags
   appetite exceedances.

The derivation engine below is a generic reference implementation used only
to pin fixture behaviour (per design.md risk mitigation (c)); it contains no
project-specific logic — all project concepts live in the fixture rule table.

Runnable both ways:

    python3 tests/plugin/test_risk_derive_rules.py   # standalone
    pytest tests/plugin/test_risk_derive_rules.py    # pytest
"""

import json
import os
import re
import sys

import yaml

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
FIXTURE_DIR = os.path.join(REPO_ROOT, "tests", "plugin", "fixtures", "risk-derive")
RULES_PATH = os.path.join(FIXTURE_DIR, "risk-rules.yaml")
REGISTER_PATH = os.path.join(FIXTURE_DIR, "scores.json")
RISK_COMMAND_PATH = os.path.join(
    REPO_ROOT, "plugins", "arckit-claude", "commands", "risk.md"
)

VALID_4TS = {"Tolerate", "Treat", "Transfer", "Terminate"}
VALID_OPS = {"equals", "not_equals", "lt", "lte", "gt", "gte", "exists", "any_equals"}
REQUIRED_RULE_KEYS = {
    "id",
    "category",
    "when",
    "inherentLikelihood",
    "inherentImpact",
    "residual",
    "response",
    "evidenceBasis",
}


# --------------------------------------------------------------------------
# Generic deterministic derivation engine (test-only reference implementation)
# --------------------------------------------------------------------------


def _resolve_field(item, dotted_path):
    """Resolve a dotted field path against an item dict; None when absent."""
    node = item
    for part in dotted_path.split("."):
        if not isinstance(node, dict) or part not in node:
            return None
        node = node[part]
    return node


def _condition_holds(item, condition):
    op = condition["op"]
    field = condition["field"]
    if op == "exists":
        return _resolve_field(item, field) is not None
    actual = _resolve_field(item, field)
    if op == "any_equals":
        # field holds a mapping of records; fires when any record's subfield
        # equals the condition value.
        if not isinstance(actual, dict):
            return False
        subfield = condition.get("subfield")
        return any(
            isinstance(record, dict)
            and record.get(subfield) == condition["value"]
            for record in actual.values()
        )
    if actual is None:
        return False
    if op == "equals":
        return actual == condition["value"]
    if op == "not_equals":
        return actual != condition["value"]
    try:
        left = float(actual)
    except (TypeError, ValueError):
        return False
    right = float(condition["value"])
    if op == "lt":
        return left < right
    if op == "lte":
        return left <= right
    if op == "gt":
        return left > right
    if op == "gte":
        return left >= right
    raise ValueError(f"unsupported op: {op}")


def apply_rules(rules, register):
    """Apply the rule table to the register deterministically.

    Items are processed in sorted key order; rules are evaluated in rule-table
    order; the FIRST fired rule anchors category / inherent L x I / residual /
    4T for the item, while ALL fired rules are recorded for auditability.
    Returns (rows, no_rule_items) where each row is a dict with keys:
    item, category, inherent_likeliness... (see keys below).
    """
    items = register["items"]
    rows = []
    no_rule = []
    for key in sorted(items):
        item = items[key]
        fired = [rule for rule in rules if all(
            _condition_holds(item, cond) for cond in rule["when"]
        )]
        if not fired:
            no_rule.append(key)
            continue
        primary = fired[0]
        rows.append(
            {
                "item": key,
                "category": primary["category"],
                "inherentLikelihood": primary["inherentLikelihood"],
                "inherentImpact": primary["inherentImpact"],
                "inherentScore": primary["inherentLikelihood"] * primary["inherentImpact"],
                "residualLikelihood": primary["residual"]["likelihood"],
                "residualImpact": primary["residual"]["impact"],
                "response": primary["response"],
                "rulesFired": [rule["id"] for rule in fired],
                "evidenceBasis": primary["evidenceBasis"].strip(),
            }
        )
    return rows, no_rule


def render_derived_table(rules, register, project_id):
    """Render the derived per-item view + roll-up as deterministic text."""
    rows, no_rule = apply_rules(rules, register)
    lines = []
    lines.append(f"## Derived per-item risk view: project {project_id}")
    lines.append("")
    lines.append(
        "| Item | Category | Inherent L×I | Inherent | Residual L×I | "
        "Residual | 4T | Rule(s) fired | Evidence basis |"
    )
    lines.append(
        "|------|----------|--------------|----------|--------------|----------|----|--------------|----------------|"
    )
    for row in rows:
        residual_score = row["residualLikelihood"] * row["residualImpact"]
        lines.append(
            f"| {row['item']} | {row['category']} | "
            f"{row['inherentLikelihood']}×{row['inherentImpact']} | "
            f"{row['inherentScore']} | "
            f"{row['residualLikelihood']}×{row['residualImpact']} | "
            f"{residual_score} | {row['response']} | "
            f"{', '.join(row['rulesFired'])} | "
            f"{row['evidenceBasis']} |"
        )
    lines.append("")
    if no_rule:
        lines.append("## Items with no rule fired (architect judgement required)")
        lines.append("")
        for key in no_rule:
            lines.append(f"- {key}")
        lines.append("")
    return "\n".join(lines), rows, no_rule


def compute_rollup(rules, register, rows):
    """Per-group maxima + appetite exceedance flagging (rollup config driven)."""
    rollup = register.get("_rollup") or rules.get("_rollup")
    groups = {}
    for row in rows:
        groups.setdefault(row["category"], []).append(row)
    metric_key = "inherentScore"
    out = []
    for category in sorted(groups):
        cap = register.get("_caps", {}).get(category)
        group_max = max(row[metric_key] for row in groups[category])
        out.append(
            {
                "category": category,
                "items": len(groups[category]),
                "max": group_max,
                "cap": cap,
                "exceeds": cap is not None and group_max > cap,
            }
        )
    return out


# --------------------------------------------------------------------------
# Fixtures
# --------------------------------------------------------------------------


def load_fixture_rules():
    with open(RULES_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_fixture_register():
    with open(REGISTER_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def load_risk_command():
    with open(RISK_COMMAND_PATH, "r", encoding="utf-8") as f:
        return f.read()


# --------------------------------------------------------------------------
# 1. Command documentation contract (RED until the derive sub-action ships)
# --------------------------------------------------------------------------


def test_command_documents_rule_table_schema():
    """risk.md must define the .arckit/risk-rules.yaml schema."""
    content = load_risk_command()
    assert re.search(r"^##+ .*Rule table", content, re.MULTILINE), (
        "risk.md must contain a 'Rule table' section documenting the "
        ".arckit/risk-rules.yaml schema"
    )
    for key in ("register", "categories", "rules", "rollup", "appetiteCap"):
        assert key in content, f"rule-table schema section must document '{key}'"


def test_command_documents_derive_subaction():
    """risk.md must document the derive sub-action and its no-artefact clause."""
    content = load_risk_command()
    assert "derive" in content, "risk.md must document the derive sub-action"
    assert re.search(r"derive\s+--project=NNN", content), (
        "risk.md must show the 'derive --project=NNN' invocation"
    )
    assert "risk-rules.yaml" in content, (
        "risk.md must reference the .arckit/risk-rules.yaml rule table"
    )
    # No-artefact clause: derive emits guidance, never a doc-type artefact.
    assert re.search(
        r"(SHALL NOT|must not|does not write|emits no artefact|no artefact)",
        content,
        re.IGNORECASE,
    ), "risk.md must carry the derive no-artefact clause"
    # Frontmatter argument-hint advertises the sub-action.
    assert re.search(r"argument-hint:.*derive", content), (
        "risk.md frontmatter argument-hint must mention derive"
    )


# --------------------------------------------------------------------------
# 2. Fixture rule-table schema validation
# --------------------------------------------------------------------------


def test_fixture_rule_table_schema():
    """The fixture rule table conforms to the documented schema."""
    rules_doc = load_fixture_rules()
    assert set(rules_doc) == {"register", "categories", "rules", "rollup"}

    register = rules_doc["register"]
    assert isinstance(register.get("path"), str) and register["path"]
    assert isinstance(register.get("itemKey"), str) and register["itemKey"]

    categories = rules_doc["categories"]
    assert len(categories) >= 2, "fixture needs >= 2 categories"
    caps = set()
    for name, cat in categories.items():
        assert isinstance(cat.get("appetiteCap"), int), (
            f"category '{name}' needs an integer appetiteCap"
        )
        assert 1 <= cat["appetiteCap"] <= 25
        caps.add(cat["appetiteCap"])
    assert len(caps) >= 2, "categories must have DISTINCT appetite caps"

    rules = rules_doc["rules"]
    assert len(rules) >= 3, "fixture needs >= 3 rules"
    seen_ids = set()
    for rule in rules:
        assert set(rule) == REQUIRED_RULE_KEYS, (
            f"rule '{rule.get('id')}' keys must be exactly {sorted(REQUIRED_RULE_KEYS)}"
        )
        assert rule["id"] not in seen_ids, f"duplicate rule id {rule['id']}"
        seen_ids.add(rule["id"])
        assert rule["category"] in categories, (
            f"rule '{rule['id']}' references undeclared category"
        )
        assert rule["response"] in VALID_4TS
        for key in ("inherentLikelihood", "inherentImpact"):
            assert isinstance(rule[key], int) and 1 <= rule[key] <= 5, (
                f"rule '{rule['id']}' {key} must be an integer 1-5"
            )
        residual = rule["residual"]
        assert set(residual) == {"likelihood", "impact"}
        for key in ("likelihood", "impact"):
            assert isinstance(residual[key], int) and 1 <= residual[key] <= 5
        assert residual["likelihood"] <= rule["inherentLikelihood"]
        assert residual["impact"] <= rule["inherentImpact"]
        assert isinstance(rule["evidenceBasis"], str) and rule["evidenceBasis"].strip()
        assert isinstance(rule["when"], list) and rule["when"], (
            f"rule '{rule['id']}' needs at least one condition"
        )
        for cond in rule["when"]:
            assert cond["op"] in VALID_OPS, f"unsupported op {cond['op']}"
            assert isinstance(cond["field"], str) and cond["field"]
            if cond["op"] == "any_equals":
                assert cond.get("subfield"), "any_equals needs a subfield"
                assert "value" in cond
            elif cond["op"] != "exists":
                assert "value" in cond

    rollup = rules_doc["rollup"]
    assert rollup.get("groupBy") == ["category"]
    assert rollup.get("metric") == "inherentScore"
    assert rollup.get("flagExceedances") is True


def test_fixture_rule_table_trigger_coverage():
    """Fixture covers gate-fail, evidence-coverage, and threshold triggers."""
    rules = load_fixture_rules()["rules"]
    ops_fields = [
        (cond["op"], cond["field"]) for rule in rules for cond in rule["when"]
    ]
    # gate-fail trigger: any_equals over a gate mapping
    assert any(
        op == "any_equals" and "gate" in field.lower() for op, field in ops_fields
    ), "fixture must cover a gate-fail trigger"
    # evidence-coverage trigger: numeric threshold on an evidence-coverage field
    assert any(
        op in {"lt", "lte"} and "evidence" in field.lower()
        for op, field in ops_fields
    ), "fixture must cover an evidence-coverage trigger"
    # threshold trigger: numeric comparison on a score/weighted-total field
    assert any(
        op in {"lt", "lte", "gt", "gte"}
        and ("score" in field.lower() or "weighted" in field.lower())
        for op, field in ops_fields
    ), "fixture must cover a threshold trigger"


# --------------------------------------------------------------------------
# 3. Determinism + auditability + roll-up
# --------------------------------------------------------------------------


def _derivetwice():
    rules_doc = load_fixture_rules()
    register = load_fixture_register()
    register["_caps"] = {
        name: cat["appetiteCap"] for name, cat in rules_doc["categories"].items()
    }
    register["_rollup"] = rules_doc["rollup"]
    first, _, _ = render_derived_table(rules_doc["rules"], register, "001")
    second, _, _ = render_derived_table(rules_doc["rules"], register, "001")
    return first, second, rules_doc, register


def test_derivation_is_deterministic():
    """Same fixture -> byte-identical derived table across two runs."""
    first, second, _, _ = _derivetwice()
    assert first == second, "derived table is not deterministic"
    assert first.strip(), "derived table is empty"


def test_every_row_is_rule_attributed():
    """Every emitted row records the rule(s) that fired and an evidence basis."""
    _, _, rules_doc, register = _derivetwice()
    rows, no_rule = apply_rules(rules_doc["rules"], register)
    assert rows, "fixture must produce derived rows"
    known_ids = {rule["id"] for rule in rules_doc["rules"]}
    for row in rows:
        assert row["rulesFired"], f"row {row['item']} has no fired rule"
        assert set(row["rulesFired"]) <= known_ids
        assert row["evidenceBasis"].strip(), f"row {row['item']} lacks evidence basis"
        assert row["category"] in rules_doc["categories"]
        assert row["response"] in VALID_4TS
    # No-rule items are listed explicitly, never dropped silently.
    assert "freshservice" in no_rule


def test_first_fired_rule_anchors_the_row():
    """Omnissa fires two rules; the first in rule-table order anchors it."""
    _, _, rules_doc, register = _derivetwice()
    rows, _ = apply_rules(rules_doc["rules"], register)
    by_item = {row["item"]: row for row in rows}
    omnissa = by_item["omnissa"]
    assert omnissa["rulesFired"] == ["R-MQ-GATE-FAIL", "R-EVIDENCE-GAP"]
    assert omnissa["category"] == "compliance-gates"
    assert omnissa["inherentScore"] == 16  # 4x4 from the first fired rule
    camunda = by_item["camunda"]
    assert camunda["rulesFired"] == ["R-MQ-GATE-FAIL"]
    assert by_item["servicenow"]["rulesFired"] == ["R-HIGH-WEIGHTED-SCORE"]


def test_rollup_flags_appetite_exceedances():
    """Roll-up computes per-group maxima and flags category appetite breaches."""
    _, _, rules_doc, register = _derivetwice()
    rows, _ = apply_rules(rules_doc["rules"], register)
    rollup = compute_rollup(rules_doc, register, rows)
    by_cat = {entry["category"]: entry for entry in rollup}
    gates = by_cat["compliance-gates"]
    assert gates["max"] == 16
    assert gates["cap"] == 12
    assert gates["exceeds"] is True
    adoption = by_cat["technology-adoption"]
    assert adoption["max"] == 2
    assert adoption["cap"] == 9
    assert adoption["exceeds"] is False


# --------------------------------------------------------------------------
# Standalone runner
# --------------------------------------------------------------------------

if __name__ == "__main__":
    failures = 0
    for name, fn in sorted(globals().items()):
        if name.startswith("test_") and callable(fn):
            try:
                fn()
                print(f"PASS {name}")
            except AssertionError as exc:
                failures += 1
                print(f"FAIL {name}: {exc}")
            except Exception as exc:  # noqa: BLE001 - report, don't crash
                failures += 1
                print(f"ERROR {name}: {exc!r}")
    sys.exit(1 if failures else 0)