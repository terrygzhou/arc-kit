## Why

ArcKit has no first-class way to produce a **detailed-level** system design artefact that a downstream consumer (the Loop Factory / Agile Delivery Factory) can consume as deterministic build input. The in-progress `solution-design-uml-plugin` change (`/arckit:solution-design`, `ARC-NNN-SOLN`) produces a governed UML 2.5.1 solution design document with six embedded PlantUML sections, but it deliberately excludes Mermaid and machine-readable output. Loop Factory's PLAN / ARCH_REVIEW stages need a structured spec — elements, relationships, invariants, NFRs — that is unambiguous and requires no re-derivation of the design.

This gap slows the hand-off from architecture to build: the factory currently re-derives the design from prose, which introduces open questions and inconsistent build plans.

## What Changes

- Add new command `/arckit:system-design` (a.k.a. `$arckit-system-design` on Codex) under `plugins/arckit-claude/commands/system-design.md`
- Add new doc type `SYSDES` (multi-instance) to `doc-types.mjs`, `pages.md`, and both bash `generate-document-id.sh` copies — **new code, not a reuse of `SOLN`** (see Decision 1)
- Add new template `system-design-template.md` to `plugins/arckit-claude/templates/` and `.arckit/templates/`
- Add new user guide `docs/guides/system-design.md` (canonical) synced via `check-guide-parity.py`
- Add new structured-spec emitter: a deterministic JSON/YAML document (`ARC-NNN-SYSDES-vN.N.md` sidecar or `.spec.yaml` companion) carrying elements, relationships, invariants, NFRs — the deterministic input Loop Factory consumes
- Add new lint/validate step that fails on non-conformant or ambiguous UML output (aligns with sub-issue B's validator design)
- Update `plantuml-syntax/SKILL.md` "ArcKit Commands Using It" table to include `/arckit:system-design`
- Regenerate all non-Claude extensions via `scripts/converter.py`

## Capabilities

### New Capabilities

- `system-design-uml-plugin`: A new slash command and template that generates a **detailed-level** system design package (`ARC-NNN-SYSDES-vN.N.md`) with a class diagram with multiplicity/visibility as the backbone, plus use-case, sequence, component, deployment, and state-machine/activity sections (where warranted), PlantUML as source of truth with Mermaid as fallback, rendered SVG/PNG, and a machine-readable structured spec (JSON/YAML: elements, relationships, invariants, NFRs).

### Modified Capabilities

- `slash-commands`: Adds `system-design` to the command set; its `doc-type` declaration is `SYSDES`. The command frontmatter follows the `data-model.md` pattern (handoffs-bearing; `diagram.md` has no handoffs).
- `plugin-skills`: The `plantuml-syntax` skill gains `/arckit:system-design` in the "ArcKit Commands Using It" column for the diagram types it uses.

## Impact

- `tests/codex/test_codex_extension.py` — `PLUGIN_SOURCES` gains `commands/system-design.md` and `templates/system-design-template.md` (mirrors the plugin source list; Codex test validates generated structure)
- `plugins/arckit-claude/commands/system-design.md` — new file
- `plugins/arckit-claude/templates/system-design-template.md` — new file
- `.arckit/templates/system-design-template.md` — new file (dual-tree rule)
- `plugins/arckit-claude/config/doc-types.mjs` — `SYSDES` added to `DOC_TYPES` and `MULTI_INSTANCE_TYPES`
- `plugins/arckit-claude/commands/pages.md` — `SYSDES` row added to known-artifact-types table
- `scripts/bash/generate-document-id.sh` and `plugins/arckit-claude/scripts/bash/generate-document-id.sh` — `SYSDES` added to `MULTI_INSTANCE_TYPES`
- `plugins/arckit-claude/skills/plantuml-syntax/SKILL.md` — table update
- `docs/guides/system-design.md` — new file
- `plugins/arckit-claude/docs/guides/system-design.md` — synced copy
- All `extensions/arckit-{codex,gemini,opencode,copilot,paperclip,vibe,kimi}/` — regenerated via converter
- `README.md`, `docs/DEPENDENCY-MATRIX.md`, `CHANGELOG.md` — documentation updates
- New: `scripts/validate-system-design.py` (or equivalent) — the conformance validator, wired into `scripts/ci-local.sh` gates

## Sequencing rule

This change **extends, never re-implements**, the in-progress `solution-design-uml-plugin` change (`/arckit:solution-design`, `ARC-NNN-SOLN`). Where tasks overlap, the SOLN change lands first. This change adds the `SYSDES` doc-type, the `/arckit:system-design` command, the structured-spec emitter, and the conformance validator on top of the SOLN base — it does not modify any SOLN artefact.
