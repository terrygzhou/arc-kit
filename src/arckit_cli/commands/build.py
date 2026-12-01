"""``arckit build`` command and its helpers."""

import asyncio
import os
import re
import signal
import subprocess
import sys
import threading
import time
from pathlib import Path

import typer

from arckit_cli.commands import app
from arckit_cli.config import ConfigError
from arckit_cli.render.banner import console
from arckit_cli.render.summary import _format_duration, _print_summary
from arckit_cli.state.paths import get_data_paths, resolve_project_path, resolve_recipe_path
from arckit_cli.state.build_config import _load_build_config, _resolve_config_path


def _git_commit(project_path: Path, message: str) -> bool:
    """Run git add + commit in the project directory. Returns True on success."""
    try:
        subprocess.run(
            ["git", "add", "."],
            cwd=str(project_path),
            capture_output=True,
            timeout=10,
        )
        result = subprocess.run(
            ["git", "commit", "-m", message, "--allow-empty"],
            cwd=str(project_path),
            capture_output=True,
            timeout=10,
        )
        return result.returncode == 0
    except (subprocess.SubprocessError, FileNotFoundError):
        return False


@app.command()
def build(
    project: str = typer.Argument(
        ".", help="Project ID or path (e.g. '001', '.', or directory path)"
    ),
    recipe: str = typer.Option(
        "togaf-adm-full", "--recipe", help="Recipe name (resolves via precedence)"
    ),
    plan: bool = typer.Option(
        False, "--plan", help="Dry run — print wave plan, do not execute"
    ),
    resume: bool = typer.Option(
        False, "--resume", help="Resume from last incomplete wave"
    ),
    target: str = typer.Option(
        None, "--target", help="Build only this target and its dependencies"
    ),
    refresh: str = typer.Option(
        None, "--refresh", help="Force-rebuild this target and downstream"
    ),
    no_commit: bool = typer.Option(
        False, "--no-commit", help="Skip per-wave git commits"
    ),
    parallel: int = typer.Option(
        4, "--parallel", help="Max concurrent LLM calls per wave"
    ),
    base_url: str = typer.Option(
        None, "--base-url", help="Override LLM base URL"
    ),
    model: str = typer.Option(
        None, "--model", help="Override LLM model"
    ),
    config: str = typer.Option(
        None, "--config", help="Path to build-config.yaml with structured placeholder values"
    ),
    no_diagrams: bool = typer.Option(
        False, "--no-diagrams",
        help="Skip post-build PlantUML diagram consolidation",
    ),
):
    """Execute an ArcKit recipe against a project (DAG → waves → LLM execution)."""

    from arckit_cli.recipe import (
        Target, Wave as RecipeWave, load_recipe, validate_recipe, compute_waves,
    )
    from arckit_cli.state import (
        State, load_state, save_state, mark_target_complete,
        mark_target_failed, is_target_stale, mark_target_skipped,
    )
    from arckit_cli.llm import (
        LLMConfig, resolve_config, execute_wave,
    )
    from rich.table import Table
    from rich.console import Group
    from datetime import datetime

    console.print()
    console.print("[bold cyan]ArcKit Build[/bold cyan]")
    console.print(f"  Project: [green]{project}[/green]")
    console.print(f"  Recipe:  [green]{recipe}[/green]")
    console.print()

    # ── 1. Resolve project path ──────────────────────────────────────────
    project_root = resolve_project_path(project)
    if not (project_root / ".arckit").exists():
        console.print(
            f"[yellow]Warning:[/yellow] '{project_root}' does not appear to be "
            "an ArcKit project (no .arckit/ directory). "
            "Running `arckit init` first is recommended."
        )

    # ── 2. Resolve recipe path ───────────────────────────────────────────
    try:
        recipe_path = resolve_recipe_path(recipe, project_root)
    except FileNotFoundError as exc:
        console.print(f"[red]Error:[/red] {exc}")
        raise typer.Exit(1)

    console.print(f"  Recipe file: [cyan]{recipe_path}[/cyan]")

    # ── 3. Load and validate recipe ──────────────────────────────────────
    try:
        recipe_obj = load_recipe(str(recipe_path))
    except (FileNotFoundError, ValueError) as exc:
        console.print(f"[red]Error loading recipe:[/red] {exc}")
        raise typer.Exit(1)

    errors = validate_recipe(recipe_obj)
    if errors:
        console.print("[red]Recipe validation errors:[/red]")
        for err in errors:
            console.print(f"  ✗ {err}")
        raise typer.Exit(1)

    console.print(f"  Loaded: [green]{recipe_obj.name}[/green] "
                  f"(v{recipe_obj.schema_version}, {len(recipe_obj.targets)} targets)")

    # ── 4. Compute waves ─────────────────────────────────────────────────
    enabled: set[str] = set()
    excluded: set[str] = set()

    # --target filters to a single target (and its deps are kept implicitly)
    if target:
        # Find matching target IDs
        all_ids = [t.id for t in recipe_obj.targets]
        import fnmatch
        matched = [tid for tid in all_ids if fnmatch.fnmatch(tid, target)]
        if matched:
            enabled = set(matched)
        else:
            console.print(f"[red]Error:[/red] No target matches '{target}'")
            console.print(f"  Available targets: {', '.join(all_ids)}")
            raise typer.Exit(1)

    waves = compute_waves(recipe_obj, enabled, excluded, filter_targets=enabled if target else None)

    # ── 5. Plan mode ─────────────────────────────────────────────────────
    if plan:
        console.print("[bold]Wave Plan:[/bold]")
        for wave in waves:
            targets = [t.id for t in wave.targets]
            console.print(
                f"  [cyan]Wave {wave.number}[/cyan]: "
                f"[magenta]{', '.join(targets)}[/magenta]"
            )
        console.print(
            f"\n  Total: {len(waves)} waves, "
            f"{sum(len(w.targets) for w in waves)} targets"
        )
        raise typer.Exit(0)

    # ── 6. Resolve LLM config ──────────────────────────────────────────
    try:
        llm_config = resolve_config(cli_base_url=base_url, cli_model=model)
    except (ConfigError, RuntimeError) as exc:
        console.print(f"[red]LLM config error:[/red] {exc}")
        raise typer.Exit(1)

    console.print(f"  LLM: [cyan]{llm_config.model}[/cyan] @ {llm_config.base_url}")
    console.print()

    # ── 6b. Load build config (structured placeholders) ───────────────
    config_path = _resolve_config_path(project_root, config)
    if config_path and config_path.exists():
        config_values = _load_build_config(config_path)
        console.print(f"  Build config: [cyan]{config_path}[/cyan]")
        if config_values:
            cfg_keys = [k for k in config_values if k not in ("P_DISC", "P_REQ", "P_STKE", "P_ADMP", "P_BPCM", "P_APP", "P_DATA", "P_TECH", "P_APPR", "P_GAPA", "P_TRANS", "P_BORD", "P_ACHG")]
            if cfg_keys:
                console.print(f"  Placeholders from config: {', '.join(cfg_keys)}")
    else:
        config_values = {}
        if config:
            console.print(f"  [yellow]Config not found: {config}[/yellow]")

    # ── 7. Load or create state ─────────────────────────────────────────
    state = load_state(str(project_root))
    if state is None or resume:
        if state is None:
            state = State(
                version="1.0",
                recipe=recipe_obj.name,
                recipe_path=str(recipe_path),
                project=project_root.name,
            )
        elif resume:
            console.print("[cyan]Resuming previous build...[/cyan]")
    else:
        console.print("[cyan]Fresh build (no previous state).[/cyan]")

    # ── 8. Filter waves based on --resume ───────────────────────────────
    if resume and state.completed_waves:
        waves = [w for w in waves if w.number not in state.completed_waves]
        if not waves:
            console.print(
                "[green]All waves already completed. Nothing to do.[/green]"
            )
            _print_summary(state, recipe_obj, project_root)
            raise typer.Exit(0)

    # --refresh forces specific target + downstream
    refresh_set: set[str] = set()
    if refresh:
        refresh_set = {refresh}

    # ── 9. Execute waves ─────────────────────────────────────────────────
    build_start = time.monotonic()
    all_results: list[dict] = []  # Per-target build results for summary

    # ── 9a. Graceful stop on SIGTERM/SIGINT (EYW-348 defect e) ─────────
    # Harnesses that pipe build stdout through tee|tail kill the whole
    # process group on stop/timeout, so arckit can receive SIGTERM
    # mid-wave. First signal: let the in-flight wave finish, persist
    # state, and exit cleanly (resume with --resume). State is saved
    # per-wave, so a hard kill also leaves a resumable build.
    stop_requested = threading.Event()
    _signal_counts: dict[int, int] = {}

    def _on_build_signal(signum, frame):  # noqa: ARG001 — signal ABI
        stop_requested.set()
        _signal_counts[signum] = _signal_counts.get(signum, 0) + 1
        if _signal_counts[signum] >= 2:
            # Double-tap: the operator wants out now. Per-wave state
            # persistence already keeps the build resumable.
            console.print(
                "\n[red]Second signal received — hard exit "
                "(state is saved per-wave; resume with --resume)[/red]"
            )
            os._exit(143)
        console.print(
            f"\n[yellow]{signal.Signals(signum).name} received — finishing "
            "the current wave, state will be saved "
            "(resume with --resume)[/yellow]"
        )

    for _sig in (signal.SIGTERM, signal.SIGINT):
        signal.signal(_sig, _on_build_signal)

    # Persistent placeholder values — collected once, reused across all waves
    # Map: placeholder → (base_label, default)
    _PLACEHOLDER_BASES: dict[str, tuple[str, str]] = {
        "P": ("Project short ID for artifact naming (e.g. ent-mod)", "001"),
        "NAME": ("Project display name (e.g. Enterprise Modernization)", "myproject"),
        "DISC_SCOPE": ("Discovery scope for current-state capture. Include:\n- Current enterprise systems (applications, platforms, infrastructure)\n- Current business capabilities (and optionally business processes, customer journeys)\n- Business/technology pain points or improvement opportunities", "all enterprise systems"),
        "REQ_SCOPE": ("Requirements focus areas (comma-separated topics)", "cloud migration, PCI-DSS compliance"),
        "STKE_SCOPE": ("Stakeholder priorities to capture (comma-separated)", "CFO cost savings, CTO innovation"),
        # Phase-specific derived placeholders — auto-derived from {P} with inheritance.
        # Labels used only when the user explicitly overrides the default.
        "P_DISC": ("Discovery phase project ID", None),
        "P_REQ": ("Requirements phase project ID", None),
        "P_STKE": ("Stakeholder phase project ID", None),
        "P_ADMP": ("Preliminary phase project ID", None),
        "P_BPCM": ("Business capability phase project ID", None),
        "P_APP": ("Application inventory phase project ID", None),
        "P_DATA": ("Data architecture phase project ID", None),
        "P_TECH": ("Technology architecture phase project ID", None),
        "P_APPR": ("Application rationalization phase project ID", None),
        "P_GAPA": ("Gap analysis phase project ID", None),
        "P_TRANS": ("Transition planning phase project ID", None),
        "P_BORD": ("Architecture board phase project ID", None),
        "P_ACHG": ("Change management phase project ID", None),
    }
    # Phase context per target (target_id → ADM phase description)
    _TARGET_PHASES: dict[str, str] = {
        "PRIN": "Preliminary: Foundations",
        "DISC": "Preliminary: Current State Discovery",
        "REQ": "Phase A: Requirements Vision",
        "STKE": "Phase A: Stakeholder Alignment",
        "STRATEGY": "Phase A: Strategic Positioning",
        "ADMP": "Preliminary Phase",
        "BPCM": "Phase B: Business Capability",
        "APP": "Phase C: Application Inventory",
        "DATA": "Phase C: Data Architecture",
        "TECH": "Phase D: Technology Architecture",
        "APPR": "Phase C/D: Rationalization",
        "GAPA": "Phase E: Gap Analysis",
        "TRANS": "Phase F: Transition Planning",
        "BORD": "Governance: Architecture Board",
        "ACHG": "Phase H: Change Management",
        "REPO": "Phase G: Repository Synthesis",
    }
    # Persistent placeholder values — load from state, seed with project defaults
    wave_values: dict[str, str] = {
        "P": "001",
        "NAME": project_root.name,
    }
    # Placeholders that must never be re-derived: values supplied by
    # persisted state (--resume), the build-config file, or an explicit
    # user override. Auto-derivation ({P_<ID>} from {P}) only fills keys
    # that were never explicitly supplied, so resume/config values are
    # not clobbered back to '{P}-{ID}' (EYW-348 defect d).
    _protected_placeholders: set[str] = set()
    # Merge with previously collected values from state
    if state.wave_values:
        wave_values.update(state.wave_values)
        _protected_placeholders.update(state.wave_values.keys())

    # ── Load build config (if available) ──────────────────────────────
    # Config values override seeds but NOT --resume state values.
    # On fresh builds, config takes full precedence.
    if not resume:
        config_path = _resolve_config_path(project_root, config)
        if config_path and config_path.exists():
            config_values = _load_build_config(config_path)
            console.print(f"  Build config: [cyan]{config_path}[/cyan]")
            cfg_main = [k for k in config_values
                        if k not in ("P_DISC", "P_REQ", "P_STKE", "P_ADMP", "P_BPCM",
                                     "P_APP", "P_DATA", "P_TECH", "P_APPR", "P_GAPA",
                                     "P_TRANS", "P_BORD", "P_ACHG")]
            if cfg_main:
                console.print(f"  Placeholders from config: {', '.join(cfg_main)}")
            _protected_placeholders.update(config_values.keys())
            wave_values.update(config_values)
        elif config:
            console.print(f"  [yellow]Config not found: {config}[/yellow]")

    # Phase IDs that get {P_<ID>} derived from {P}
    _PHASE_IDS = ["DISC", "REQ", "STKE", "ADMP", "BPCM", "APP", "DATA", "TECH",
                  "APPR", "GAPA", "TRANS", "BORD", "ACHG"]
    # Track user overrides — overridden keys never re-derived
    _user_overrides: set[str] = set()
    _last_base_p: list[str | None] = [None]

    def _derive_p_placeholders():
        """Auto-derive {P_<ID>} from {P}.

        Fills keys that were never explicitly supplied (state, build
        config, or user override — see ``_protected_placeholders`` and
        ``_user_overrides``) and re-derives them only when the {P} value
        itself changes between waves.
        """
        base_p = wave_values.get("P") or project_root.name
        p_changed = base_p != _last_base_p[0]
        _last_base_p[0] = base_p
        for phase_id in _PHASE_IDS:
            key = f"P_{phase_id}"
            if key in _protected_placeholders or key in _user_overrides:
                continue
            if not p_changed and key in wave_values:
                continue
            wave_values[key] = f"{base_p}-{phase_id}"

    # Initial derivation (from seed or state)
    _derive_p_placeholders()

    for wave in waves:
        # Re-derive each wave — picks up any newly captured {P} or {NAME}
        _derive_p_placeholders()
        wave_number = wave.number
        wave_start = time.monotonic()

        # Filter out already-complete targets (--resume)
        active_targets: list[Target] = []
        skip_count = 0
        for t in wave.targets:
            # First check state-based skipping (--resume)
            _ts = state.targets.get(t.id)
            if resume and _ts is not None and _ts.status == "complete":
                skip_count += 1
                continue
            if refresh_set and t.id not in refresh_set:
                # Check if it's downstream of refresh target
                # For simplicity, only skip if already complete
                if _ts is not None and _ts.status == "complete":
                    skip_count += 1
                    continue
            active_targets.append(t)

        if not active_targets:
            console.print(
                f"  [dim]Wave {wave_number}[/dim]: "
                f"[green]all targets up-to-date[/green]"
            )
            state.completed_waves.append(wave_number)
            save_state(str(project_root), state)
            continue

        # ── Check file existence BEFORE prompting (deduplicated helper) ──
        def _check_target_file_exists(target: Target) -> str | None:
            """Resolve candidate paths and return existing file path, or None."""
            if not target.output:
                return None
            possible_paths: list[str] = []
            if "path" in target.output:
                possible_paths.append(target.output["path"])
            elif "project" in target.output:
                artifact = f"ARC-001-{target.output.get('type', 'OUT')}-v1.0.md"
                possible_paths.append(f"projects/{target.output['project']}/{artifact}")
                for pid in (wave_values.get('P', ''), project_root.name):
                    if pid:
                        possible_paths.append(f"projects/{pid}/{artifact}")
                fixture_dir = project_root / ".arckit" / "scripts" / "autoresearch" / "fixtures"
                if fixture_dir.is_dir():
                    for sd in sorted(fixture_dir.iterdir()):
                        if sd.is_dir():
                            possible_paths.append(str(sd / artifact))
            for raw in possible_paths:
                resolved = raw
                for k, v in wave_values.items():
                    resolved = resolved.replace("{" + k + "}", v)
                if not Path(resolved).is_absolute():
                    resolved = str(project_root / resolved)
                if Path(resolved).is_file():
                    return resolved
            return None

        # Filter active_targets by file existence BEFORE prompting
        still_active: list[Target] = []
        early_skipped: list[Target] = []
        for t in active_targets:
            existing_path = _check_target_file_exists(t)
            if existing_path:
                console.print(
                    f"  [dim]⏭ {t.id}: skipped (file exists: {Path(existing_path).name})[/dim]"
                )
                early_skipped.append(t)
            else:
                still_active.append(t)

        # Replace active_targets with non-file-satisfied targets
        active_targets = still_active

        # Mark early-skipped targets in state
        for t in early_skipped:
            existing_path = _check_target_file_exists(t)
            if existing_path:
                mark_target_skipped(state, t.id, existing_path)
                all_results.append({
                    "target_id": t.id,
                    "status": "skipped",
                    "status_icon": "[dim]⏭[/dim]",
                    "duration": 0,
                    "tokens": 0,
                    "output_path": existing_path,
                })

        if not active_targets:
            console.print(
                f"  [dim]Skipping wave (all targets have valid outputs)[/dim]"
            )
            state.completed_waves.append(wave_number)
            save_state(str(project_root), state)
            continue

        target_ids = [t.id for t in active_targets]
        console.print(
            f"  [bold]Wave {wave_number}[/bold]: "
            f"[magenta]{', '.join(target_ids)}[/magenta]"
            + (f" (skipped {skip_count + len(early_skipped)})" if skip_count + len(early_skipped) else "")
        )

        # Determine which placeholders are needed by remaining active targets
        needed_placeholders: set[str] = set()
        for t in active_targets:
            if t.args:
                for m in re.finditer(r"\{(\w+)\}", str(t.args)):
                    needed_placeholders.add(m.group(1))
            if t.output:
                for v in t.output.values():
                    for m in re.finditer(r"\{(\w+)\}", str(v)):
                        needed_placeholders.add(m.group(1))

        # Prompt only for uncollected placeholders needed by remaining targets
        uncollected = needed_placeholders - set(wave_values.keys())
        if uncollected and sys.stdin.isatty():
            console.print()
            console.print("[yellow]Wave requires placeholder values:[/yellow]")
            try:
                for placeholder in sorted(uncollected):
                    base_label, default = _PLACEHOLDER_BASES.get(placeholder, (placeholder, ""))
                    target_ids = []
                    for t in active_targets:
                        if re.search(r"\{" + placeholder + r"\}", str(t.args or "") + str(t.output or {})):
                            target_ids.append(t.id)
                    if target_ids:
                        phases = [_TARGET_PHASES.get(tid) or tid for tid in target_ids]
                        label = f"[{', '.join(phases)}] {base_label}"
                    else:
                        label = base_label
                    result = typer.prompt(f"  {label}", default=default)
                    value = result if result.strip() else default
                    wave_values[placeholder] = value
                    # Track override: if user typed something different from the default,
                    # mark as user-overridden so _derive_p_placeholders won't clobber it
                    if placeholder.startswith("P_") and result.strip() != default:
                        _user_overrides.add(placeholder)
            except (EOFError, KeyboardInterrupt):
                console.print("[yellow]  (Aborted — using defaults)[/yellow]")

        # Resolve targets
        import dataclasses
        resolved_targets: list[Target] = []
        for t in active_targets:
            resolved_args = str(t.args) if t.args else ""
            for k, v in wave_values.items():
                resolved_args = resolved_args.replace("{" + k + "}", v)
            resolved_output = None
            if t.output:
                resolved_output = {}
                for out_k, out_v in t.output.items():
                    resolved_output[out_k] = str(out_v)
                    for k, v in wave_values.items():
                        resolved_output[out_k] = resolved_output[out_k].replace("{" + k + "}", v)
            new_t = t
            if t.args:
                new_t = dataclasses.replace(new_t, args=resolved_args)
            if resolved_output:
                new_t = dataclasses.replace(new_t, output=resolved_output)
            resolved_targets.append(new_t)

        active_targets = resolved_targets

        # ── Check dependencies for remaining targets ──
        def _dep_satisfied(dep_id: str) -> bool:
            ts = state.targets.get(dep_id)
            if ts and ts.status in ("complete", "skipped"):
                return True
            # Check dep file exists on disk
            for cand in recipe_obj.targets:
                if cand.id == dep_id:
                    return _check_target_file_exists(cand) is not None
            return False

        targets_to_execute: list[Target] = []
        targets_skipped: list[tuple[Target, str]] = []
        for t in active_targets:
            # Only required deps block execution; optional_deps never block
            deps_complete = all(_dep_satisfied(dep_id) for dep_id in t.deps)
            if not deps_complete:
                # Hard block: skip targets with unsatisfied required deps
                missing = [d for d in t.deps if not _dep_satisfied(d)]
                console.print(
                    f"  [yellow]⏭ {t.id}: skipped (missing required deps: {', '.join(missing)})[/yellow]"
                )
                continue
            existing_path = _check_target_file_exists(t)
            if existing_path:
                console.print(
                    f"  [dim]⏭ {t.id}: skipped (file exists: {Path(existing_path).name})[/dim]"
                )
                targets_skipped.append((t, existing_path))
                continue
            targets_to_execute.append(t)

        # Mark skipped targets in state
        for t, existing_path in targets_skipped:
            mark_target_skipped(state, t.id, existing_path)
            all_results.append({
                "target_id": t.id,
                "status": "skipped",
                "status_icon": "[dim]⏭[/dim]",
                "duration": 0,
                "tokens": 0,
                "output_path": existing_path,
            })

        active_targets = targets_to_execute

        if not active_targets:
            console.print("  [dim]Skipping wave (all targets have valid outputs)[/dim]")
            save_state(str(project_root), state)
            continue

        # NOW build tasks_for_wave from resolved targets
        tasks_for_wave: list[tuple[Target, Path, dict]] = []
        for t in active_targets:
            # Resolve skill path
            try:
                skill_path = _resolve_skill_path_cli(t.skill, project_root)
            except FileNotFoundError as exc:
                console.print(f"  [red]✗ {t.id}[/red] {exc}")
                mark_target_failed(state, t.id, str(exc))
                save_state(str(project_root), state)
                raise typer.Exit(1)

            # Gather input artifacts from dependency outputs
            # Summarize to avoid context overflow (raw artifacts can be 50K+ tokens)
            def _summarize_artifact(content: str, max_chars: int = 8000) -> str:
                """Summarize artifact: keep headings/structure, trim body text."""
                if len(content) <= max_chars:
                    return content
                # Keep title and first few sections, truncate rest
                lines = content.split("\n")
                result_lines: list[str] = []
                section_count = 0
                max_sections = 3
                for line in lines:
                    if line.startswith("#"):
                        result_lines.append(line)
                        section_count += 1
                        if section_count > max_sections:
                            result_lines.append(f"\n... ({len(lines) - len(result_lines)} lines omitted for brevity)")
                            break
                    elif line.strip() and not line.startswith("#"):
                        if section_count <= max_sections:
                            result_lines.append(line)
                if len(result_lines) < len(lines):
                    result_lines.append(f"\n[Truncated: full artifact not shown]")
                return "\n".join(result_lines)

            # ── Gather input artifacts from deps (state + disk) ──
            def _get_dep_file_path(dep_id: str) -> str | None:
                # 1. State-recorded output path (placeholder-expanded,
                #    cumulatively — each substitution builds on the last)
                dep_state = state.targets.get(dep_id)
                if dep_state and dep_state.output_path:
                    ps = str(dep_state.output_path)
                    for k, v in wave_values.items():
                        ps = ps.replace("{" + k + "}", str(v))
                    if Path(ps).is_file():
                        return ps
                    if not Path(ps).is_absolute():
                        ps = str(project_root / ps)
                    if Path(ps).is_file():
                        return ps

                # 2. Recipe-disk resolution (conventional + fixture paths)
                for cand in recipe_obj.targets:
                    if cand.id == dep_id:
                        path = _check_target_file_exists(cand)
                        if path:
                            return path

                # 3. Last resort: artifact basename under any projects/ dir.
                #    Recovers when placeholder values drifted between runs
                #    (e.g. an older build clobbered P_<ID> values into
                #    state) instead of leaving input_artifacts empty.
                for cand in recipe_obj.targets:
                    if cand.id != dep_id or not cand.output:
                        continue
                    if "project" in cand.output or "type" in cand.output:
                        basename = (
                            f"ARC-001-{cand.output.get('type', 'OUT')}-v1.0.md"
                        )
                    elif "path" in cand.output:
                        basename = Path(str(cand.output["path"])).name
                    else:
                        continue
                    projects_dir = project_root / "projects"
                    if not projects_dir.is_dir():
                        break
                    matches = sorted(projects_dir.rglob(basename))
                    if matches:
                        return str(matches[0])
                return None

            input_artifacts: dict[str, str] = {}
            # Gather from required deps (always present) + optional deps (if available)
            all_dep_ids = list(t.deps) + list(t.optional_deps)
            for dep_id in all_dep_ids:
                dep_path = _get_dep_file_path(dep_id)
                if dep_path and Path(dep_path).is_file():
                    raw = Path(dep_path).read_text(encoding="utf-8", errors="replace")
                    input_artifacts[dep_id] = _summarize_artifact(raw)

            # Loud warning when a required dep's artifact cannot be
            # resolved: the target would run without input context, which
            # is how degenerate re-read loops burn the tool budget
            # (EYW-348 defect c).
            missing = [d for d in t.deps if d not in input_artifacts]
            if missing:
                console.print(
                    f"  [yellow]⚠ {t.id}: dependency artifact not found for "
                    f"{', '.join(missing)} — target will run without input "
                    f"context (check the dependency target's output path)[/yellow]"
                )

            tasks_for_wave.append((t, skill_path, input_artifacts))

        # Execute wave via asyncio
        wave_results = asyncio.run(
            _execute_wave_with_artifacts(
                wave, tasks_for_wave, llm_config, project_root, parallel
            )
        )

        # Process results
        for result in wave_results:
            duration = time.monotonic() - wave_start

            # Determine output path for state tracking
            output_path = result.output_path or ""
            input_files: list[str] = []
            declared_output = False
            for t in active_targets:
                if t.id == result.target_id and t.output:
                    declared_output = True
                    # Handle output formats: {"path": "..."} or {"project": "...", "type": "..."}
                    if "path" in t.output:
                        output_path = t.output["path"]
                    elif "project" in t.output:
                        # Construct conventional path: projects/{project}/{type}.md
                        output_path = f"projects/{t.output['project']}/ARC-001-{t.output.get('type', 'OUT')}-v1.0.md"
                    # Expand to absolute path
                    if output_path and not Path(output_path).is_absolute():
                        output_path = str(project_root / output_path)
                    if output_path:
                        input_files = [
                            str(project_root / "**/*.md"),
                            str(project_root / "projects" / "**/*.md"),
                        ]

            if result.status == "success":
                # Resolve output path — guard against empty/invalid paths
                resolved_path = None
                if output_path and Path(output_path).is_file():
                    resolved_path = output_path
                elif result.output_path and Path(result.output_path).is_file():
                    resolved_path = result.output_path

                if resolved_path:
                    mark_target_complete(state, result.target_id, resolved_path, input_files)
                    status_icon = "[green]✓[/green]"
                    status_label = "complete"
                else:
                    # No declared artifact found on disk. A target that
                    # declares an output must not close without it —
                    # record a failure so --resume re-runs the target
                    # instead of a phantom completion (EYW-348 defect b).
                    if declared_output:
                        mark_target_failed(
                            state, result.target_id,
                            f"target reported success but the declared "
                            f"output artifact was not found "
                            f"(expected: {output_path or result.output_path})",
                        )
                        status_icon = "[red]✗[/red]"
                        status_label = "failed"
                    else:
                        # No declared output (advisory target): a clean
                        # model stop is a valid completion.
                        from arckit_cli.state import TargetState as _TS
                        import datetime as _dt
                        state.targets[result.target_id] = _TS(
                            status="complete",
                            output_path=result.output_path,
                            completed_at=_dt.datetime.now(_dt.timezone.utc).isoformat(),
                        )
                        status_icon = "[green]✓[/green]"
                        status_label = "complete"
            else:
                mark_target_failed(
                    state, result.target_id, result.error or "unknown error"
                )
                status_icon = "[red]✗[/red]"
                status_label = "failed"

            elapsed = time.monotonic() - wave_start
            all_results.append({
                "target_id": result.target_id,
                "status": status_label,
                "status_icon": status_icon,
                "duration": elapsed,
                "tokens": result.tokens_used,
                "output_path": output_path,
            })

            console.print(
                f"    {status_icon} {result.target_id}: "
                            f"[{'green' if status_label == 'complete' else 'red'}]"
                            f"{status_label}[/{'green' if status_label == 'complete' else 'red'}]"
                            f" ({result.tokens_used:,} tokens)"
            )

            if status_label == "failed":
                fail_error = (
                    result.error
                    or "declared output artifact not found on disk"
                )
                console.print(f"      [red]Error: {fail_error}[/red]")
                # Halt on failure by default
                save_state(str(project_root), state)
                console.print(
                    "\n[red]Build halted due to failed target.[/red]"
                    " Use --continue (future flag) to proceed."
                )
                _print_summary(state, recipe_obj, project_root, all_results)
                raise typer.Exit(1)

        wave_duration = time.monotonic() - wave_start
        state.completed_waves.append(wave_number)
        state.wave_values = wave_values
        save_state(str(project_root), state)

        console.print(
            f"  [dim]Wave {wave_number} done in "
            f"{_format_duration(wave_duration)}[/dim]"
        )

        # Per-wave git commit
        if not no_commit:
            commit_msg = f"arckit: wave {wave_number} ({', '.join(target_ids)})"
            if _git_commit(project_root, commit_msg):
                console.print(f"  [dim]Committed: {commit_msg}[/dim]")
            else:
                console.print(
                    f"  [yellow]Warning:[/yellow] Git commit failed (wave {wave_number})"
                )

        # Graceful-stop checkpoint: this wave's state is persisted, so a
        # stop here is cleanly resumable.
        if stop_requested.is_set():
            console.print(
                f"\n[bold]Build stopped by signal after wave {wave_number} — "
                f"state saved. Resume with:\n"
                f"  arckit build {project} --resume[/bold]"
            )
            raise typer.Exit(143)

    # ── 9b. Post-build diagram consolidation (EYW-348 defect f) ───────
    # Sweep doc-inline ArchiMate PlantUML blocks into .puml sidecars and
    # render self-contained .svg files under each project's diagrams/
    # folder. Views whose generation step deferred SVG delivery (pinned
    # jar unavailable) are completed here; re-runs are idempotent.
    if not no_diagrams:
        from arckit_cli.diagrams import consolidate_project_diagrams
        console.print()
        console.print("[bold]Post-build diagram consolidation...[/bold]")
        diagram_summary = consolidate_project_diagrams(project_root)
        console.print(
            f"  {diagram_summary['docs_scanned']} docs scanned, "
            f"{diagram_summary['blocks_found']} inline PlantUML blocks, "
            f"{diagram_summary['puml_written']} .puml written, "
            f"{diagram_summary['rendered']} .svg rendered, "
            f"{diagram_summary['unchanged']} unchanged, "
            f"{diagram_summary['pending']} pending"
        )
        # Linking / coverage step (EYW-345): surface docs that gained no
        # diagrams, stale per-phase folders, and orphaned sidecars so the
        # human can decide to prune or regenerate.
        if diagram_summary.get("docs_without_blocks"):
            console.print(
                f"  [yellow]⚠ {diagram_summary['docs_without_blocks']} docs "
                "have no inline PlantUML blocks — check that every "
                "artefact type that should carry an ArchiMate view does "
                "(e.g. ADMP/BPCM/STKE gaps noted in EYW-345)[/yellow]"
            )
        for stale_dir in diagram_summary.get("stale_folders", []):
            console.print(
                f"  [yellow]⚠ stale project folder {stale_dir} holds "
                "artefacts but no inline PlantUML blocks — likely left "
                "behind by an older build with clobbered {P_<ID>} values; "
                "consolidate into the canonical folder and re-run the "
                "diagram sweep[/yellow]"
            )
        for dup_name, folders in diagram_summary.get(
            "duplicate_sidecars", {}
        ).items():
            console.print(
                f"  [yellow]⚠ duplicate diagram sidecar {dup_name} "
                f"materialised in {len(folders)} folders "
                f"({', '.join(folders)}) — likely a canonical vs stale "
                "per-phase build split; the SVG links in the artefacts "
                "cannot disambiguate which is canonical, so consolidate "
                "the stale folder and re-run the diagram sweep[/yellow]"
            )
        if diagram_summary.get("orphaned"):
            console.print(
                f"  [yellow]⚠ {diagram_summary['orphaned']} diagram "
                "sidecars are orphaned (source document no longer exists) "
                "— prune manually if stale[/yellow]"
            )
        for svg_path, refs in diagram_summary["external_refs"].items():
            console.print(
                f"  [yellow]⚠ {svg_path} references non-W3C external URLs "
                f"(self-containment violation): {', '.join(refs)}[/yellow]"
            )
        if diagram_summary["pending"]:
            console.print(
                "  [yellow]⚠ Pending SVGs: pinned PlantUML jar or Java not "
                "available — set PLANTUML_JAR (or install Java) and re-run "
                "to complete the renders[/yellow]"
            )
    else:
        console.print("[dim]Skipping post-build diagram consolidation "
                      "(--no-diagrams)[/dim]")

    # ── 10. Post-build hooks ────────────────────────────────────────────
    if recipe_obj.post_build_hooks:
        console.print()
        console.print("[bold]Post-build hooks...[/bold]")
        for hook in recipe_obj.post_build_hooks:
            hook_name = hook.get("name", "unknown")
            console.print(f"  - {hook_name}: [dim]skipped (hooks not implemented yet)[/dim]")
    else:
        console.print()
        console.print("[dim]No post-build hooks defined[/dim]")

    # ── 11. Summary ─────────────────────────────────────────────────────
    total_duration = time.monotonic() - build_start
    console.print()
    _print_summary(state, recipe_obj, project_root, all_results, total_duration)


async def _execute_wave_with_artifacts(
    wave,  # Wave from arckit_cli.recipe
    tasks: list[tuple],
    config,  # LLMConfig
    project_path: Path,
    max_parallel: int = 4,
) -> list:
    """Execute wave targets with pre-resolved artifacts.

    Wraps the llm.execute_wave logic but accepts already-gathered artifacts
    so the build command can inject dependency outputs from prior waves.
    """
    from arckit_cli.llm import execute_target, ExecutionResult

    semaphore = asyncio.Semaphore(max_parallel)

    async def _run(target: object, skill_path: Path, artifacts: dict) -> object:
        async with semaphore:
            return await execute_target(
                target, config, project_path, skill_path, artifacts
            )

    coros = [_run(t, sp, a) for t, sp, a in tasks]
    raw = await asyncio.gather(*coros, return_exceptions=True)

    results: list = []
    for i, r in enumerate(raw):
        if isinstance(r, BaseException):
            results.append(
                ExecutionResult(
                    target_id=tasks[i][0].id,
                    status="failed",
                    error=str(r),
                )
            )
        else:
            results.append(r)

    return results


def _resolve_skill_path_cli(skill_name: str, project_path: Path) -> Path:
    """Resolve a skill name to an absolute file path.

    Precedence:
        1. Direct path (absolute or relative)
        2. extensions/arckit-codex/skills/arckit-{name}/SKILL.md
        3. plugins/*/commands/{command}.md
        4. .agents/skills/arckit-{name}/SKILL.md
        5. Installed package share dirs (Codex, OpenCode, Copilot, etc.)

    Strips 'arckit:' prefix from skill names (e.g. 'arckit:principles' → 'principles').
    """
    # Direct path (absolute or relative to project)
    direct = Path(skill_name)
    if direct.is_absolute() and direct.is_file():
        return direct
    if not direct.is_absolute() and (project_path / direct).is_file():
        return project_path / direct

    # Strip 'arckit:' prefix for command name lookup
    cmd_name = skill_name
    if cmd_name.startswith("arckit:"):
        cmd_name = cmd_name[len("arckit:"):]

    search_paths: list[tuple[str, Path]] = []

    # 1. Codex skills directory (project-local)
    skill_file = project_path / "extensions" / "arckit-codex" / "skills" / f"arckit-{cmd_name}" / "SKILL.md"
    search_paths.append(("Codex skills", skill_file))
    if skill_file.is_file():
        return skill_file

    # 2. Search all plugin commands dirs (project-local)
    plugin_base = project_path / "plugins"
    if plugin_base.is_dir():
        for plugin_cmd_dir in sorted(plugin_base.glob("arckit-*/commands")):
            cmd_file = plugin_cmd_dir / f"{cmd_name}.md"
            search_paths.append((f"plugin: {plugin_cmd_dir.parent.name}", cmd_file))
            if cmd_file.is_file():
                return cmd_file

    # 3. Also check .agents/skills/ (from arckit init)
    agent_skill = project_path / ".agents" / "skills" / f"arckit-{cmd_name}" / "SKILL.md"
    search_paths.append((".agents/skills", agent_skill))
    if agent_skill.is_file():
        return agent_skill

    # 4. Installed package share directories (fallback for pipx/git installs)
    try:
        data_paths = get_data_paths()  # type: ignore[name-defined]

        # 4a. Codex skills (share/arckit/extensions/arckit-codex/skills/arckit-{name}/SKILL.md)
        codex_skills = data_paths.get("codex_skills")
        if codex_skills and codex_skills.is_dir():
            sf = codex_skills / f"arckit-{cmd_name}" / "SKILL.md"
            search_paths.append(("share: Codex skills", sf))
            if sf.is_file():
                return sf

        # 4b. OpenCode commands (share/arckit/extensions/arckit-opencode/commands/arckit.{name}.md)
        oc_commands = data_paths.get("opencode_commands")
        if oc_commands and oc_commands.is_dir():
            cf = oc_commands / f"arckit.{cmd_name}.md"
            search_paths.append(("share: OpenCode commands", cf))
            if cf.is_file():
                return cf

        # 4c. Copilot prompts (share/arckit/extensions/arckit-copilot/prompts/arckit-{name}.prompt.md)
        cp_prompts = data_paths.get("copilot_prompts")
        if cp_prompts and cp_prompts.is_dir():
            pf = cp_prompts / f"arckit-{cmd_name}.prompt.md"
            search_paths.append(("share: Copilot prompts", pf))
            if pf.is_file():
                return pf
    except Exception:
        # get_data_paths() may fail if package is installed via pipx with missing data files
        # Step 5 below provides a direct fallback
        pass

    # 5. Direct pipx share path (fallback in case get_data_paths() fails)
    for pipx_share in [
        Path.home() / ".local" / "pipx" / "venvs" / "arckit-cli" / "share" / "arckit",
        Path.home() / ".local" / "share" / "arckit",
    ]:
        share_ext = pipx_share / "extensions"
        if share_ext.exists():
            # 5a. Codex skills
            sf = share_ext / "arckit-codex" / "skills" / f"arckit-{cmd_name}" / "SKILL.md"
            search_paths.append(("direct share: Codex skills", sf))
            if sf.is_file():
                return sf
            # 5b. OpenCode commands
            cf = share_ext / "arckit-opencode" / "commands" / f"arckit.{cmd_name}.md"
            search_paths.append(("direct share: OpenCode commands", cf))
            if cf.is_file():
                return cf
            # 5c. Copilot prompts
            pf = share_ext / "arckit-copilot" / "prompts" / f"arckit-{cmd_name}.prompt.md"
            search_paths.append(("direct share: Copilot prompts", pf))
            if pf.is_file():
                return pf

    # All search paths exhausted
    path_list = "\n".join(f"  - {p}" for _, p in search_paths)
    raise FileNotFoundError(
        f"Skill '{skill_name}' not found at:\n"
        f"{path_list}"
    )

