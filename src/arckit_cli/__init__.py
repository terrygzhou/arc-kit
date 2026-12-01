#!/usr/bin/env python3
"""
ArcKit CLI - The Enterprise Architecture Governance Harness

A toolkit for enterprise architects to manage:
- Architecture principles and governance
- Requirements documentation
- Vendor RFP/SOW generation
- Vendor evaluation and selection
- Design review processes (HLD/DLD)
- Requirements traceability
"""

import ssl

import httpx
import platformdirs
import truststore

ssl_context = truststore.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
client = httpx.Client(verify=ssl_context)

# Importing the commands package registers all commands on ``app``.
from arckit_cli.commands import app  # noqa: F401
from arckit_cli.commands.init import (  # noqa: F401
    AGENT_CONFIG,
    check_tool,
    is_git_repo,
    init_git_repo,
    create_project_structure,
    _copy_templates,
    init,
)
from arckit_cli.commands.migrate import migrate_classification  # noqa: F401
from arckit_cli.commands.misc import check, callback, version  # noqa: F401
from arckit_cli.commands.config import (  # noqa: F401
    config_app,
    _load_config,
    _save_config,
    _is_sensitive_key,
    _get_nested,
    _set_nested,
    _unset_nested,
    _CONFIG_KEYS,
)
from arckit_cli.commands.build import (  # noqa: F401
    build,
    _git_commit,
    _execute_wave_with_artifacts,
    _resolve_skill_path_cli,
)
from arckit_cli.render.banner import BANNER, TAGLINE, console, show_banner  # noqa: F401
from arckit_cli.render.summary import _format_duration, _print_summary  # noqa: F401
from arckit_cli.state.paths import (  # noqa: F401
    get_data_paths,
    resolve_project_path,
    resolve_recipe_path,
)
from arckit_cli.state.build_config import (  # noqa: F401
    _serialize_discovery,
    _serialize_requirements,
    _serialize_stakeholders,
    _load_build_config,
    _resolve_config_path,
)


def main():
    """Main entry point for the ArcKit CLI."""
    app()


if __name__ == "__main__":
    main()
