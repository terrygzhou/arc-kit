# Zachman Framework Reference

The Zachman Framework is a **taxonomy for classifying architecture descriptions** —
six interrogatives (columns) crossed with six perspectives (rows) give 36 cells,
each cell a model from one perspective's point of view answering one
interrogative. It is not a method, a process, or a lifecycle: it does not say
*when* to produce a cell or *in what order*. ArcKit commands fill cells from
whatever evidence the project already holds (REQ, DATA, ARCH, ADR, …) and never
imply a sequence between interrogatives.

Sources: Zachman, J. A. (1987). *A Framework for Information Systems
Architecture*. IBM Systems Journal 26(3): 276–292 (original form:
5 rows × 3 interrogatives — 15 cells); Sowa, J. F. & Zachman, J. A.
(1992). *Extending and Formalizing the Framework for Information Systems
Architecture*. IBM Systems Journal 31(3): 590–620 (extended to
5 × 6 — 30 cells; Figure 6 and Tables 2–4 give the Who/When/Why cell
contents); Zachman, J. A. (2008). *The Zachman Framework: The Official
Concise Definition* (ZACHMAN-01-2008-001) — the current 6 × 6 form.
The sixth row (Functioning Enterprise / Instantiation) postdates 1992.
Cell names below are ArcKit's canonical naming — Zachman himself
published illustrative examples, not a single authoritative cell-name
register, and Sowa & Zachman (1992) call the Who/When/Why names
"suggestive, but not definitive", so artefacts cite the framework, not
a cell-name standard. The SRS (§13) records the cell-by-cell verdict
for every cell against the 1992 Figure 6 / Tables 2–4.

## The 6 × 6 matrix

### Rows — perspectives (who is asking)

Rows carry two official names: the legacy perspective label used in
templates, commands, and tests, and the reification transformation of
Zachman's 2008 concise definition (v3.0). Use both: the legacy label in
artefacts, the reification name when citing the framework itself.
Audiences are the Sowa & Zachman (1992) roles for rows 1–5; Row 6
(Functioning Enterprise / Instantiation) was added later.

| Row | Perspective (legacy label) | Official reification (Zachman 2008 / v3.0) | Audience | Governing question |
|-----|----------------------------|----------------------------------------------|----------|--------------------|
| 1 | **Scope** | **Identification** | Enterprise Planner | What do we mean by the enterprise? |
| 2 | **Business Model** | **Definition** | Business Owner | What must the business do? |
| 3 | **System Model** | **Representation** | System Designer | What should the system do? |
| 4 | **Technology Model** | **Specification** | System Builder | How should the technology be built? |
| 5 | **Detailed Representation** | **Configuration** | Subcontractor | How will the technology be built? |
| 6 | **Functional / Operational** (Functioning Enterprise) | **Instantiation** | Enterprise User | How do we operate the enterprise? |

### Columns — interrogatives (what is being asked)

| Column | Interrogative | Domain | Governing question |
|--------|---------------|--------|--------------------|
| 1 | **What** | Data | What data / information is relevant? |
| 2 | **How** | Function | What functions / processes are performed? |
| 3 | **Where** | Network | Where are things located / distributed? |
| 4 | **Who** | People | Who does what, and who is responsible? |
| 5 | **When** | Time | When / in what sequence / at what cadence do things happen? |
| 6 | **Why** | Motivation | Why — what goals, drivers, and constraints motivate it? |

The **Who**, **When**, and **Why** columns are the later extension of the
original three interrogatives (What, How, Where in Zachman, 1987;
Sowa & Zachman, 1992); ArcKit treats all six columns as first-class.

### Cells — ArcKit canonical model per (perspective × interrogative)

| Perspective \ Interrogative | What (Data) | How (Function) | Where (Network) | Who (People) | When (Time) | Why (Motivation) |
|---|---|---|---|---|---|---|
| 1. Scope — Enterprise Planner | Inventory of things the enterprise must track | Inventory of enterprise functions | Inventory of enterprise locations / jurisdictions | List of enterprise roles and stakeholders | List of enterprise events and cycles | List of enterprise goals and constraints |
| 2. Business Model — Owner | Conceptual (semantic) data model | Business process model | Business distribution model (channels, sites) | Business organisation and responsibility model | Business event / schedule model | Business goals and strategy model |
| 3. System Model — Designer | Logical data model (system-independent) | System functional / use-case model | System network and distribution architecture | System actor and access model | System event and state model | System requirements and rationale model |
| 4. Technology Model — Builder | Physical data model (schemas, stores) | Technology process / interface model | Technology platform and topology model | Technology role and provisioning model | Technology scheduling and throughput model | Technology standards and rationale model |
| 5. Detailed Representation — Implementer | Detailed physical representation (DDL, payloads) | Detailed program / module model | Detailed cabling, placement and addressing model | Detailed staffing / assignment model | Detailed timing, sequencing and test-event model | Detailed design-decision rationale (ADR-linked) |
| 6. Functional / Operational — User | Operational data views and reports as used | Operational procedures as performed | Operational locations as experienced | Operational job / shift model as worked | Operational calendars and runbooks as executed | Operational measures and incentives as experienced |

**Source basis.** Rows 1–5 are anchored to Sowa & Zachman (1992)
Figure 6 and Tables 2–4 (What/How/Where from Figure 1 / Figure 6;
Who, When, Why from Tables 2, 3, 4). Row 6 is the v3.0 Instantiation
addition (Inventory / Process / Distribution / Responsibility / Timing
/ Motivation Instantiations) — there is no 1992 source for it. Where
an ArcKit cell wording extends the 1992 wording (Who rows 1, 3, 4, 5;
When rows 3, 4, 5; Why rows 1, 3, 4, 5; Row 6 measures/incentives),
the SRS (§13) says so and marks it as ArcKit's gloss; the canonical
model in the table above is the one templates and cell diagrams use.

## Interrogative → ArchiMate mapping (PlantUML style)

Every interrogative command emits **six PlantUML-ArchiMate cell diagrams —
one per perspective, 36 across the six interrogative artefacts** — using the
pinned include `!include <archimate/Archimate>` (PlantUML 1.2026.8 — see
`skills/plantuml-syntax/references/archimate.md`, § Pinned API). Each cell
diagram is stereotyped to the interrogative's **primary** ArchiMate layer
family and models only that cell's canonical model; a secondary family
appears only through `Rel_Realization` / `Rel_Serving` edges (concrete →
abstract), never as a second co-equal layer. See § Cell diagrams below.

| Interrogative | Primary ArchiMate family | Preferred element macros | Preferred relationships | ArcKit doc-type |
|---|---|---|---|---|
| **What** (Data) | Application / Business data (perspectives 1–3); Technology data (perspectives 4–5) | `Application_DataObject`, `Business_Object`, `Application_Component` (as data owner) — perspectives 1–3; `Technology_DataStore` (physical stores in perspective 4; persisted entities carrying DDL, retention, and storage constraints in perspective 5), optionally `Technology_Node` for the host node — perspectives 4–5 | `Rel_Access_r`, `Rel_Access_rw`, `Rel_Flow`, `Rel_Realization` (data object → business object; `Technology_DataStore` → `Application_DataObject` for the physical → logical mapping) | `ZWHA` |
| **How** (Function) | Business / Application behaviour | `Business_Process`, `Business_Function`, `Business_Service`, `Application_Process`, `Application_Function`, `Application_Service` | `Rel_Realization` (application → business), `Rel_Serving`, `Rel_Triggering` | `ZHOW` |
| **Where** (Network) | Technology / Physical | `Technology_Node`, `Technology_CommunicationNetwork`, `Technology_Path`, `Physical_DistributionNetwork`, `Physical_Facility`, `Business_Location` | `Rel_Access_rw`, `Rel_Flow`, `Rel_Association`, `Rel_Realization` (node → location) | `ZWHR` |
| **Who** (People) | Business organisation / Motivation | `Business_Actor`, `Business_Role`, `Business_Collaboration`, `Motivation_Stakeholder` | `Rel_Assignment` (role → process/actor), `Rel_Access_r` (role → data object), `Rel_Aggregation` | `ZWHO` |
| **When** (Time) | Implementation / events | `Implementation_Event`, `Implementation_Plateau`, `Business_Event`, `Application_Event`, `Implementation_WorkPackage` | `Rel_Triggering` (event → process/work package), `Rel_Realization` (plateau → event) | `ZWHEN` |
| **Why** (Motivation) | Motivation / Strategy | `Motivation_Driver`, `Motivation_Goal`, `Motivation_Constraint`, `Motivation_Value`, `Motivation_Outcome`, `Strategy_Capability`, `Strategy_ValueStream` | `Rel_Influence` (driver → goal), `Rel_Realization` (capability → goal), `Rel_Association` | `ZWHY` |

**What (Data) rows 4–5 use the Technology data family.** Rows 1–3 model
logical data — `Application_DataObject` (Row 3) and `Business_Object` (Row 2).
Row 4 models physical stores (database, object store) as
`Technology_DataStore`; Row 5 models persisted entities as
`Technology_DataStore` carrying DDL, retention, and storage constraints.
Reusing an application-family macro at a physical row collapses the Row 3
(logical) vs Row 4/5 (physical) distinction, so gate Z2 still holds — one
primary family per cell diagram — but the primary family changes at Row 4.
`Technology_DataStore` has no macro in the pinned stdlib (3.2.2); define it
locally per `skills/plantuml-syntax/references/archimate.md` (§ Local macro:
`Technology_DataStore`).

The umbrella `/arckit-zachman:zachman` command (`ZACH`) does **not** draw a 36-cell
diagram. It publishes the 6 × 6 coverage matrix as a table, one
PlantUML-ArchiMate layer map mapping the six interrogatives onto the
ArchiMate layer stack, and a link from each Populated cell to its
cell-diagram section in the interrogative artefact (FR-24).

## Cell diagrams (one per cell — FR-21…FR-25)

A cell is a model, so a cell gets a diagram — not a share of a merged
column view. Each interrogative template carries exactly **six
cell-diagram sections**, one per perspective (1–6), each titled
`Zachman <Interrogative> — Perspective <i>: <Perspective> — <canonical
cell model>` (the canonical model is the § Cells table row for that
perspective × interrogative).

- **Populated cell:** the diagram models only that cell's canonical model,
  in the interrogative's primary ArchiMate family only (FR-23), at most
  12 elements (split-never-drop, gate Z4), every element traced to that
  perspective row and a source artefact or intake answer (gate Z3).
- **Deferred / TBD cell:** the section still appears, with no model
  elements — only its disposition (owner for Deferred, skip recorded for
  TBD). An empty diagram is a disposition, not a missing section (FR-22).
- **Rendering (FR-25):** each Populated cell diagram renders to its own
  self-contained `.svg` next to the artefact, named
  `<artefact-base>-cell-<row>.svg` (e.g. `ARC-001-ZWHA-cell-1.svg`);
  the inline PlantUML source stays the source of truth.
- Cross-perspective relationships are recorded in Realization
  Traceability / Column Cross-Check, not drawn as a second perspective
  inside the cell diagram.

## Perspective coverage rule

A filled interrogative artefact is not "the What" — it is the What **from six
perspectives**. Every interrogative template therefore carries a
*Perspective Coverage* table with one row per perspective (1–6). Each row is
either **Populated** (model + source evidence cited), **Deferred** (why, and
who owns it), or **TBD** (intake skipped). A row may never be silently absent:
the Zachman value is exactly the visibility of what is not yet described.

## Quality gates

| Gate | Criterion |
|---|---|
| **Z1 — All six perspectives addressed** | Perspective Coverage table has exactly six rows (1–6), each Populated, Deferred, or TBD. No silent gaps. |
| **Z2 — Single interrogative focus** | Every cell diagram uses one primary layer family (per the mapping table); any secondary family appears only via `Rel_Realization` / `Rel_Serving`. |
| **Z3 — Perspective traceability** | Every diagram element traces to its own cell's perspective row and one source artefact (REQ / DATA / ARCH / ADR / STKE / …) or an intake answer. |
| **Z4 — Realization discipline** | Realization edges point concrete → abstract; **≤ 12 elements per cell diagram** — above 12, split at a natural boundary and cross-link the sibling cell diagram (split-never-drop); `LAYOUT_TOP_DOWN()`. |
| **Z5 — Column cross-check** | Where a sibling interrogative artefact exists, shared names/IDs agree (e.g. a `ZWHA` data object and a `ZHOW` process that reads it use the same name). Disagreements are recorded, not silently harmonised. |
| **Z6 — Self-contained SVG delivery** | Render offline with the pinned build: `java -jar plantuml-1.2026.8.jar -tsvg` (no public server, no URL-include). Inline PlantUML source stays the source of truth; the `.svg` is the only new rendered file; self-containment verified (no non-W3C `http(s)` URLs, local `#anchor` `xlink:href` only). |

A view failing a gate is remediated in place, up to 3 iterations, before
delivery; remaining failures are listed in the artefact's Quality Gate
section with their disposition.

## Anti-patterns

- **Treating the framework as a waterfall** — rows are perspectives, not
  phases. Do not "complete row 1 before starting row 2"; fill cells in the
  order evidence exists.
- **One cell, six perspectives merged** — a single "data model" that mixes
  the planner's inventory with the implementer's DDL hides exactly the
  differences the framework exists to expose. Keep perspective rows
  distinct, and give each cell its own diagram (FR-21) instead of one
  merged column-level view.
- **Layer soup in the diagram** — stereotyping half the elements
  `#Application` and half `#Technology` because both are "real". Pick the
  interrogative's primary family; realize into the other.
- **Why as decoration** — a Motivation view that restates goals without
  drivers, constraints, and `Rel_Influence` edges is a list, not a model.
- **When as a Gantt chart** — timing in Zachman is events, sequences and
  cadence, not bars. Use `Rel_Triggering` chains and `Implementation_Event`
  elements, not a timeline swimlane.
- **Where as a floor plan** — location means distribution and responsibility
  for place, not geometry. A `Physical_Facility` without a
  `Technology_Node` it hosts or a `Business_Location` it serves is noise.

## Command set

| Command | Doc-type | Interrogative | Covers |
|---|---|---|---|
| `/arckit-zachman:zachman` | `ZACH` | — (all six) | 6 × 6 coverage matrix + interrogative→layer overview |
| `/arckit-zachman:zachman-what` | `ZWHA` | What (Data) | All six perspectives for data |
| `/arckit-zachman:zachman-how` | `ZHOW` | How (Function) | All six perspectives for function |
| `/arckit-zachman:zachman-where` | `ZWHR` | Where (Network) | All six perspectives for distribution |
| `/arckit-zachman:zachman-who` | `ZWHO` | Who (People) | All six perspectives for organisation |
| `/arckit-zachman:zachman-when` | `ZWHEN` | When (Time) | All six perspectives for events and timing |
| `/arckit-zachman:zachman-why` | `ZWHY` | Why (Motivation) | All six perspectives for goals and drivers |

All seven are single-instance artefacts (`ARC-{P}-{CODE}-v1.0.md` at the
project root). Re-running a command bumps the version instead of sequencing.
