"""CLI commands for the ArcKit CLI.

Defines the shared ``app`` typer instance and re-exports the command modules
so importing this package registers all commands on ``app``.
"""

import typer

app = typer.Typer(
    name="arckit",
    help="The Enterprise Architecture Governance Harness",
    add_completion=False,
)

from arckit_cli.commands import init as _init  # noqa: F401,E402
from arckit_cli.commands import migrate as _migrate  # noqa: F401,E402
from arckit_cli.commands import misc as _misc  # noqa: F401,E402
from arckit_cli.commands import config as _config  # noqa: F401,E402
from arckit_cli.commands import build as _build  # noqa: F401,E402

from arckit_cli.commands.config import config_app  # noqa: F401,E402
from arckit_cli.commands.init import init  # noqa: F401,E402
from arckit_cli.commands.migrate import migrate_classification  # noqa: F401,E402
from arckit_cli.commands.misc import check, callback, version  # noqa: F401,E402
from arckit_cli.commands.build import build  # noqa: F401,E402

__all__ = [
    "app",
    "config_app",
    "init",
    "migrate_classification",
    "check",
    "callback",
    "version",
    "build",
]
