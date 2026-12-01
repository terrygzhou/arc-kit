"""Path resolution helpers for the ArcKit CLI.

Includes the installed-package data-path resolver, project-path resolution,
and recipe-path resolution (precedence chain).
"""

from pathlib import Path


def _platformdirs():
    """Resolve the platformdirs module at call time.

    Reads it from the ``arckit_cli`` package namespace so tests can
    monkeypatch ``arckit_cli.platformdirs`` and have the change take effect.
    """
    import arckit_cli
    return arckit_cli.platformdirs


def get_data_paths():
    """Get paths to templates, scripts, and commands from installed package or source."""

    def build_paths(base_path):
        """Build the full paths dictionary from a base path."""
        return {
            "templates": base_path / ".arckit" / "templates",
            "scripts": base_path / "scripts",
            "opencode_root": base_path / "extensions" / "arckit-opencode",
            "opencode_commands": base_path / "extensions" / "arckit-opencode" / "commands",
            "opencode_agents": base_path / "extensions" / "arckit-opencode" / "agents",
            "docs_guides": base_path / "docs" / "guides",
            "docs_readme": base_path / "docs" / "README.md",
            "dependency_matrix": base_path / "docs" / "DEPENDENCY-MATRIX.md",
            "workflow_diagrams": base_path / "docs" / "WORKFLOW-DIAGRAMS.md",
            "version": base_path / "VERSION",
            "changelog": base_path / "CHANGELOG.md",
            "codex_references": base_path / "extensions" / "arckit-codex" / "references",
            "codex_templates": base_path / "extensions" / "arckit-codex" / "templates",
            "codex_skills": base_path / "extensions" / "arckit-codex" / "skills",
            "codex_agents": base_path / "extensions" / "arckit-codex" / "agents",
            "codex_hooks": base_path / "extensions" / "arckit-codex" / "hooks",
            "codex_schemas": base_path / "extensions" / "arckit-codex" / "schemas",
            "codex_validator": base_path / "extensions" / "arckit-codex" / "scripts" / "validate-handoff.mjs",
            "codex_config": base_path / "extensions" / "arckit-codex" / "config.toml",
            "copilot_prompts": base_path / "extensions" / "arckit-copilot" / "prompts",
            "copilot_agents": base_path / "extensions" / "arckit-copilot" / "agents",
            "copilot_instructions": base_path / "extensions" / "arckit-copilot" / "copilot-instructions.md",
        }

    # First, check if running from source (development mode)
    # This allows testing local changes without re-installing
    source_root = Path(__file__).parent.parent.parent.parent
    if (source_root / ".arckit").exists() and (source_root / "extensions" / "arckit-codex").exists():
        return build_paths(source_root)

    # Then try to find installed package data
    try:
        # Try to find the shared data directory for uv tool installs
        # uv installs tools in ~/.local/share/uv/tools/{package-name}/share/{package}/
        uv_tools_path = (
            Path.home()
            / ".local"
            / "share"
            / "uv"
            / "tools"
            / "arckit-cli"
            / "share"
            / "arckit"
        )
        if uv_tools_path.exists():
            return build_paths(uv_tools_path)

        # Try to find the shared data directory for regular pip installs
        import site

        for site_dir in site.getsitepackages() + [site.getusersitepackages()]:
            if site_dir:
                # Try site-packages/share/arckit
                share_path = Path(site_dir) / "share" / "arckit"
                if share_path.exists():
                    return build_paths(share_path)

                # Try ../../../share/arckit from site-packages (for system installs)
                share_path = Path(site_dir).parent.parent.parent / "share" / "arckit"
                if share_path.exists():
                    return build_paths(share_path)

        # Try platformdirs approach for other installs
        data_dir = Path(_platformdirs().user_data_dir("arckit"))
        if data_dir.exists():
            return build_paths(data_dir)

    except Exception:
        pass

    # Try pipx installation (macOS/Linux)
    # pipx installs data in ~/.local/pipx/venvs/<name>/share/arckit/
    try:
        pipx_base = Path.home() / ".local" / "pipx" / "venvs" / "arckit-cli"
        # Check inside the venv itself first
        share_path = pipx_base / "share" / "arckit"
        if share_path.exists():
            return build_paths(share_path)
        # Also try ~/.local/share/arckit
        share_path = Path.home() / ".local" / "share" / "arckit"
        if share_path.exists():
            return build_paths(share_path)
    except Exception:
        pass

    # Fallback to source directory if installation check failed
    return build_paths(source_root)


def resolve_project_path(project_arg: str) -> Path:
    """Resolve the project path from the project argument."""
    # If it's an existing directory, use it directly
    p = Path(project_arg).resolve()
    if p.is_dir() and (p / ".arckit").exists():
        return p

    # Check if we're inside an ArcKit project
    cwd = Path.cwd().resolve()
    if (cwd / ".arckit").exists():
        return cwd

    # Check parent directories
    current = cwd
    for _ in range(10):
        if (current / ".arckit").exists():
            return current
        parent = current.parent
        if parent == current:
            break
        current = parent

    # Fall back to cwd
    return cwd


def resolve_recipe_path(recipe_name: str, project_root: Path) -> Path:
    """Resolve a recipe name to a YAML file path via precedence.

    Precedence:
        1. project_root/.arckit/recipes/{recipe}.yaml  (project override)
        2. project_root/plugins/arckit-*/recipes/{recipe}.yaml (community plugins)
        3. project_root/plugins/arckit-*/skills/*/recipes/{recipe}.yaml (nested skills)
        4a. share/arckit/scripts/{recipe}.yaml           (legacy system install)
        4b. share/arckit/plugins/arckit-*/recipes/{recipe}.yaml (installed plugins)
        4c. user_data_dir('arckit')/plugins/arckit-*/recipes/{recipe}.yaml (user-installed plugins)
        5. project_root/scripts/recipes/{recipe}.yaml    (local scripts)
    """
    all_searched: list[tuple[str, Path]] = []

    def try_path(label: str, path: Path) -> Path | None:
        all_searched.append((label, path))
        if path.exists():
            return path
        return None

    # 1. Project override
    override = project_root / ".arckit" / "recipes" / f"{recipe_name}.yaml"
    if try_path("project override", override) is not None:
        return override

    # 2. Community plugins (shallow: plugins/arckit-*/recipes/)
    plugin_base = project_root / "plugins"
    if plugin_base.is_dir():
        for plugin_dir in sorted(plugin_base.glob("arckit-*/recipes")):
            plugin_file = plugin_dir / f"{recipe_name}.yaml"
            if try_path(f"plugin: {plugin_dir.parent.name}", plugin_file) is not None:
                return plugin_file

        # 3. Nested skills (plugins/arckit-*/skills/*/recipes/)
        for skills_recipes in sorted(plugin_base.glob("arckit-*/skills/*/recipes")):
            skill_file = skills_recipes / f"{recipe_name}.yaml"
            label = f"skill: {skills_recipes.parent.name}"
            if try_path(label, skill_file) is not None:
                return skill_file

    # 4. System share directory (for pip/uv installs)
    try:
        data_paths = get_data_paths()  # type: ignore[name-defined]
        # 4a. Check scripts/recipes/ (legacy)
        recipes_base = data_paths.get("scripts")
        if recipes_base and recipes_base.exists():
            for yaml_file in sorted(recipes_base.glob("*.yaml")):
                if yaml_file.stem == recipe_name:
                    if try_path("system share", yaml_file) is not None:
                        return yaml_file
        # 4b. Check share/arckit/plugins/arckit-*/recipes/ (installed plugin recipes)
        share_root = data_paths.get("scripts")
        if share_root:
            plugins_base = share_root.parent / "plugins"
            if plugins_base.exists():
                for plugin_recipes in sorted(plugins_base.glob("arckit-*/recipes")):
                    plugin_file = plugin_recipes / f"{recipe_name}.yaml"
                    label = f"plugin share: {plugin_recipes.parent.name}"
                    if try_path(label, plugin_file) is not None:
                        return plugin_file
    except Exception:
        pass

    # 4c. Check user_data_dir('arckit')/plugins/arckit-*/recipes/ (user-installed plugin recipes)
    try:
        user_plugins_base = Path(_platformdirs().user_data_dir("arckit")) / "plugins"
        if user_plugins_base.is_dir():
            for plugin_recipes in sorted(user_plugins_base.glob("arckit-*/recipes")):
                plugin_file = plugin_recipes / f"{recipe_name}.yaml"
                label = f"user plugin: {plugin_recipes.parent.name}"
                if try_path(label, plugin_file) is not None:
                    return plugin_file
    except Exception:
        pass

    # 5. Also check scripts/recipes/ at repo root
    scripts_recipes = project_root / "scripts" / "recipes"
    if scripts_recipes.is_dir():
        for yaml_file in sorted(scripts_recipes.glob("*.yaml")):
            if yaml_file.stem == recipe_name:
                if try_path("scripts/recipes", yaml_file) is not None:
                    return yaml_file

    # Not found — report all searched paths
    raise FileNotFoundError(
        f"Recipe '{recipe_name}' not found.\n"
        f"Searched:\n" + "\n".join(f"  - {path} ({label})" for label, path in all_searched) + "\n"
        f"Tip: Place a '{recipe_name}.yaml' file in .arckit/recipes/"
    )

