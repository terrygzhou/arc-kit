# ADR-004: ArchiMate Alongside Mermaid

> **Status**: Accepted | **Date**: 2026-11-30 | **Deciders**: Chief Engineer (fork maintainer)

## Context

ArcKit is a fork of `tractorjuice/arc-kit`. We deliberately diverge from upstream along four axes. The fourth is ArchiMate alongside Mermaid: the governed layer-view notation must be ArchiMate, while Mermaid remains the quick inline notation.

## Decision

- `/arckit:archimate` generates single-layer ArchiMate views (Business/Application/Technology + optional Motivation/Strategy overlay) in PlantUML ArchiMate notation, pinned to `!include <archimate/Archimate>` against PlantUML 1.2026.8 (stdlib 3.2.2).
- A 10-criterion quality gate (single-layer stereotyping, realization concrete→abstract, ≤12 elements/layer, labelled edges, notation purity, pinned include, layout, legend, inventory traceability, self-contained SVG) with a 3-iteration remediation loop.
- 17-artefact demanded base set + 4 companion views (Implementation & Migration, Physical) across ADM/OAA, all byte-preserving Mermaid.
- `ARCH` doc-type registered in `doc-types.mjs` + both `generate-document-id.sh` copies + Codex extension parity.
- `arckit build` post-build sweep materialises inline PlantUML blocks as `.puml` sidecars + self-contained `.svg` renders (pinned jar, offline, W3C-only URLs), idempotent via manifest.
- Mermaid is preserved as the quick-inline notation (gantt/quadrantChart/pie); ArchiMate is the governed layer-view notation. The split is documented in `docs/DIAGRAMS.md`.

## Consequences

- **Positive**: governed ArchiMate layer views alongside quick Mermaid; self-contained SVG delivery; Codex parity.
- **Negative**: ArchiMate is PlantUML-only (no D2/Mermaid ArchiMate) — deliberate and documented; if the EA team wants D2 ArchiMate idioms later, that is a new ADR.

## Evidence

- `plugins/arckit-claude/commands/archimate.md`, `plugins/arckit-claude/templates/archimate-template.md`
- `plugins/arckit-claude/skills/plantuml-syntax/references/archimate.md`
- `tests/plugin/test_archimate_conformance.py`, `test_archimate_demanded.py`, `test_archimate_codex_parity.py`
- `docs/DIAGRAMS.md`
