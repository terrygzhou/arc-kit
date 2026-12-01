"""State helpers for the ArcKit CLI.

Re-exports the persistence layer (``.arckit/state.json``), path resolution
helpers, and build-config loading helpers.
"""

from arckit_cli.state.persistence import (
    TargetState,
    State,
    load_state,
    save_state,
    mark_target_complete,
    mark_target_failed,
    mark_target_skipped,
    is_target_stale,
)
from arckit_cli.state.paths import (
    get_data_paths,
    resolve_project_path,
    resolve_recipe_path,
)
from arckit_cli.state.build_config import (
    _serialize_discovery,
    _serialize_requirements,
    _serialize_stakeholders,
    _load_build_config,
    _resolve_config_path,
)

__all__ = [
    "TargetState",
    "State",
    "load_state",
    "save_state",
    "mark_target_complete",
    "mark_target_failed",
    "mark_target_skipped",
    "is_target_stale",
    "get_data_paths",
    "resolve_project_path",
    "resolve_recipe_path",
    "_serialize_discovery",
    "_serialize_requirements",
    "_serialize_stakeholders",
    "_load_build_config",
    "_resolve_config_path",
]
