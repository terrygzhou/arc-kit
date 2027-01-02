docType: ZWHO

# Zachman Who (People): {{interrogative_subject}}

> **Template Origin**: Official | **ArcKit Version**: [VERSION] | **Command**: `/arckit-zachman:zachman-who`

## Document Control

<!-- DOC-CONTROL-HEADER -->
<!-- Resolved at command-execution time to _partials/document-control-uk.md or _partials/document-control-uae.md based on plugin userConfig classification_scheme + governance_framework. See _partials/RENDERING.md (when present). -->

## Revision History

| Version | Date | Author | Changes | Approved By | Approval Date |
|---------|------|--------|---------|-------------|---------------|
| [VERSION] | [DATE] | ArcKit AI | Initial creation from `/arckit-zachman:zachman-who` command | [PENDING] | [PENDING] |

---

## Interrogative Scope

**Interrogative**: Who (People) — Who does what, and who is responsible?
**Primary ArchiMate family**: Business organisation / Motivation
**Preferred element macros**: `Business_Actor`, `Business_Role`, `Business_Collaboration`, `Motivation_Stakeholder`
**Preferred relationships**: `Rel_Assignment` (role → process / actor), `Rel_Access_r` (role → data object), `Rel_Aggregation`

> The Zachman Framework is a taxonomy, not a method: this artefact fills one
> column of the 6 × 6 matrix for all six perspectives. It implies no order
> relative to the other five interrogatives. See
> `references/zachman-reference.md`.

## Perspective Coverage

Every perspective row must appear exactly once. A row is **Populated** (model
and source evidence cited), **Deferred** (why, and who owns it), or **TBD**
(intake skipped). A silently absent row is a gate Z1 failure.

| Perspective | Status | Model | Source evidence |
|-------------|--------|-------|-----------------|
| 1 | Scope (Enterprise Planner) | {coverage_1_status} | {coverage_1_model} | {coverage_1_source} |
| 2 | Business Model (Business Owner / Manager) | {coverage_2_status} | {coverage_2_model} | {coverage_2_source} |
| 3 | System Model (System Designer / Architect) | {coverage_3_status} | {coverage_3_model} | {coverage_3_source} |
| 4 | Technology Model (System Builder / Constructor) | {coverage_4_status} | {coverage_4_model} | {coverage_4_source} |
| 5 | Detailed Representation (System Implementer / Subcontractor) | {coverage_5_status} | {coverage_5_model} | {coverage_5_source} |
| 6 | Functional / Operational (Enterprise User) | {coverage_6_status} | {coverage_6_model} | {coverage_6_source} |

## Model Detail by Perspective

### Perspective 1 — Scope (Enterprise Planner)

> Governing question: What do we mean by the enterprise?

**Model**: List of enterprise roles and stakeholders

A stakeholder and role list. No org chart, no reporting lines yet.

{model_detail_1}

### Perspective 2 — Business Model (Business Owner / Manager)

> Governing question: What must the business do?

**Model**: Business organisation and responsibility model

Accountability per function. Every business process step names an accountable role.

{model_detail_2}

### Perspective 3 — System Model (System Designer / Architect)

> Governing question: What should the system do?

**Model**: System actor and access model

Actors and access rights, technology-free. Separate actor (person/system) from role (capability).

{model_detail_3}

### Perspective 4 — Technology Model (System Builder / Constructor)

> Governing question: How should the technology be built?

**Model**: Technology role and provisioning model

Identity and provisioning technology. State which Row 3 access right each mechanism implements.

{model_detail_4}

### Perspective 5 — Detailed Representation (System Implementer / Subcontractor)

> Governing question: How will the technology be built?

**Model**: Detailed staffing / assignment model

Named assignments and deputies. An unfilled role is a finding, not a blank.

{model_detail_5}

### Perspective 6 — Functional / Operational (Enterprise User)

> Governing question: How do we operate the enterprise?

**Model**: Operational job / shift model as worked

As-worked jobs, cover, and informal knowledge. Record where the formal model and the rota disagree.

{model_detail_6}

## Cell Diagrams (one per perspective — FR-21)
>
> Notation: PlantUML ArchiMate standard library (`!include <archimate/Archimate>`).
> Pinned API — see `skills/plantuml-syntax/references/archimate.md`.
> Primary family only: **Business organisation / Motivation** (gate Z2). Exactly **six** cell-diagram
> sections follow — one per perspective, modelling **only that cell's**
> canonical model. No diagram merges two perspectives; a sibling
> perspective's element stays in its own cell diagram (cross-perspective
> relationships are recorded in Realization Traceability / Column
> Cross-Check, not drawn here). A Populated cell diagram models its
> cell; a Deferred/TBD cell diagram carries no model elements, only
> its disposition (FR-22).

### Cell Diagram — Perspective 1: Scope (Enterprise Planner) — List of enterprise roles and stakeholders
>
> Governing question: What do we mean by the enterprise?
**Cell:** Who (People) (`ZWHO`) × Perspective 1 — Scope (Enterprise Planner) — List of enterprise roles and stakeholders
**Disposition:** `{cell_diagram_1_status}` — Populated diagrams carry model
elements; Deferred/TBD diagrams carry none (owner / skip recorded in
Perspective Coverage).

```plantuml
@startuml
!include <archimate/Archimate>
title Zachman Who (People) — Perspective 1: Scope (Enterprise Planner) — List of enterprise roles and stakeholders — {{diagram_title}}
LAYOUT_TOP_DOWN()
' Elements — Business organisation / Motivation family only, this cell only
{{plantuml_cell_1_elements}}
' Relationships — `Rel_Assignment` (role → process / actor), `Rel_Access_r` (role → data object), `Rel_Aggregation`
{{plantuml_cell_1_relationships}}
' Layout constraints (hidden placement edges)
{{plantuml_cell_1_layout}}
@enduml
```

### Cell Diagram — Perspective 2: Business Model (Business Owner / Manager) — Business organisation and responsibility model
>
> Governing question: What must the business do?
**Cell:** Who (People) (`ZWHO`) × Perspective 2 — Business Model (Business Owner / Manager) — Business organisation and responsibility model
**Disposition:** `{cell_diagram_2_status}` — Populated diagrams carry model
elements; Deferred/TBD diagrams carry none (owner / skip recorded in
Perspective Coverage).

```plantuml
@startuml
!include <archimate/Archimate>
title Zachman Who (People) — Perspective 2: Business Model (Business Owner / Manager) — Business organisation and responsibility model — {{diagram_title}}
LAYOUT_TOP_DOWN()
' Elements — Business organisation / Motivation family only, this cell only
{{plantuml_cell_2_elements}}
' Relationships — `Rel_Assignment` (role → process / actor), `Rel_Access_r` (role → data object), `Rel_Aggregation`
{{plantuml_cell_2_relationships}}
' Layout constraints (hidden placement edges)
{{plantuml_cell_2_layout}}
@enduml
```

### Cell Diagram — Perspective 3: System Model (System Designer / Architect) — System actor and access model
>
> Governing question: What should the system do?
**Cell:** Who (People) (`ZWHO`) × Perspective 3 — System Model (System Designer / Architect) — System actor and access model
**Disposition:** `{cell_diagram_3_status}` — Populated diagrams carry model
elements; Deferred/TBD diagrams carry none (owner / skip recorded in
Perspective Coverage).

```plantuml
@startuml
!include <archimate/Archimate>
title Zachman Who (People) — Perspective 3: System Model (System Designer / Architect) — System actor and access model — {{diagram_title}}
LAYOUT_TOP_DOWN()
' Elements — Business organisation / Motivation family only, this cell only
{{plantuml_cell_3_elements}}
' Relationships — `Rel_Assignment` (role → process / actor), `Rel_Access_r` (role → data object), `Rel_Aggregation`
{{plantuml_cell_3_relationships}}
' Layout constraints (hidden placement edges)
{{plantuml_cell_3_layout}}
@enduml
```

### Cell Diagram — Perspective 4: Technology Model (System Builder / Constructor) — Technology role and provisioning model
>
> Governing question: How should the technology be built?
**Cell:** Who (People) (`ZWHO`) × Perspective 4 — Technology Model (System Builder / Constructor) — Technology role and provisioning model
**Disposition:** `{cell_diagram_4_status}` — Populated diagrams carry model
elements; Deferred/TBD diagrams carry none (owner / skip recorded in
Perspective Coverage).

```plantuml
@startuml
!include <archimate/Archimate>
title Zachman Who (People) — Perspective 4: Technology Model (System Builder / Constructor) — Technology role and provisioning model — {{diagram_title}}
LAYOUT_TOP_DOWN()
' Elements — Business organisation / Motivation family only, this cell only
{{plantuml_cell_4_elements}}
' Relationships — `Rel_Assignment` (role → process / actor), `Rel_Access_r` (role → data object), `Rel_Aggregation`
{{plantuml_cell_4_relationships}}
' Layout constraints (hidden placement edges)
{{plantuml_cell_4_layout}}
@enduml
```

### Cell Diagram — Perspective 5: Detailed Representation (System Implementer / Subcontractor) — Detailed staffing / assignment model
>
> Governing question: How will the technology be built?
**Cell:** Who (People) (`ZWHO`) × Perspective 5 — Detailed Representation (System Implementer / Subcontractor) — Detailed staffing / assignment model
**Disposition:** `{cell_diagram_5_status}` — Populated diagrams carry model
elements; Deferred/TBD diagrams carry none (owner / skip recorded in
Perspective Coverage).

```plantuml
@startuml
!include <archimate/Archimate>
title Zachman Who (People) — Perspective 5: Detailed Representation (System Implementer / Subcontractor) — Detailed staffing / assignment model — {{diagram_title}}
LAYOUT_TOP_DOWN()
' Elements — Business organisation / Motivation family only, this cell only
{{plantuml_cell_5_elements}}
' Relationships — `Rel_Assignment` (role → process / actor), `Rel_Access_r` (role → data object), `Rel_Aggregation`
{{plantuml_cell_5_relationships}}
' Layout constraints (hidden placement edges)
{{plantuml_cell_5_layout}}
@enduml
```

### Cell Diagram — Perspective 6: Functional / Operational (Enterprise User) — Operational job / shift model as worked
>
> Governing question: How do we operate the enterprise?
**Cell:** Who (People) (`ZWHO`) × Perspective 6 — Functional / Operational (Enterprise User) — Operational job / shift model as worked
**Disposition:** `{cell_diagram_6_status}` — Populated diagrams carry model
elements; Deferred/TBD diagrams carry none (owner / skip recorded in
Perspective Coverage).

```plantuml
@startuml
!include <archimate/Archimate>
title Zachman Who (People) — Perspective 6: Functional / Operational (Enterprise User) — Operational job / shift model as worked — {{diagram_title}}
LAYOUT_TOP_DOWN()
' Elements — Business organisation / Motivation family only, this cell only
{{plantuml_cell_6_elements}}
' Relationships — `Rel_Assignment` (role → process / actor), `Rel_Access_r` (role → data object), `Rel_Aggregation`
{{plantuml_cell_6_relationships}}
' Layout constraints (hidden placement edges)
{{plantuml_cell_6_layout}}
@enduml
```

#### Render each cell diagram
>
> PlantUML does NOT render in GitHub markdown. Render each **Populated**
> cell diagram to its own self-contained `.svg` named for interrogative
> and perspective row, next to this artefact (FR-25):
> `<artefact-base>-cell-<i>.svg` (e.g. `ARC-001-ZWHO-cell-1.svg`).
> Deferred/TBD disposition diagrams need no separate `.svg` unless they
> carry elements. The inline PlantUML source above stays the source
> of truth for every cell.

1. Render offline with the pinned build: `java -jar plantuml-1.2026.8.jar -tsvg <cell>.puml`
   (no public server, no URL-include path). One `.svg` per Populated
   cell diagram, named as above — not one shared file for the column.
2. Verify self-containment before delivery: no `http(s)` URL other than
   the W3C `2000/svg` / `1999/xlink` namespace declarations, `xlink:href`
   limited to local `#anchors`, fully offline-openable.
3. Notation + rendering reference: § Diagram Production Policy + §
   Offline Self-Contained SVG Rendering in `skills/plantuml-syntax/references/archimate.md`.

**View this diagram**:

- **CLI**: `java -jar plantuml-1.2026.8.jar -tsvg <file>.puml` (pinned build)
- **VS Code**: PlantUML extension (jebbs.plantuml)
- **Public server**: https://www.plantuml.com/plantuml/uml/ — keep views small; never inline the stdlib into the URL source

## Element Inventory

| Element | Alias | ArchiMate Element | Cell (Perspective) | Source artefact |
|---------|-------|-------------------|----------------|-----------------|
| {{Element 1}} | {{alias}} | {{element}} | {{perspective}} | {{source}} |
| {{Element 2}} | {{alias}} | {{element}} | {{perspective}} | {{source}} |

**Element count check**: {{count}} / 12 elements **per cell diagram** — above 12 requires a cell-diagram split (document the split and cross-link the sibling cell diagrams). Every row belongs to exactly one cell diagram.

## Realization Traceability

| From (concrete) | Relationship | To (abstract) | Label |
|-----------------|--------------|---------------|-------|
| {{from}} | {{relationship}} | {{to}} | {{label}} |

Realization edges must point **concrete → abstract**. Any edge that does not is a quality-gate failure (Z4).

## Column Cross-Check

Where a sibling Zachman artefact exists, shared names/IDs must agree. Record
disagreements rather than silently harmonising them (gate Z5).

| Shared name / ID | This artefact | Sibling artefact | Verdict |
|------------------|---------------|------------------|---------|
| {{name}} | {{this_value}} | {{sibling_value}} | Agrees / Differs — see note |

*No sibling Zachman artefact exists yet — cross-check deferred to the next interrogative run.*

## Quality Gates

| Gate | Criterion | Result | Notes |
|------|-----------|--------|-------|
| Z1 | All six perspectives addressed | {{Z1}} |  |
| Z2 | Single interrogative focus (one primary family, per cell diagram) | {{Z2}} |  |
| Z3 | Perspective traceability (element → its cell row + source) | {{Z3}} |  |
| Z4 | Realization discipline (concrete → abstract, ≤ 12 per cell diagram) | {{Z4}} |  |
| Z5 | Column cross-check with sibling artefacts | {{Z5}} |  |
| Z6 | Self-contained `.svg` delivery (pinned jar) | {{Z6}} |  |

## Gaps and Open Questions

| Gap | Perspective | Owner | Due |
|-----|-------------|-------|-----|
| {{gap}} | {{perspective}} | {{owner}} | {{due}} |

## External References

### Document Register

| Doc ID | Filename | Type | Source Location | Description |
|--------|----------|------|-----------------|-------------|
| *None provided* | — | — | — | — |

---

**Generated by**: ArcKit `/arckit-zachman:zachman-who` command
**Generated on**: [DATE]
**ArcKit Version**: [VERSION]
**Project**: [PROJECT_NAME]
**Model**: [AI_MODEL]
