"""EYWA-453 reproduction: physical What rows (4-5) need Technology_DataStore.

Rows 1-3 are logical (Application_DataObject / Business_Object); rows 4-5
are physical, so PostgreSQL/MinIO and persisted entities carrying DDL,
retention and storage constraints must use Technology_DataStore. On the
pre-fix template/reference/command only application-family macros are
allowed, so physical rows collapse into application macros.
"""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
SOURCES = {
    "template": REPO_ROOT
    / "plugins/arckit-zachman/templates/zachman-what-template.md",
    "reference": REPO_ROOT / "plugins/arckit-zachman/references/zachman-reference.md",
    "command": REPO_ROOT / "plugins/arckit-zachman/commands/zachman-what.md",
}


def test_physical_rows_allow_technology_datastore():
    for name, path in SOURCES.items():
        text = path.read_text(encoding="utf-8")
        assert "Technology_DataStore" in text, (
            f"{name} ({path.relative_to(REPO_ROOT)}) has no Technology_DataStore: "
            "physical What rows (4-5) can only reuse application-family macros"
        )
