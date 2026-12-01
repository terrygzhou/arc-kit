"""``arckit config`` sub-commands and config helpers."""

import typer

from arckit_cli.commands import app
from arckit_cli.config import ConfigError, load_config, save_config
from arckit_cli.render.banner import console


# ---------------------------------------------------------------------------
# Config helpers
# ---------------------------------------------------------------------------


def _load_config():
    """Load config from YAML file; returns empty dict when file does not exist."""
    return load_config()


def _save_config(cfg):
    """Write config dict to the resolved YAML file (project-level when present,
    otherwise the global user config; creates parent dir if needed)."""
    return save_config(cfg)


def _is_sensitive_key(key: str) -> bool:
    """Return True if *key* is a dotted config path for a secret value."""
    leaf = key.split(".")[-1].lower()
    return leaf in ("api_key", "token", "secret")


def _get_nested(data, dotted_key):
    """Resolve a dotted key (e.g. 'llm.base_url') into a nested dict."""
    parts = dotted_key.split(".")
    current = data
    for part in parts:
        if isinstance(current, dict):
            current = current.get(part)
        else:
            return None
    return current


def _set_nested(data, dotted_key, value):
    """Set a value at the path implied by a dotted key, creating intermediate dicts."""
    parts = dotted_key.split(".")
    current = data
    for part in parts[:-1]:
        if part not in current or not isinstance(current[part], dict):
            current[part] = {}
        current = current[part]
    current[parts[-1]] = value


def _unset_nested(data, dotted_key):
    """Remove a leaf key from a nested dict."""
    parts = dotted_key.split(".")
    current = data
    for part in parts[:-1]:
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return  # key does not exist — nothing to remove
    if isinstance(current, dict) and parts[-1] in current:
        del current[parts[-1]]


# Registered config keys (informational, used for listing)
_CONFIG_KEYS = [
    "llm.provider", "llm.base_url", "llm.model", "llm.api_key",
    "llm.max_tokens", "llm.temperature", "llm.context_window",
    "project.default_recipe", "project.default_ai", "project.recipes_dir",
]


# ---------------------------------------------------------------------------
# arckit config sub-commands
# ---------------------------------------------------------------------------
config_app = typer.Typer(help="Manage ArcKit configuration (YAML)")

# Local LLM management (setup, status, models, test)
from arckit_cli.local import local_app

app.add_typer(local_app, name="local")

app.add_typer(config_app, name="config")


@config_app.command(name="set")
def _config_set(key: str = typer.Argument(..., help="Dot-notation key (e.g. llm.base_url)"),
                value: str = typer.Argument(..., help="Value to set")):
    """Set a configuration key."""
    try:
        cfg = _load_config()
    except ConfigError as exc:
        console.print(f"[red]Config error:[/red] {exc}")
        raise typer.Exit(1) from None
    _set_nested(cfg, key, value)
    _save_config(cfg)
    if _is_sensitive_key(key):
        console.print(f"[green]✓[/green] Set {key} = {'*' * 8 + '...'}")
    else:
        console.print(f"[green]✓[/green] Set {key} = {value}")


@config_app.command(name="get")
def _config_get(key: str = typer.Argument(..., help="Dot-notation key (e.g. llm.base_url)")):
    """Get the value for a single configuration key."""
    try:
        cfg = _load_config()
    except ConfigError as exc:
        console.print(f"[red]Config error:[/red] {exc}")
        raise typer.Exit(1) from None
    val = _get_nested(cfg, key)
    if val is None:
        console.print(f"[red]Error:[/red] Key '{key}' not found")
        raise typer.Exit(1)
    if _is_sensitive_key(key):
        console.print("*" * 8 + "...")
    else:
        console.print(val)


@config_app.command(name="list")
def _config_list():
    """List all configuration keys and their values."""
    try:
        cfg = _load_config()
    except ConfigError as exc:
        console.print(f"[red]Config error:[/red] {exc}")
        raise typer.Exit(1) from None
    if not cfg:
        console.print("[yellow]No configuration set yet. Use 'arckit config set' to add keys.[/yellow]")
        return
    # Flatten nested dict into dot-notation keys for display
    def flatten(d, prefix=""):
        items = []
        for k, v in d.items():
            full_key = f"{prefix}{k}" if not prefix else f"{prefix}.{k}"
            if isinstance(v, dict):
                items.extend(flatten(v, full_key))
            else:
                items.append((full_key, v))
        return items

    flat = flatten(cfg)
    if flat:
        table_rows = []
        for k, v in flat:
            display_value = "*" * 8 + "..." if _is_sensitive_key(k) else str(v)
            table_rows.append((k, display_value))
        from rich.table import Table
        t = Table(show_header=True, header_style="bold cyan")
        t.add_column("Key", style="cyan")
        t.add_column("Value")
        for row in table_rows:
            t.add_row(*row)
        console.print(t)
    else:
        console.print("[yellow]Configuration file exists but is empty.[/yellow]")


@config_app.command(name="show")
def config_show():
    """Display the full configuration as YAML."""
    try:
        cfg = _load_config()
    except ConfigError as exc:
        console.print(f"[red]Config error:[/red] {exc}")
        raise typer.Exit(1) from None
    if not cfg:
        console.print("[yellow]No configuration set yet. Use 'arckit config set' to add keys.[/yellow]")
        return

    # Flatten with masking, then rebuild YAML that way
    def flatten(d, prefix=""):
        items = []
        for k, v in d.items():
            full_key = f"{prefix}{k}" if not prefix else f"{prefix}.{k}"
            if isinstance(v, dict):
                items.extend(flatten(v, full_key))
            else:
                display_value = "***" if _is_sensitive_key(full_key) else v
                items.append((full_key, display_value))
        return items

    lines = ["# ArcKit configuration (sensitive values masked)"]
    for key, value in flatten(cfg):
        lines.append(f"{key}: {value}")
    console.print("\n".join(lines))


@config_app.command(name="unset")
def config_unset(key: str = typer.Argument(..., help="Dot-notation key to remove")):
    """Remove a configuration key."""
    try:
        cfg = _load_config()
    except ConfigError as exc:
        console.print(f"[red]Config error:[/red] {exc}")
        raise typer.Exit(1) from None
    _unset_nested(cfg, key)
    _save_config(cfg)
    console.print(f"[green]✓[/green] Unset {key}")

