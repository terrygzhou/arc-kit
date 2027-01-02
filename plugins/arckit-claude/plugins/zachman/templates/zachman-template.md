docType: ZACH

# Zachman Framework Overview: {project_name}

> **Template Origin**: Official | **ArcKit Version**: [VERSION] | **Command**: `/arckit-zachman:zachman`

## Document Control

<!-- DOC-CONTROL-HEADER -->
<!-- Resolved at command-execution time to _partials/document-control-uk.md or _partials/document-control-uae.md based on plugin userConfig classification_scheme + governance_framework. See _partials/RENDERING.md (when present). -->

## Revision History

| Version | Date | Author | Changes | Approved By | Approval Date |
|---------|------|--------|---------|-------------|---------------|
| [VERSION] | [DATE] | ArcKit AI | Initial creation from `/arckit-zachman:zachman` command | [PENDING] | [PENDING] |

---

## Framework Scope

**Framework**: Zachman Framework (6 × 6 taxonomy — six interrogatives × six
perspectives). A taxonomy, not a method: this overview classifies what is
described; it implies no order between interrogatives or perspectives.
**Coverage basis**: {coverage_basis}

## Coverage Matrix (6 × 6)

All 36 cells must appear. A cell is **Populated**, **Deferred**, **TBD**, or
**Not started**. A **Populated** cell links to its cell-diagram section in
the interrogative artefact (FR-24); Deferred, TBD, and Not started cells
show their disposition with no diagram link. Never invent a cell: no
evidence means **Not started**.

| Perspective \ Interrogative | What (Data) | How (Function) | Where (Network) | Who (People) | When (Time) | Why (Motivation) |
|------------------------------|-------------|----------------|-----------------|--------------|-------------|------------------|
| 1. Scope — Enterprise Planner | {cell_1_what} | {cell_1_how} | {cell_1_where} | {cell_1_who} | {cell_1_when} | {cell_1_why} |
| 2. Business Model — Owner / Manager | {cell_2_what} | {cell_2_how} | {cell_2_where} | {cell_2_who} | {cell_2_when} | {cell_2_why} |
| 3. System Model — Designer / Architect | {cell_3_what} | {cell_3_how} | {cell_3_where} | {cell_3_who} | {cell_3_when} | {cell_3_why} |
| 4. Technology Model — Builder / Constructor | {cell_4_what} | {cell_4_how} | {cell_4_where} | {cell_4_who} | {cell_4_when} | {cell_4_why} |
| 5. Detailed Representation — Implementer / Subcontractor | {cell_5_what} | {cell_5_how} | {cell_5_where} | {cell_5_who} | {cell_5_when} | {cell_5_why} |
| 6. Functional / Operational — Enterprise User | {cell_6_what} | {cell_6_how} | {cell_6_where} | {cell_6_who} | {cell_6_when} | {cell_6_why} |

**Coverage counts**: {populated} Populated · {deferred} Deferred · {tbd} TBD · {not_started} Not started (of 36).

## Interrogative → ArchiMate Layer Map

> Notation: PlantUML ArchiMate standard library (`!include <archimate/Archimate>`).
> Pinned API — see `skills/plantuml-syntax/references/archimate.md`.
> One element per interrogative, projected onto its primary ArchiMate family:
> Why → Motivation, How / Who → Business, What → Application, Where →
> Technology, When → Implementation. Realization edges point down the stack.

```plantuml
@startuml
!include <archimate/Archimate>

title Zachman interrogatives projected onto ArchiMate layers — {diagram_title}

LAYOUT_TOP_DOWN()

' One element per interrogative, in its primary ArchiMate family
{plantuml_elements}

' Realization edges down the layer stack
{plantuml_relationships}

' Layout constraints (hidden placement edges)
{plantuml_layout}

@enduml
```

**Render the view to a self-contained `.svg`** (PlantUML does NOT render in GitHub markdown):

1. Render offline with the pinned build: `java -jar plantuml-1.2026.8.jar -tsvg <view>.puml` (no public server, no URL-include path).
2. The rendered `.svg` is the **only new rendered file** for the view; the inline PlantUML source above stays the source of truth and is retained.
3. Verify self-containment before delivery: no `http(s)` URL other than the W3C `2000/svg` / `1999/xlink` namespace declarations, `xlink:href` limited to local `#anchors`, fully offline-openable.
4. Notation + rendering reference: § Diagram Production Policy + § Offline Self-Contained SVG Rendering in `skills/plantuml-syntax/references/archimate.md`.

**View this diagram**:

- **CLI**: `java -jar plantuml-1.2026.8.jar -tsvg <file>.puml` (pinned build)
- **VS Code**: PlantUML extension (jebbs.plantuml)
- **Public server**: https://www.plantuml.com/plantuml/uml/ — keep views small; never inline the stdlib into the URL source

## Element Inventory

| Element | Alias | ArchiMate Element | Interrogative | Primary family |
|---------|-------|-------------------|---------------|----------------|
| {Element 1} | {alias} | {element} | {interrogative} | {family} |

**Element count check**: 6 elements (one per interrogative) — this is a framework map, not a project model. A project model belongs in the interrogative artefacts.

## Interrogative Artefacts

| Interrogative | Doc-type | Artefact | Coverage |
|---------------|----------|----------|----------|
| What (Data) | `ZWHA` | {zwha_artefact} | {zwha_coverage} |
| How (Function) | `ZHOW` | {zhow_artefact} | {zhow_coverage} |
| Where (Network) | `ZWHR` | {zwhr_artefact} | {zwhr_coverage} |
| Who (People) | `ZWHO` | {zwho_artefact} | {zwho_coverage} |
| When (Time) | `ZWHEN` | {zwhen_artefact} | {zwhen_coverage} |
| Why (Motivation) | `ZWHY` | {zwhy_artefact} | {zwhy_coverage} |

## Recommended Next Interrogative

{next_interrogative_recommendation}

## Quality Gates

| Gate | Criterion | Result | Notes |
|------|-----------|--------|-------|
| Z1 | All 36 cells present | {Z1} |  |
| Z2 | Single interrogative focus per interrogative view | {Z2} |  |
| Z3 | Perspective traceability in interrogative artefacts | {Z3} |  |
| Z4 | Realization discipline (concrete → abstract, ≤ 12/layer) | {Z4} |  |
| Z5 | Column cross-check across interrogative artefacts | {Z5} |  |
| Z6 | Self-contained `.svg` delivery (pinned jar) | {Z6} |  |

## External References

### Document Register

| Doc ID | Filename | Type | Source Location | Description |
|--------|----------|------|-----------------|-------------|
| *None provided* | — | — | — | — |

---

**Generated by**: ArcKit `/arckit-zachman:zachman` command
**Generated on**: [DATE]
**ArcKit Version**: [VERSION]
**Project**: [PROJECT_NAME]
**Model**: [AI_MODEL]
