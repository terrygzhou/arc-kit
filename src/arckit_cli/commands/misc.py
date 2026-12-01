"""``arckit check``, ``arckit version`` and the root callback."""

import sys
from pathlib import Path

import typer
from rich.align import Align

from arckit_cli.commands import app
from arckit_cli.render.banner import console, show_banner
from arckit_cli.commands.init import check_tool


@app.command()
def check():
    """Check that all required tools are installed."""
    show_banner()
    console.print("[bold]Checking for installed tools...[/bold]\n")

    tools = {
        "git": "Version control",
        "code": "Visual Studio Code",
    }

    for tool, description in tools.items():
        if check_tool(tool):
            console.print(f"[green]✓[/green] {description} ({tool})")
        else:
            console.print(f"[red]✗[/red] {description} ({tool}) - not found")

    console.print("\n[bold green]ArcKit CLI is ready to use![/bold green]")


@app.callback()
def callback(ctx: typer.Context):
    """Show banner when no subcommand is provided."""
    if (
        ctx.invoked_subcommand is None
        and "--help" not in sys.argv
        and "-h" not in sys.argv
    ):
        show_banner()
        console.print(
            Align.center("[dim]Run 'arckit --help' for usage information[/dim]")
        )
        console.print()


@app.command()
def version():
    """Show ArcKit version."""
    # Try to read version from VERSION file or package metadata
    version = "unknown"
    # Try package metadata first
    try:
        from importlib.metadata import version as get_version
        version = get_version("arckit-cli")
    except Exception:
        # Fallback to VERSION file
        version_path = Path(__file__).parent.parent.parent.parent / "VERSION"
        if version_path.exists():
            version = version_path.read_text().strip()
    console.print(f"arckit {version}")

