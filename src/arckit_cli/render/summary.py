"""Build summary rendering helpers."""

from pathlib import Path

from arckit_cli.render.banner import console


def _format_duration(seconds: float) -> str:
    """Format a duration in seconds to a human-readable string."""
    if seconds < 60:
        return f"{seconds:.0f}s"
    minutes = int(seconds // 60)
    secs = int(seconds % 60)
    return f"{minutes}m {secs}s"


def _print_summary(
    state: object,
    recipe: object,
    project_root: Path,
    all_results: list[dict] | None = None,
    total_duration: float | None = None,
):
    """Print a Rich summary table of the build results."""
    from rich.table import Table
    from rich.panel import Panel

    table = Table(show_header=True, header_style="bold cyan", show_edge=True)
    table.add_column("Target", style="green")
    table.add_column("Status")
    table.add_column("Duration", justify="right")
    table.add_column("Tokens", justify="right")
    table.add_column("File")

    if all_results:
        for r in all_results:
            out = r["output_path"]
            file_str = Path(out).name if out else "—"
            table.add_row(
                r["target_id"],
                f"{r['status_icon']} {r['status']}",
                _format_duration(r["duration"]),
                f"{r['tokens']:,}" if r["tokens"] else "—",
                file_str,
            )
    elif state.targets:
        for tid, ts in state.targets.items():
            out = ts.output_path or ""
            file_str = Path(out).name if out else "—"
            if ts.status == "complete":
                icon = "✓"
            elif ts.status == "skipped":
                icon = "⏭"
            else:
                icon = "✗"
            table.add_row(
                tid,
                f"{icon} {ts.status}",
                "—",
                "—",
                file_str,
            )

    # Totals row
    total_targets = len(all_results) if all_results else len(state.targets)
    complete = sum(
        1 for r in (all_results or [{"status": ts.status} for ts in state.targets.values()])
        if r.get("status") == "complete"
    ) if all_results else sum(
        1 for ts in state.targets.values() if ts.status == "complete"
    )
    skipped = sum(
        1 for r in (all_results or [{"status": ts.status} for ts in state.targets.values()])
        if r.get("status") == "skipped"
    ) if all_results else sum(
        1 for ts in state.targets.values() if ts.status == "skipped"
    )
    failed = total_targets - complete - skipped
    total_tokens = sum(
        r.get("tokens", 0) or 0 for r in (all_results or [])
    )

    if total_duration is not None:
        duration_str = _format_duration(total_duration)
    else:
        duration_str = "—"

    summary_text = (
        f"Total: {total_targets} targets, "
        f"[green]{complete} complete[/green], "
        f"[dim]{skipped} skipped[/dim], "
        f"{'[red]' if failed else ''}{failed} failed{'[/red]' if failed else ''}, "
        f"{duration_str}"
        + (f", {total_tokens:,} tokens" if total_tokens else "")
    )

    console.print(table)
    console.print(Panel(summary_text, title="Build Summary", border_style="green"))

