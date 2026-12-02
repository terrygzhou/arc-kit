# ADR-006: ArchiMate vs Mermaid — When to Use Which

> **Status**: Accepted | **Date**: 2026-12-02 | **Deciders**: Chief Engineer (fork maintainer)

## Context

ArcKit ships two diagram notations: Mermaid (quick inline) and ArchiMate (governed layer views). ADR-004 records the split; this ADR records the explicit decision framework for choosing between them, so the choice is auditable and consistent across artefacts.

## Decision

**Use ArchiMate (PlantUML) for governed layer views** — Business / Application / Technology / Motivation / Strategy layer views, one view per layer, pinned `!include <archimate/Archimate>` against PlantUML 1.2026.8. Use ArchiMate when:

- The artefact is a governed layer view (e.g. `ARC-*-ARCH-*`)
- The view must be self-contained (SVG render, no external toolchain)
- The view must be traceable to a doc-type (`ARCH`) and a quality gate
- The view must be ArchiMate-notation-pure (stereotyping, realization, ≤12 elements/layer)

**Use Mermaid for quick inline visuals** — gantt, quadrantChart, pie, flowchart, sequence. Use Mermaid when:

- The visual is a quick inline artefact diagram (e.g. timeline, dependency flowchart)
- The visual is a chart (gantt, quadrantChart, pie)
- The visual is a flowchart or sequence diagram
- The visual does not need to be a governed layer view

**Do not** convert generated ArchiMate views (`ARC-*-ARCH-*`) into Mermaid, and do not author ArchiMate views in Mermaid. The two notations are complementary, not interchangeable.

## Consequences

- **Positive**: the choice is explicit and auditable; governed layer views are ArchiMate-notation-pure; quick inline visuals remain Mermaid.
- **Negative**: two notations to maintain; ArchiMate is PlantUML-only (no D2/Mermaid ArchiMate) — deliberate and documented in `docs/DIAGRAMS.md`.
- **Mitigation**: the split is documented in `docs/DIAGRAMS.md` and ADR-004; the quality gate enforces ArchiMate notation purity.

## Evidence

- `plugins/arckit-claude/commands/archimate.md`, `plugins/arckit-claude/templates/archimate-template.md`
- `plugins/arckit-claude/skills/plantuml-syntax/references/archimate.md`
- `docs/DIAGRAMS.md`
- `tests/plugin/test_archimate_conformance.py`, `test_archimate_demanded.py`, `test_archimate_codex_parity.py`
- ADR-004 (ArchiMate alongside Mermaid)
