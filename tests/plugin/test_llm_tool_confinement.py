"""EYWA-410 security baseline: LLM Read/Write/Glob tools stay in the project.

The model drives these tools and artifact content can nudge it, so `../`,
absolute paths outside the root, and symlinks escaping the root must not
let a build read or overwrite files elsewhere (e.g. ~/.ssh, ~/.config).
"""

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from arckit_cli.llm import _tool_glob, _tool_read, _tool_write


def _project(tmp_path):
    project = tmp_path / "project"
    project.mkdir()
    (project / "inside.txt").write_text("inside", encoding="utf-8")
    outside = tmp_path / "outside.txt"
    outside.write_text("outside", encoding="utf-8")
    return project, outside


def test_read_inside_project_ok(tmp_path):
    project, _ = _project(tmp_path)
    assert _tool_read({"path": "inside.txt"}, project) == "inside"


def test_read_absolute_inside_project_ok(tmp_path):
    project, _ = _project(tmp_path)
    assert _tool_read({"path": str(project / "inside.txt")}, project) == "inside"


def test_read_parent_escape_rejected(tmp_path):
    project, _ = _project(tmp_path)
    result = _tool_read({"path": "../outside.txt"}, project)
    assert result.startswith("Error: path outside project root")


def test_read_absolute_outside_rejected(tmp_path):
    project, outside = _project(tmp_path)
    result = _tool_read({"path": str(outside)}, project)
    assert result.startswith("Error: path outside project root")


def test_read_symlink_escape_rejected(tmp_path):
    project, outside = _project(tmp_path)
    link = project / "link.txt"
    link.symlink_to(outside)
    assert _tool_read({"path": "link.txt"}, project).startswith("Error: path outside")


def test_write_parent_escape_creates_nothing(tmp_path):
    project, _ = _project(tmp_path)
    result = _tool_write({"path": "../escaped.txt", "content": "x"}, project)
    assert result.startswith("Error: path outside project root")
    assert not (tmp_path / "escaped.txt").exists()


def test_write_inside_project_ok(tmp_path):
    project, _ = _project(tmp_path)
    result = _tool_write({"path": "sub/new.txt", "content": "hello"}, project)
    assert result.startswith("Written to ")
    assert (project / "sub" / "new.txt").read_text(encoding="utf-8") == "hello"


def test_glob_root_escape_rejected(tmp_path):
    project, _ = _project(tmp_path)
    result = _tool_glob({"pattern": "*.txt", "root": str(tmp_path)}, project)
    assert result.startswith("Error: root outside project root")


def test_glob_absolute_pattern_rejected(tmp_path):
    project, _ = _project(tmp_path)
    assert _tool_glob({"pattern": str(tmp_path / "*.txt")}, project).startswith(
        "Error: pattern must be relative"
    )


def test_glob_inside_project_ok(tmp_path):
    project, _ = _project(tmp_path)
    assert json.loads(_tool_glob({"pattern": "*.txt"}, project)) == ["inside.txt"]
