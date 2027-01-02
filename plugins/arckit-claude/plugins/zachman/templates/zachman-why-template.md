docType: ZWHY

# Zachman Why (Motivation): {{interrogative_subject}}

> **Template Origin**: Official | **ArcKit Version**: [VERSION] | **Command**: `/arckit-zachman:zachman-why`

## Document Control

<!-- DOC-CONTROL-HEADER -->
<!-- Resolved at command-execution time to _partials/document-control-uk.md or _partials/document-control-uae.md based on plugin userConfig classification_scheme + governance_framework. See _partials/RENDERING.md (when present). -->

## Revision History

| Version | Date | Author | Changes | Approved By | Approval Date |
|---------|------|--------|---------|-------------|---------------|
| [VERSION] | [DATE] | ArcKit AI | Initial creation from `/arckit-zachman:zachman-why` command | [PENDING] | [PENDING] |

---

## Interrogative Scope

**Interrogative**: Why (Motivation) — Why — what goals, drivers, and constraints motivate it?
**Primary ArchiMate family**: Motivation / Strategy
**Preferred element macros**: `Motivation_Driver`, `Motivation_Goal`, `Motivation_Constraint`, `Motivation_Value`, `Motivation_Outcome`, `Strategy_Capability`, `Strategy_ValueStream`
**Preferred relationships**: `Rel_Influence` (driver → goal), `Rel_Realization` (capability → goal), `Rel_Association`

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

**Model**: List of enterprise goals and constraints

Goals and constraints as a bounding list. No influence model yet.

{model_detail_1}

### Perspective 2 — Business Model (Business Owner / Manager)

> Governing question: What must the business do?

**Model**: Business goals and strategy model

Goals with drivers and constraints, joined by `Rel_Influence`. A goal with no driver is an assertion, not a goal.

{model_detail_2}

### Perspective 3 — System Model (System Designer / Architect)

> Governing question: What should the system do?

**Model**: System requirements and rationale model

Derivation from business goals to system requirements. Orphan goals and orphan requirements are both findings.

{model_detail_3}

### Perspective 4 — Technology Model (System Builder / Constructor)

> Governing question: How should the technology be built?

**Model**: Technology standards and rationale model

Standards as settled trade-offs, each citing the system rationale it serves.

{model_detail_4}

### Perspective 5 — Detailed Representation (System Implementer / Subcontractor)

> Governing question: How will the technology be built?

**Model**: Detailed design-decision rationale (ADR-linked)

ADR-linked rationale for built choices. A decision with no ADR is unrecorded rationale.

{model_detail_5}

### Perspective 6 — Functional / Operational (Enterprise User)

> Governing question: How do we operate the enterprise?

**Model**: Operational measures and incentives as experienced

Measures as experienced. Incentive conflicts with stated goals are the highest-value findings here.

{model_detail_6}

## PlantUML ArchiMate View

> Notation: PlantUML ArchiMate standard library (`!include <archimate/Archimate>`).
> Pinned API — see `skills/plantuml-syntax/references/archimate.md`.
> Primary family only: **Motivation / Strategy** (gate Z2). Realization edges concrete → abstract.

```plantuml
@startuml
!include <archimate/Archimate>

title Zachman Why (Motivation) — {{diagram_title}}

LAYOUT_TOP_DOWN()

' Elements — Motivation / Strategy family only
{{plantuml_elements}}

' Relationships — `Rel_Influence` (driver → goal), `Rel_Realization` (capability → goal), `Rel_Association`
{{plantuml_relationships}}

' Layout constraints (hidden placement edges)
{{plantuml_layout}}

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

| Element | Alias | ArchiMate Element | Perspective(s) | Source artefact |
|---------|-------|-------------------|----------------|-----------------|
| {{Element 1}} | {{alias}} | {{element}} | {{perspective}} | {{source}} |
| {{Element 2}} | {{alias}} | {{element}} | {{perspective}} | {{source}} |

**Element count check**: {{count}} / 12 elements per layer — above 12 requires a view split (document the split and cross-link the sibling views).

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
| Z2 | Single interrogative focus (one primary family) | {{Z2}} |  |
| Z3 | Perspective traceability (element → row + source) | {{Z3}} |  |
| Z4 | Realization discipline (concrete → abstract, ≤ 12/layer) | {{Z4}} |  |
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

**Generated by**: ArcKit `/arckit-zachman:zachman-why` command
**Generated on**: [DATE]
**ArcKit Version**: [VERSION]
**Project**: [PROJECT_NAME]
**Model**: [AI_MODEL]
