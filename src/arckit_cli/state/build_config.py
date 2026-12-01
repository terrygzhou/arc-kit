"""Build-config (build-config.yaml) loading and serialization helpers."""

from pathlib import Path

import yaml


def _serialize_discovery(discovery_cfg: dict) -> str:
    """Serialize discovery config to structured text for LLM injection."""
    lines = ["---"]
    if not discovery_cfg:
        lines.append("discovery_scope: {}")
        lines.append("---")
        return "\n".join(lines)

    # Systems
    systems = discovery_cfg.get("systems", [])
    if systems:
        lines.append("discovery_scope:")
        lines.append("  systems:")
        for s in systems:
            lines.append(f"    - {s}")
    # Capabilities
    capabilities = discovery_cfg.get("capabilities", [])
    if capabilities:
        lines.append("  capabilities:")
        for cap in capabilities:
            maturity = cap.get("maturity", "?")
            notes = cap.get("notes", "")
            domain = cap.get("domain", "unknown")
            lines.append(f"    - domain: {domain} (maturity: {maturity})")
            if notes:
                lines.append(f"      notes: {notes}")
    # Pain points
    pain_points = discovery_cfg.get("pain_points", [])
    if pain_points:
        lines.append("  pain_points:")
        for pp in pain_points:
            ptype = pp.get("type", "unknown")
            desc = pp.get("description", "")
            impact = pp.get("impact", "")
            impact_tag = f" ({impact} impact)" if impact else ""
            lines.append(f"    - {ptype}: {desc}{impact_tag}")
    # Constraints
    constraints = discovery_cfg.get("constraints", [])
    if constraints:
        lines.append("  constraints:")
        for c in constraints:
            lines.append(f"    - {c}")
    lines.append("---")
    return "\n".join(lines)


def _serialize_requirements(req_cfg: dict) -> str:
    """Serialize requirements config to comma-separated focus areas."""
    focus = req_cfg.get("focus_areas", [])
    return ", ".join(focus) if focus else ""


def _serialize_stakeholders(stake_cfg: dict) -> str:
    """Serialize stakeholder config to structured text for LLM injection."""
    lines = ["---"]
    if not stake_cfg:
        lines.append("stakeholder_priorities: {}")
        lines.append("---")
        return "\n".join(lines)

    priorities = stake_cfg.get("priorities", [])
    if priorities:
        lines.append("stakeholder_priorities:")
        for p in priorities:
            role = p.get("role", "unknown")
            weight = p.get("weight", "")
            weight_tag = f" ({weight})" if weight else ""
            priority = p.get("priority", "")
            lines.append(f"  {role}{weight_tag}: {priority}")

    groups = stake_cfg.get("groups", [])
    if groups:
        lines.append("stakeholder_groups:")
        for g in groups:
            name = g.get("name", "unknown")
            members = g.get("members", [])
            lines.append(f"  {name}: [{', '.join(members)}]")
    lines.append("---")
    return "\n".join(lines)


def _load_build_config(config_path: Path) -> dict[str, str]:
    """Load build-config.yaml and produce placeholder key-value pairs.

    Returns a dict suitable for updating wave_values. Missing sections
    are silently skipped (interactive prompts fill gaps).
    """
    values: dict[str, str] = {}

    try:
        raw = yaml.safe_load(config_path.read_text(encoding="utf-8"))
    except Exception:
        return values

    if not isinstance(raw, dict):
        return values

    # ── project: {P}, {NAME} ──────────────────────────────────────────
    project = raw.get("project") or {}
    if project.get("id"):
        values["P"] = str(project["id"])
    if project.get("name"):
        values["NAME"] = str(project["name"])

    # ── discovery: {DISC_SCOPE} ───────────────────────────────────────
    discovery = raw.get("discovery")
    if discovery:
        values["DISC_SCOPE"] = _serialize_discovery(discovery)

    # ── requirements: {REQ_SCOPE} ─────────────────────────────────────
    requirements = raw.get("requirements")
    if requirements:
        val = _serialize_requirements(requirements)
        if val:
            values["REQ_SCOPE"] = val

    # ── stakeholders: {STKE_SCOPE} ──────────────────────────────────
    stakeholders = raw.get("stakeholders")
    if stakeholders:
        values["STKE_SCOPE"] = _serialize_stakeholders(stakeholders)

    # ── phase_ids: {P_<ID>} overrides ───────────────────────────────
    phase_ids = raw.get("phase_ids") or {}
    for phase_id, phase_val in phase_ids.items():
        key = f"P_{phase_id}"
        if phase_val:
            values[key] = str(phase_val)

    return values


def _resolve_config_path(project_root: Path, config_flag: str | None) -> Path | None:
    """Resolve build-config.yaml via flag > project override > project root."""
    if config_flag:
        return Path(config_flag).resolve()

    # Project-level override
    override = project_root / ".arckit" / "build-config.yaml"
    if override.exists():
        return override

    # Project root
    root_config = project_root / "build-config.yaml"
    if root_config.exists():
        return root_config

    return None

