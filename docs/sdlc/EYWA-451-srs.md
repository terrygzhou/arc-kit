# EYWA-451 — Zachman Enterprise Architecture Framework (PlantUML ArchiMate Style)

## Software Requirements Specification (SRS)

- **Issue:** EYWA-451 — "Add Zachman enterprise architecture framework with plantUML-based archimate style"
- **Status:** DRAFT — awaiting Terry's approval (Specify + Plan step; do not advance to `design_review` until approved)
- **Author:** Enterprise Architect (on behalf of Terry)
- **Date:** 2027-01-02
- **Baseline implementation:** commit `f8d7e27e` on branch `agent/enterprise-architect/eywa-451` (shipped ahead of this SRS; this document ratifies and pins what was built, and flags the decisions still to confirm at design review — see `docs/sdlc/EYWA-451-design.md`)
- **Companion documents:** `docs/sdlc/EYWA-451-design.md` (Architecture Solution: HLD / LLD / task plan), `docs/sdlc/EYWA-451-test-cases.md`, `openspec/changes/zachman-framework/`
- **Traceability contract:** `US-x → FR-x (US-x) → AC-x.y → TC-USx-nn`. IDs below are stable — never renumber once approved.

## 1. Problem statement

ArcKit already has method-shaped architecture frameworks (TOGAF ADM, OAA,
IT4IT), each of which prescribes an order of work. None of them answers the
prior, classificatory question: *which kinds of description exist at all, and
which are still missing?* An enterprise can be well advanced through a method
while nobody has ever written down, for example, who is responsible for a
data object at scope level, or what events drive a process at operational
level. The gaps are invisible precisely because no shared taxonomy names them.

The Zachman Framework (Zachman, 1987/1992) is that taxonomy: six
interrogatives (What, How, Where, Who, When, Why) crossed with six
perspectives (Scope, Business Model, System Model, Technology Model,
Detailed Representation, Functional/Operational) — 36 cells. It is a
classification, not a method: it prescribes no sequence. ArcKit needs the
taxonomy as first-class, generated artefacts so a gap shows up as a named,
empty cell instead of an unasked question.

## 2. Solution description (WHAT only)

Seven commands in a new `arckit-zachman` plugin:

1. One **umbrella** command that reports the full 36-cell coverage matrix
   (Populated / Deferred / TBD / Not started) plus a single view projecting
   the six interrogatives onto the ArchiMate layer stack.
2. Six **interrogative** commands — one per column (What, How, Where, Who,
   When, Why) — each covering **all six perspectives** for that
   interrogative, rendered as one ArchiMate-style view stereotyped to the
   interrogative's primary ArchiMate family.

Every artefact must make the undescribed visible: no perspective, and no
umbrella cell, may be silently absent. How the commands, templates, and
rendering are built is the Architecture Solution's concern
(`docs/sdlc/EYWA-451-design.md`); this SRS pins only behaviour.

## 3. Personas / audiences

| Audience | Zachman perspective | What they need from this feature |
|----------|--------------------|----------------------------------|
| Enterprise Planner | 1. Scope | An inventory of things, functions, places, roles, events, and goals the enterprise must track — before any system is designed. |
| Business Owner / Manager | 2. Business Model | Conceptual models: what the business does, what data means, who is responsible, what motivates it. |
| System Designer / Architect | 3. System Model | System-independent logical models and rationale, traceable to business needs. |
| System Builder / Constructor | 4. Technology Model | Physical schemas, platforms, and standards that implement the logical models. |
| System Implementer / Subcontractor | 5. Detailed Representation | The as-built representation: DDL, payloads, placement, timing, decision rationale. |
| Enterprise User | 6. Functional / Operational | The as-operated view: reports as used, procedures as performed, calendars as executed. |
| Enterprise Architect (operator) | all | One command per interrogative, one coverage view over all 36 cells, and views that stay consistent with each other. |

## 4. User stories

### US-1: Umbrella coverage matrix

**Story:** As an Enterprise Architect, I want one overview of all 36
Zachman cells (six interrogatives × six perspectives) with each cell's
status and evidence, so that I can see at a glance what is described,
what is deferred, and what has not been started.

**Priority:** Must

**Independent test:** Running the umbrella command for a project with no
interrogative artefacts reports all 36 cells as Not started, with no
invented content.

**Functional requirements:** FR-1 (US-1), FR-2 (US-1), FR-3 (US-1)

**Acceptance scenarios**

1. **Scenario:** Full matrix, no silent cells
   - Given a project with any subset of interrogative artefacts
   - When the Enterprise Architect runs the umbrella command
   - Then all 36 cells are present, each classified Populated, Deferred,
     TBD, or Not started, with a link to the source artefact where one exists

2. **Scenario:** No evidence, no invention
   - Given an interrogative artefact does not exist for a column
   - When the umbrella command classifies that column's cells
   - Then all six cells are Not started (not assumed from unrelated evidence,
     unless the evidence-assisted basis was chosen, in which case they are
     marked provisional)

3. **Scenario:** Layer map is a framework map, not a project model
   - Given the umbrella command completes
   - When the Enterprise Architect opens its ArchiMate-style view
   - Then the view contains exactly one element per interrogative (six total),
     stereotyped to its primary ArchiMate family, with realization edges
     running down the layer stack

**Acceptance criteria:** AC-1.1, AC-1.2, AC-1.3

**Out of scope:** Drawing the 36 cells as a diagram (the matrix is a table;
the diagram is the layer map only).

---

### US-2: What (Data) across all six perspectives

**Story:** As an Enterprise Architect, I want a What view that covers data
from the planner's inventory through to the operator's reports, so that a
data object is never described only at one level of abstraction.

**Priority:** Must

**Independent test:** Running the What command produces one artefact whose
perspective-coverage table has exactly six rows and whose view uses only
the data primary family (Application/Business data) except through
realization/serving edges.

**Functional requirements:** FR-4 (US-2), FR-5 (US-2)

**Acceptance scenarios**

1. **Scenario:** Six perspectives, each explicitly dispositioned
   - Given the What command runs for a project
   - When it produces its artefact
   - Then it contains exactly six perspective rows and six model-detail
     sections (Scope inventory → Business conceptual model → System logical
     model → Technology physical model → Detailed physical representation →
     Functional/Operational data as used), each Populated, Deferred, or TBD

2. **Scenario:** Single primary family
   - Given the What view is generated
   - When it is inspected
   - Then elements are stereotyped only into the Application/Business data
     family; any secondary family appears only via a realization or serving
     edge (concrete → abstract)

**Acceptance criteria:** AC-2.1, AC-2.2

**Out of scope:** Replacing the existing DATA (data-model) artefact — What
is the Zachman column view; DATA remains the deep logical model.

---

### US-3: How (Function) across all six perspectives

**Story:** As an Enterprise Architect, I want a How view covering function
from enterprise-function inventory to operational procedures, so that a
process is never modelled only as a system function.

**Priority:** Must

**Independent test:** The How artefact has exactly six perspective rows and
its view uses only the Business/Application behaviour family.

**Functional requirements:** FR-6 (US-3), FR-7 (US-3)

**Acceptance scenarios**

1. **Scenario:** Six perspectives for function
   - Given the How command runs
   - When it produces its artefact
   - Then exactly six perspective rows and six model-detail sections are
     present (function inventory → business process model → system
     functional model → technology process/interface model → detailed
     program/module model → operational procedures as performed)

2. **Scenario:** Behaviour family only
   - Given the How view is generated
   - When it is inspected
   - Then elements are stereotyped only into the Business/Application
     behaviour family, with realization edges from application to business

**Acceptance criteria:** AC-3.1, AC-3.2

**Out of scope:** Sequence or activity notation as the primary rendering —
the ArchiMate-style view is the deliverable; other notations may be linked
artefacts.

---

### US-4: Where (Network) across all six perspectives

**Story:** As an Enterprise Architect, I want a Where view covering
distribution from enterprise-location inventory to as-experienced
locations, so that "where" means responsibility for place, not a floor plan.

**Priority:** Must

**Independent test:** The Where artefact has exactly six perspective rows
and its view uses only the Technology/Physical family.

**Functional requirements:** FR-8 (US-4), FR-9 (US-4)

**Acceptance scenarios**

1. **Scenario:** Six perspectives for distribution
   - Given the Where command runs
   - When it produces its artefact
   - Then exactly six perspective rows and six model-detail sections are
     present (location inventory → business distribution model → system
     network architecture → technology platform/topology → detailed
     placement/addressing → operational locations as experienced)

2. **Scenario:** Network family only
   - Given the Where view is generated
   - When it is inspected
   - Then elements are stereotyped only into the Technology/Physical
     family, with realization edges from node to location

**Acceptance criteria:** AC-4.1, AC-4.2

**Out of scope:** Geometric floor plans and cabling diagrams as the primary
view.

---

### US-5: Who (People) across all six perspectives

**Story:** As an Enterprise Architect, I want a Who view covering people
from enterprise-role inventory to as-worked job/shift models, so that
responsibility is explicit at every level, not only in an org chart.

**Priority:** Must

**Independent test:** The Who artefact has exactly six perspective rows
and its view uses only the Business organisation/Motivation family.

**Functional requirements:** FR-10 (US-5), FR-11 (US-5)

**Acceptance scenarios**

1. **Scenario:** Six perspectives for people
   - Given the Who command runs
   - When it produces its artefact
   - Then exactly six perspective rows and six model-detail sections are
     present (role/stakeholder list → business organisation model →
     system actor/access model → technology role/provisioning model →
     detailed staffing/assignment → operational job/shift model)

2. **Scenario:** Organisation family only
   - Given the Who view is generated
   - When it is inspected
   - Then elements are stereotyped only into the Business
     organisation/Motivation family, with assignment edges from role to
     process/actor

**Acceptance criteria:** AC-5.1, AC-5.2

**Out of scope:** Headcount or staffing forecasts — assignments and
responsibilities, not resourcing plans.

---

### US-6: When (Time) across all six perspectives

**Story:** As an Enterprise Architect, I want a When view covering events
and timing from enterprise-event inventory to as-executed calendars and
runbooks, so that sequence and cadence are modelled as events, not as bars.

**Priority:** Must

**Independent test:** The When artefact has exactly six perspective rows
and its view uses only the Implementation/events family.

**Functional requirements:** FR-12 (US-6), FR-13 (US-6)

**Acceptance scenarios**

1. **Scenario:** Six perspectives for time
   - Given the When command runs
   - When it produces its artefact
   - Then exactly six perspective rows and six model-detail sections are
     present (event/cycle list → business event/schedule model → system
     event/state model → technology scheduling/throughput model →
     detailed timing/sequencing → operational calendars/runbooks)

2. **Scenario:** Events, not a Gantt chart
   - Given the When view is generated
   - When it is inspected
   - Then elements are stereotyped only into the Implementation/events
     family and sequencing is shown with triggering edges, not a timeline
     swimlane

**Acceptance criteria:** AC-6.1, AC-6.2

**Out of scope:** Project schedules and Gantt charts — those belong to the
roadmap artefacts, not to the When column.

---

### US-7: Why (Motivation) across all six perspectives

**Story:** As an Enterprise Architect, I want a Why view covering
motivation from enterprise-goal inventory to as-experienced measures and
incentives, so that every architectural choice can be traced to a driver,
goal, or constraint.

**Priority:** Must

**Independent test:** The Why artefact has exactly six perspective rows
and its view uses only the Motivation/Strategy family.

**Functional requirements:** FR-14 (US-7), FR-15 (US-7)

**Acceptance scenarios**

1. **Scenario:** Six perspectives for motivation
   - Given the Why command runs
   - When it produces its artefact
   - Then exactly six perspective rows and six model-detail sections are
     present (goal/constraint list → business goals and strategy model →
     system requirements and rationale → technology standards and rationale
     → detailed design-decision rationale → operational measures and
     incentives)

2. **Scenario:** Motivation is a model, not a list
   - Given the Why view is generated
   - When it is inspected
   - Then elements are stereotyped only into the Motivation/Strategy
     family and drivers influence goals through influence edges

**Acceptance criteria:** AC-7.1, AC-7.2

**Out of scope:** A full Business Motivation Model — Why is the Zachman
column view; BMM remains the deep motivation artefact.

---

### US-8: Cross-cutting quality and traceability

**Story:** As an Enterprise Architect, I want every interrogative artefact
to pass the same quality gates and to trace every diagram element back to
a perspective and a source artefact, so that two interrogatives cannot
quietly disagree about the same thing.

**Priority:** Must

**Independent test:** An artefact with an untraced element or a layer
holding more than 12 elements fails its gate check and is remediated or
split before delivery.

**Functional requirements:** FR-16 (US-8), FR-17 (US-8), FR-18 (US-8)

**Acceptance scenarios**

1. **Scenario:** Gates Z1–Z6 on every artefact
   - Given any of the seven commands completes
   - When its artefact is inspected
   - Then it records the disposition of all six quality gates (complete
     perspective coverage, single-interrogative focus, perspective
     traceability, realization discipline, column cross-check,
     self-contained rendering)

2. **Scenario:** Elements trace to perspective and source
   - Given a diagram element appears in an interrogative view
   - When its trace is checked
   - Then it cites at least one perspective row and one source artefact
     (requirements, data, architecture, decision, stakeholder, …) or an
     intake answer

3. **Scenario:** Re-running updates, never duplicates
   - Given an interrogative artefact already exists for a project
   - When the same command runs again
   - Then it bumps the existing artefact's version instead of creating a
     second, sequenced copy

**Acceptance criteria:** AC-8.1, AC-8.2, AC-8.3

**Out of scope:** Cross-interrogative auto-harmonisation — disagreements
between sibling artefacts are recorded, not silently merged.

---

### US-9: Run the whole framework in one suggested pass

**Story:** As an Enterprise Architect, I want a single recipe that runs
the umbrella overview followed by all six interrogatives, so that a new
project can be Zachman-mapped end-to-end without remembering the order.

**Priority:** Should

**Independent test:** The recipe lists exactly the seven commands in
overview-first order, each producing its own doc-type.

**Functional requirements:** FR-19 (US-9), FR-20 (US-9)

**Acceptance scenarios**

1. **Scenario:** Recipe covers all seven
   - Given the full-framework recipe is loaded
   - When its targets are listed
   - Then it contains exactly the umbrella and the six interrogative
     targets, each mapped to its command and doc-type

2. **Scenario:** Order is a suggestion, not a dependency chain
   - Given any interrogative is run outside the recipe
   - When it executes
   - Then it succeeds on its own evidence; the recipe's order (overview,
     then interrogatives, What before How where a dependency exists)
     constrains nothing

**Acceptance criteria:** AC-9.1, AC-9.2

**Out of scope:** Enforcing a sequence between interrogatives in the
commands themselves — Zachman is a taxonomy, not a method.

## 5. Functional requirements

| ID | Requirement | Traces to |
|----|-------------|-----------|
| FR-1 | The umbrella command SHALL report all 36 cells (6 perspectives × 6 interrogatives), each classified Populated, Deferred, TBD, or Not started, linking the source interrogative artefact where one exists. | US-1 |
| FR-2 | A cell with no evidence SHALL be Not started; evidence-assisted classification SHALL be marked provisional. No cell SHALL be invented. | US-1 |
| FR-3 | The umbrella SHALL emit one ArchiMate-style layer-map view with exactly one element per interrogative (six total), stereotyped to its primary ArchiMate family, with realization edges down the stack. | US-1 |
| FR-4 | The What command SHALL cover all six perspectives for data, each dispositioned Populated, Deferred, or TBD, with no silently absent row. | US-2 |
| FR-5 | The What view SHALL use only the Application/Business data primary family; secondary families SHALL appear only through realization/serving edges. | US-2 |
| FR-6 | The How command SHALL cover all six perspectives for function, each dispositioned Populated, Deferred, or TBD. | US-3 |
| FR-7 | The How view SHALL use only the Business/Application behaviour primary family. | US-3 |
| FR-8 | The Where command SHALL cover all six perspectives for distribution, each dispositioned Populated, Deferred, or TBD. | US-4 |
| FR-9 | The Where view SHALL use only the Technology/Physical primary family. | US-4 |
| FR-10 | The Who command SHALL cover all six perspectives for people, each dispositioned Populated, Deferred, or TBD. | US-5 |
| FR-11 | The Who view SHALL use only the Business organisation/Motivation primary family. | US-5 |
| FR-12 | The When command SHALL cover all six perspectives for time, each dispositioned Populated, Deferred, or TBD. | US-6 |
| FR-13 | The When view SHALL use only the Implementation/events primary family, sequencing events with triggering edges rather than a timeline. | US-6 |
| FR-14 | The Why command SHALL cover all six perspectives for motivation, each dispositioned Populated, Deferred, or TBD. | US-7 |
| FR-15 | The Why view SHALL use only the Motivation/Strategy primary family, with drivers influencing goals through influence edges. | US-7 |
| FR-16 | Every artefact SHALL record the disposition of quality gates Z1–Z6 (perspective coverage, single-interrogative focus, perspective traceability, realization discipline, column cross-check, self-contained rendering). | US-8 |
| FR-17 | Every diagram element SHALL trace to at least one perspective row and one source artefact or intake answer. | US-8 |
| FR-18 | All seven doc-types (ZACH, ZWHA, ZHOW, ZWHR, ZWHO, ZWHEN, ZWHY) SHALL be single-instance at the project root: re-running a command SHALL bump the version, not create a sequenced copy. | US-8 |
| FR-19 | A full-framework recipe SHALL contain exactly the umbrella target plus the six interrogative targets, each bound to its command and doc-type. | US-9 |
| FR-20 | The recipe order SHALL be a suggestion only; each interrogative SHALL run independently. | US-9 |

## 6. Acceptance criteria

Each AC states its verification method. IDs are the contract with
`docs/sdlc/EYWA-451-test-cases.md` (`AC-x.y → TC-USx-nn`).

| AC | Criterion | Verifies | Method |
|----|-----------|----------|--------|
| AC-1.1 | Umbrella artefact contains a 36-cell matrix with all six perspectives and all six interrogatives represented, using only the four cell states. | FR-1 | Test |
| AC-1.2 | With no interrogative artefacts present, all 36 cells classify as Not started and none carries a fabricated source. | FR-2 | Test / Demo |
| AC-1.3 | Umbrella view contains exactly one element per interrogative (six), uses the pinned ArchiMate include, and places Motivation above Function/People above Data above Network above Time. | FR-3 | Test |
| AC-2.1 | What artefact has exactly six perspective-coverage rows and six model-detail sections. | FR-4 | Test |
| AC-2.2 | What view's primary family is Application/Business data; secondary families appear only via realization/serving edges. | FR-5 | Inspection |
| AC-3.1 | How artefact has exactly six perspective-coverage rows and six model-detail sections. | FR-6 | Test |
| AC-3.2 | How view's primary family is Business/Application behaviour. | FR-7 | Inspection |
| AC-4.1 | Where artefact has exactly six perspective-coverage rows and six model-detail sections. | FR-8 | Test |
| AC-4.2 | Where view's primary family is Technology/Physical. | FR-9 | Inspection |
| AC-5.1 | Who artefact has exactly six perspective-coverage rows and six model-detail sections. | FR-10 | Test |
| AC-5.2 | Who view's primary family is Business organisation/Motivation. | FR-11 | Inspection |
| AC-6.1 | When artefact has exactly six perspective-coverage rows and six model-detail sections. | FR-12 | Test |
| AC-6.2 | When view's primary family is Implementation/events, sequenced with triggering edges. | FR-13 | Inspection |
| AC-7.1 | Why artefact has exactly six perspective-coverage rows and six model-detail sections. | FR-14 | Test |
| AC-7.2 | Why view's primary family is Motivation/Strategy, with influence edges from drivers to goals. | FR-15 | Inspection |
| AC-8.1 | Every command and template records gates Z1–Z6. | FR-16 | Test |
| AC-8.2 | Every template's coverage rows require a status token, forcing a disposition per perspective. | FR-17 | Test |
| AC-8.3 | No Zachman doc-type is registered as multi-instance; filenames carry no sequence number. | FR-18 | Test |
| AC-9.1 | The recipe contains exactly seven targets, one per command/doc-type. | FR-19 | Test |
| AC-9.2 | The recipe is described as a suggested order, not a dependency chain (the How target's only interrogative dependency is What). | FR-20 | Inspection |

## 7. Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | **Self-contained, offline rendering.** Every view renders to a standalone image file with no external server and no network dependency; the inline source remains the source of truth. (AC-1.3, AC-8.1 / Z6) |
| NFR-2 | **Realization discipline.** Realization edges point concrete → abstract; no layer holds more than 12 elements — above 12, split at a natural boundary and cross-link the sibling view (split-never-drop). (FR-16 / Z4) |
| NFR-3 | **Taxonomy, not method.** No command or recipe SHALL imply that one perspective or interrogative must be completed before another; order appears only as a suggestion. (FR-20) |
| NFR-4 | **Discoverability.** All seven doc-types are registered in the central doc-type registry and the Pages allow-list, so generated artefacts are recognised, filed, and rendered without special-casing. (FR-18) |
| NFR-5 | **No silent gaps.** An undescribed perspective or cell is always visible as Deferred, TBD, or Not started — never omitted. (FR-1, FR-2, FR-4, FR-6, FR-8, FR-10, FR-12, FR-14) |
| NFR-6 | **Consistency with sibling columns.** Where a sibling interrogative artefact exists, shared names/IDs agree; disagreements are recorded, not silently harmonised. (FR-16 / Z5) |

## 8. Edge cases

- **Empty project (no prior artefacts):** every interrogative artefact is
  built from intake alone; every unanswered intake question renders as
  TBD, never as a guessed value.
- **Partial project (some interrogative artefacts exist):** the umbrella
  reads their coverage tables; a missing column is Not started, not
  inferred from neighbouring columns.
- **More than 12 elements in one layer:** split at a natural boundary,
  cross-link the sibling view; do not drop elements to fit the ceiling.
- **Re-run of an existing artefact:** version bump, not a new file
  (FR-18); intake is re-asked with prior answers prefilled, so a re-run
  can confirm, override, or skip each question.
- **Skipped intake:** the perspective renders TBD with the skip recorded,
  preserving NFR-5.
- **A secondary ArchiMate family is genuinely needed:** it enters only as
  the target of a realization/serving edge, never as a co-equal layer
  (layer soup is the main failure mode this guards against).
- **Recipe run with only principles present:** interrogatives still run;
  the recipe's suggested order does not gate execution.

## 9. Dependencies

- ArcKit core plugin (`arckit`) — provides the doc-type registry, filename
  validation, project creation, and shared intake/rendering references.
- Existing artefact families as evidence sources: REQ, STKE, DATA, ARCH,
  ADR, ROAD, SOBC, STRAT, PRIN, BMM.
- PlantUML with ArchiMate notation support (pinned version in the
  Architecture Solution).

## 10. Out of scope

- A prescribed Zachman method, lifecycle, or phase order.
- A 36-cell diagram (the matrix is a table; the diagram is the layer map).
- Replacing DATA, BMM, or ARCH artefacts — Zachman views complement them.
- Mermaid or D2 as the primary rendering (ArchiMate-style view only).
- New hooks or converter targets beyond registering the plugin in the
  existing distribution lists.
- Cell-name standardisation beyond ArcKit's canonical catalogue — Zachman
  published illustrative examples, not a single authoritative register.

## 11. Diagrams (WHAT level only)

Covers FR-1, FR-2, FR-18, FR-19, FR-20; AC-1.1, AC-1.2, AC-8.3, AC-9.1.

```mermaid title="Zachman actor map — who runs what, and what it produces"
flowchart LR
    EA[Enterprise Architect] -->|runs umbrella| UMB[Umbrella overview]
    EA -->|runs interrogative| INT[Interrogative artefact]
    EA -->|runs recipe| REC[Full-framework recipe]
    REC --> UMB
    REC --> INT
    UMB -->|36-cell coverage matrix| COV[Coverage view]
    INT -->|one view, six perspectives| VIEW[ArchiMate-style view]
    COV -.->|reads coverage tables| INT
    EA -->|re-runs| INT
    INT -.->|version bump, no duplicate| INT
```

Covers FR-1, FR-2, NFR-5; AC-1.1, AC-1.2, AC-8.1 (Z1).

```mermaid title="Zachman cell lifecycle — a cell is never silent"
stateDiagram-v2
    [*] --> NotStarted: no evidence, no artefact
    NotStarted --> Populated: evidence + source cited
    NotStarted --> Deferred: consciously postponed, owner recorded
    NotStarted --> TBD: intake skipped
    TBD --> Populated: evidence arrives
    Deferred --> Populated: work resumed
    Populated --> Deferred: evidence withdrawn
```

## 12. Approval

- [ ] SRS approved by Terry — reply on EYWA-451 (approve, or list changes).
  On approval, the Specify + Plan step advances to `design_review`
  (Chief Engineer). Until then the issue stays in `specify_plan`.
- The Architecture Solution (`docs/sdlc/EYWA-451-design.md`) is drafted
  alongside this SRS so design review can start from a complete plan; it
  does not imply approval — its HLD/LLD decisions are for design review
  to confirm, and any SRS change re-opens the affected FR/AC IDs only.
