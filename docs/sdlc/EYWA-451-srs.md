# EYWA-451 — Zachman Enterprise Architecture Framework (PlantUML ArchiMate Style)

## Software Requirements Specification (SRS)

- **Issue:** EYWA-451 — "Add Zachman enterprise architecture framework with plantUML-based archimate style"
- **Status:** DRAFT — awaiting Terry's approval (Specify + Plan step; do not advance to `design_review` until approved). Revised 2027-01-02 per Terry's comment on the triggering thread: diagramming requirement for each cell (US-10, FR-21…FR-25, AC-10.1…AC-10.5); existing FR/AC IDs unchanged, family FRs (FR-5/7/9/11/13/15) now read per cell diagram. Revised again 2027-01-02 per Terry's "cross check and research zachman framework official documents": chronology corrected (1987 = 5 rows × 3 interrogatives, 1992 = 5 × 6, sixth row added later — §1, §13), official reification row names added alongside the legacy labels (FR-26, AC-11.1, US-11), and the 6 × 6 cell catalogue verified cell-by-cell against Sowa & Zachman (1992) and Zachman (2008) (§13). Existing FR/AC IDs unchanged.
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

The Zachman Framework is that taxonomy: six interrogatives (What, How,
Where, Who, When, Why) crossed with six perspectives — 36 cells. It is a
classification, not a method: it prescribes no sequence. ArcKit needs the
taxonomy as first-class, generated artefacts so a gap shows up as a named,
empty cell instead of an unasked question.

The 6 × 6 form is the *current* (v3.0) form, not the original. Zachman
(1987) published 5 rows × 3 interrogatives (What/How/Where — 15 cells);
Sowa & Zachman (1992) extended it to 5 rows × 6 interrogatives (30
cells); the sixth row (Functioning Enterprise / Instantiation) was added
later. The perspective rows carry two official names: the legacy labels
used throughout this SRS (Scope, Business Model, System Model,
Technology Model, Detailed Representation, Functional/Operational) and
the reification transformations of Zachman's 2008 concise definition
(Identification, Definition, Representation, Specification,
Configuration, Instantiation). The full cross-check against the official
documents — chronology, audiences, and a cell-by-cell verdict for the
6 × 6 catalogue — is §13; FR-26 pins the dual naming so no artefact
needs to choose between them.

## 2. Solution description (WHAT only)

Seven commands in a new `arckit-zachman` plugin:

1. One **umbrella** command that reports the full 36-cell coverage matrix
   (Populated / Deferred / TBD / Not started) plus a single view projecting
   the six interrogatives onto the ArchiMate layer stack.
2. Six **interrogative** commands — one per column (What, How, Where, Who,
   When, Why) — each covering **all six perspectives** for that
   interrogative, rendered as **one dedicated ArchiMate-style diagram per
   cell** (six cell diagrams per interrogative artefact, 36 in total),
   each diagram stereotyped to the interrogative's primary ArchiMate
   family and modelling only that cell's canonical model. A merged
   column-level view mixing all six perspectives is not a substitute:
   each cell is reviewed at its own abstraction.

Every artefact must make the undescribed visible: no perspective, and no
umbrella cell, may be silently absent. How the commands, templates, and
rendering are built is the Architecture Solution's concern
(`docs/sdlc/EYWA-451-design.md`); this SRS pins only behaviour.

## 3. Personas / audiences

| Audience (1992) | Zachman perspective (legacy label) | Official reification name (Zachman 2008 / v3.0) | What they need from this feature |
|-----------------|-----------------------------------|-------------------------------------------------|----------------------------------|
| Enterprise Planner | 1. Scope | Identification | An inventory of things, functions, places, roles, events, and goals the enterprise must track — before any system is designed. |
| Business Owner | 2. Business Model | Definition | Conceptual models: what the business does, what data means, who is responsible, what motivates it. |
| System Designer | 3. System Model | Representation | System-independent logical models and rationale, traceable to business needs. |
| System Builder | 4. Technology Model | Specification | Physical schemas, platforms, and standards that implement the logical models. |
| Subcontractor | 5. Detailed Representation | Configuration | The as-built representation: DDL, payloads, placement, timing, decision rationale. |
| Enterprise User | 6. Functional / Operational (Functioning Enterprise) | Instantiation | The as-operated view: reports as used, procedures as performed, calendars as executed. Row 6 postdates the 1992 paper (see §13). |
| Enterprise Architect (operator) | all | all | One command per interrogative, one coverage view over all 36 cells, and views that stay consistent with each other. |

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

**Out of scope:** Drawing all 36 cells in one umbrella diagram (the matrix
is a table; the layer map is the framework map only). The 36 cell diagrams
themselves live in the six interrogative artefacts (US-10, FR-21…FR-25);
the umbrella links each Populated cell to its cell diagram (FR-24).

---

### US-2: What (Data) across all six perspectives

**Story:** As an Enterprise Architect, I want What cell diagrams that cover data
from the planner's inventory through to the operator's reports, so that a
data object is never described only at one level of abstraction.

**Priority:** Must

**Independent test:** Running the What command produces one artefact whose
perspective-coverage table has exactly six rows and whose six cell diagrams
each use only the data primary family (Application/Business data) except
through realization/serving edges.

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
   - Given each What cell diagram is generated
   - When it is inspected
   - Then elements are stereotyped only into the Application/Business data
     family; any secondary family appears only via a realization or serving
     edge (concrete → abstract)

**Acceptance criteria:** AC-2.1, AC-2.2

**Out of scope:** Replacing the existing DATA (data-model) artefact — What
is the Zachman column view; DATA remains the deep logical model.

---

### US-3: How (Function) across all six perspectives

**Story:** As an Enterprise Architect, I want How cell diagrams covering function
from enterprise-function inventory to operational procedures, so that a
process is never modelled only as a system function.

**Priority:** Must

**Independent test:** The How artefact has exactly six perspective rows and
each of its six cell diagrams uses only the Business/Application behaviour family.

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
   - Given each How cell diagram is generated
   - When it is inspected
   - Then elements are stereotyped only into the Business/Application
     behaviour family, with realization edges from application to business

**Acceptance criteria:** AC-3.1, AC-3.2

**Out of scope:** Sequence or activity notation as the primary rendering —
the per-cell ArchiMate-style diagrams are the deliverable; other notations may be linked
artefacts.

---

### US-4: Where (Network) across all six perspectives

**Story:** As an Enterprise Architect, I want Where cell diagrams covering
distribution from enterprise-location inventory to as-experienced
locations, so that "where" means responsibility for place, not a floor plan.

**Priority:** Must

**Independent test:** The Where artefact has exactly six perspective rows
and each of its six cell diagrams uses only the Technology/Physical family.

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
   - Given each Where cell diagram is generated
   - When it is inspected
   - Then elements are stereotyped only into the Technology/Physical
     family, with realization edges from node to location

**Acceptance criteria:** AC-4.1, AC-4.2

**Out of scope:** Geometric floor plans and cabling diagrams as the primary
view.

---

### US-5: Who (People) across all six perspectives

**Story:** As an Enterprise Architect, I want Who cell diagrams covering people
from enterprise-role inventory to as-worked job/shift models, so that
responsibility is explicit at every level, not only in an org chart.

**Priority:** Must

**Independent test:** The Who artefact has exactly six perspective rows
and each of its six cell diagrams uses only the Business organisation/Motivation family.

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
   - Given each Who cell diagram is generated
   - When it is inspected
   - Then elements are stereotyped only into the Business
     organisation/Motivation family, with assignment edges from role to
     process/actor

**Acceptance criteria:** AC-5.1, AC-5.2

**Out of scope:** Headcount or staffing forecasts — assignments and
responsibilities, not resourcing plans.

---

### US-6: When (Time) across all six perspectives

**Story:** As an Enterprise Architect, I want When cell diagrams covering events
and timing from enterprise-event inventory to as-executed calendars and
runbooks, so that sequence and cadence are modelled as events, not as bars.

**Priority:** Must

**Independent test:** The When artefact has exactly six perspective rows
and each of its six cell diagrams uses only the Implementation/events family.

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
   - Given each When cell diagram is generated
   - When it is inspected
   - Then elements are stereotyped only into the Implementation/events
     family and sequencing is shown with triggering edges, not a timeline
     swimlane

**Acceptance criteria:** AC-6.1, AC-6.2

**Out of scope:** Project schedules and Gantt charts — those belong to the
roadmap artefacts, not to the When column.

---

### US-7: Why (Motivation) across all six perspectives

**Story:** As an Enterprise Architect, I want Why cell diagrams covering
motivation from enterprise-goal inventory to as-experienced measures and
incentives, so that every architectural choice can be traced to a driver,
goal, or constraint.

**Priority:** Must

**Independent test:** The Why artefact has exactly six perspective rows
and each of its six cell diagrams uses only the Motivation/Strategy family.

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
   - Given each Why cell diagram is generated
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
     second, sequenced copy: the first run returns `v1.0`, a re-run returns
     the highest existing numeric `MAJOR.MINOR` for that exact project and
     doc-type plus one minor, and an explicit version is used unchanged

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
     then interrogatives) constrains nothing, and every recipe target —
     including `ZHOW` — has empty `deps` (no `ZWHA` dependency, no `PRIN`
     target or dependency)

**Acceptance criteria:** AC-9.1, AC-9.2

**Out of scope:** Enforcing a sequence between interrogatives in the
commands themselves — Zachman is a taxonomy, not a method.

---

### US-10: A diagram for each cell of the Zachman matrix

**Story:** As an Enterprise Architect, I want one dedicated diagram for
each of the 36 Zachman cells — one per perspective within each
interrogative artefact — so that each cell's model can be reviewed at its
own abstraction, instead of six perspectives being merged into a single
column-level view that hides exactly the differences the framework exists
to expose.

**Priority:** Must

**Independent test:** Each interrogative template contains exactly six
cell-diagram sections (one per perspective, 36 across the six templates),
and each Populated cell diagram models only that cell's canonical model,
using only its interrogative's primary ArchiMate family.

**Functional requirements:** FR-21 (US-10), FR-22 (US-10), FR-23 (US-10),
FR-24 (US-10), FR-25 (US-10)

**Acceptance scenarios**

1. **Scenario:** Six cell diagrams per interrogative artefact
   - Given any interrogative command runs
   - When it produces its artefact
   - Then the artefact contains exactly six cell-diagram sections, one
     per perspective (1–6), each titled with its interrogative,
     perspective, and canonical cell model; no diagram merges two or
     more perspectives, and no perspective lacks a section

2. **Scenario:** Populated cells are modelled; Deferred/TBD cells are not invented
   - Given a cell is Populated, Deferred, or TBD
   - When its cell diagram is inspected
   - Then a Populated cell diagram models only that cell's canonical
     model (per the 6 × 6 catalogue), while a Deferred/TBD cell diagram
     carries no model elements — only its disposition (status, owner
     for Deferred, skip recorded for TBD)

3. **Scenario:** Cell diagrams stay in the interrogative's family and trace
   - Given any cell diagram is generated
   - When it is inspected
   - Then it uses only the interrogative's primary ArchiMate family
     (secondary families only via realization/serving edges), holds at
     most 12 elements, is titled/identified as one cell, and every
     element traces to that perspective row and a source artefact or
     intake answer

4. **Scenario:** The umbrella reaches every Populated cell diagram
   - Given an interrogative artefact exists with Populated cells
   - When the umbrella command reports the coverage matrix
   - Then each Populated cell links to that cell's diagram section in
     the interrogative artefact, and Deferred, TBD, and Not started
     cells show their disposition with no diagram link

5. **Scenario:** Each Populated cell diagram is delivered as its own image
   - Given a Populated cell diagram is generated
   - When it is delivered
   - Then it renders to its own self-contained `.svg` named for its
     interrogative and perspective row, with the inline PlantUML source
     retained as the source of truth

**Acceptance criteria:** AC-10.1, AC-10.2, AC-10.3, AC-10.4, AC-10.5

**Out of scope:** A single diagram combining all 36 cells (that is the
umbrella layer map, FR-3, not a cell diagram), and any cell diagram
showing another perspective's model — cross-perspective relationships
are recorded in the traceability/cross-check tables, not drawn into a
sibling cell's diagram.

### US-11: Official-source fidelity of the row and cell naming

**Story:** As an Enterprise Architect, I want every perspective row named
both ways Zachman names it — the legacy label (Scope, Business Model, …)
and the official reification transformation (Identification, Definition,
…), with the 1992 audience for rows 1–5 — and the cell catalogue
traceable to the official documents, so that an artefact can be checked
against Zachman (1987), Sowa & Zachman (1992), and Zachman (2008)
instead of trusting ArcKit's gloss.

**Priority:** Must

**Independent test:** The reference names all six reification
transformations, cites all three official sources, and states the
chronology (1987 = 15 cells, 1992 = 30 cells, sixth row added later);
the SRS §13 verdict table accounts for all 36 cells.

**Functional requirements:** FR-26 (US-11)

**Acceptance scenarios**

1. **Scenario:** Dual row naming, no silent rename
   - Given any perspective row is named in a requirement, template, or
     command
   - When it is inspected
   - Then it carries the legacy label and, where the official
     transformation matters (reference, SRS §13), the reification name —
     Identification, Definition, Representation, Specification,
     Configuration, Instantiation — with the 1992 audience for rows 1–5
     and Row 6 identified as the later Functioning Enterprise /
     Instantiation addition

2. **Scenario:** Cell catalogue is anchored, not invented
   - Given a cell's canonical model is used in a cell diagram
   - When its source basis is checked (§13)
   - Then rows 1–5 trace to Sowa & Zachman (1992) Figure 6 / Tables 2–4
     (whose cell names the authors themselves called "suggestive, but
     not definitive") and Row 6 traces to the v3.0 Instantiation
     addition; ArcKit glosses that extend the 1992 wording are marked
     as ArcKit's, not presented as Zachman's exact words

**Acceptance criteria:** AC-11.1

**Out of scope:** Renaming the legacy labels in templates and commands
— they are the widely used equivalents and the conformance tests pin
them; the reification names are added alongside, not substituted.

---

## 5. Functional requirements

| ID | Requirement | Traces to |
|----|-------------|-----------|
| FR-1 | The umbrella command SHALL report all 36 cells (6 perspectives × 6 interrogatives), each classified Populated, Deferred, TBD, or Not started, linking the source interrogative artefact where one exists. | US-1 |
| FR-2 | A cell with no evidence SHALL be Not started; evidence-assisted classification SHALL be marked provisional. No cell SHALL be invented. | US-1 |
| FR-3 | The umbrella SHALL emit one ArchiMate-style layer-map view with exactly one element per interrogative (six total), stereotyped to its primary ArchiMate family, with realization edges down the stack. | US-1 |
| FR-4 | The What command SHALL cover all six perspectives for data, each dispositioned Populated, Deferred, or TBD, with no silently absent row. | US-2 |
| FR-5 | Each What cell diagram SHALL use only the Application/Business data primary family; secondary families SHALL appear only through realization/serving edges. | US-2 |
| FR-6 | The How command SHALL cover all six perspectives for function, each dispositioned Populated, Deferred, or TBD. | US-3 |
| FR-7 | Each How cell diagram SHALL use only the Business/Application behaviour primary family. | US-3 |
| FR-8 | The Where command SHALL cover all six perspectives for distribution, each dispositioned Populated, Deferred, or TBD. | US-4 |
| FR-9 | Each Where cell diagram SHALL use only the Technology/Physical primary family. | US-4 |
| FR-10 | The Who command SHALL cover all six perspectives for people, each dispositioned Populated, Deferred, or TBD. | US-5 |
| FR-11 | Each Who cell diagram SHALL use only the Business organisation/Motivation primary family. | US-5 |
| FR-12 | The When command SHALL cover all six perspectives for time, each dispositioned Populated, Deferred, or TBD. | US-6 |
| FR-13 | Each When cell diagram SHALL use only the Implementation/events primary family, sequencing events with triggering edges rather than a timeline. | US-6 |
| FR-14 | The Why command SHALL cover all six perspectives for motivation, each dispositioned Populated, Deferred, or TBD. | US-7 |
| FR-15 | Each Why cell diagram SHALL use only the Motivation/Strategy primary family, with drivers influencing goals through influence edges. | US-7 |
| FR-16 | Every artefact SHALL record the disposition of quality gates Z1–Z6 (perspective coverage, single-interrogative focus, perspective traceability, realization discipline, column cross-check, self-contained rendering). | US-8 |
| FR-17 | Every diagram element SHALL trace to at least one perspective row and one source artefact or intake answer. | US-8 |
| FR-18 | All seven doc-types (ZACH, ZWHA, ZHOW, ZWHR, ZWHO, ZWHEN, ZWHY) SHALL be single-instance at the project root: re-running a command SHALL bump the version, not create a sequenced copy. `--next-version DIR` SHALL return `1.0` when no exact `ARC-{P}-{CODE}-v*.md` artefact exists in `DIR`, otherwise the highest numeric `MAJOR.MINOR` found for that exact project/doc-type plus one minor; an explicit version SHALL be used unchanged. | US-8 |
| FR-19 | A full-framework recipe SHALL contain exactly the umbrella target plus the six interrogative targets (seven total, no `PRIN` target), each bound to its command and doc-type. | US-9 |
| FR-20 | The recipe order SHALL be a suggestion only; every target SHALL have empty `deps` and each interrogative SHALL run independently. | US-9 |
| FR-21 | Each interrogative artefact SHALL contain exactly six cell-diagram sections — one per perspective (1–6), 36 across the six interrogative artefacts — each titled with its interrogative, perspective, and canonical cell model from the 6 × 6 catalogue. No diagram SHALL merge two or more perspectives. | US-10 |
| FR-22 | A Populated cell diagram SHALL model only that cell's canonical model. A Deferred or TBD cell diagram SHALL carry no model elements, only its disposition (status, owner for Deferred, skip recorded for TBD). | US-10 |
| FR-23 | Each cell diagram SHALL use only its interrogative's primary ArchiMate family (secondary families only via realization/serving edges), hold at most 12 elements, and trace every element to that perspective row and a source artefact or intake answer. | US-10 |
| FR-24 | The umbrella matrix SHALL link each Populated cell to its cell-diagram section in the interrogative artefact; Deferred, TBD, and Not started cells SHALL show their disposition with no diagram link. | US-10 |
| FR-25 | Each Populated cell diagram SHALL render to its own self-contained `.svg` named for its interrogative and perspective row, with the inline PlantUML source retained as the source of truth. | US-10 |
| FR-26 | Each perspective row SHALL be named by its legacy label (Scope … Functional/Operational) and, in the reference and SRS §13, by its official reification transformation (Identification … Instantiation), with the Sowa & Zachman (1992) audience for rows 1–5 and Row 6 identified as the later Functioning Enterprise / Instantiation addition. Cell models SHALL be anchored to Sowa & Zachman (1992) for rows 1–5 and to the v3.0 Instantiation addition for Row 6, with ArcKit extensions marked as ArcKit's. | US-11 |

## 6. Acceptance criteria

Each AC states its verification method. IDs are the contract with
`docs/sdlc/EYWA-451-test-cases.md` (`AC-x.y → TC-USx-nn`).

| AC | Criterion | Verifies | Method |
|----|-----------|----------|--------|
| AC-1.1 | Umbrella artefact contains a 36-cell matrix with all six perspectives and all six interrogatives represented, using only the four cell states. | FR-1 | Test |
| AC-1.2 | With no interrogative artefacts present, all 36 cells classify as Not started and none carries a fabricated source. | FR-2 | Test / Demo |
| AC-1.3 | Umbrella view contains exactly one element per interrogative (six), uses the pinned ArchiMate include, and places Motivation above Function/People above Data above Network above Time. | FR-3 | Test |
| AC-2.1 | What artefact has exactly six perspective-coverage rows and six model-detail sections. | FR-4 | Test |
| AC-2.2 | Each What cell diagram's primary family is Application/Business data; secondary families appear only via realization/serving edges. | FR-5 | Inspection |
| AC-3.1 | How artefact has exactly six perspective-coverage rows and six model-detail sections. | FR-6 | Test |
| AC-3.2 | Each How cell diagram's primary family is Business/Application behaviour. | FR-7 | Inspection |
| AC-4.1 | Where artefact has exactly six perspective-coverage rows and six model-detail sections. | FR-8 | Test |
| AC-4.2 | Each Where cell diagram's primary family is Technology/Physical. | FR-9 | Inspection |
| AC-5.1 | Who artefact has exactly six perspective-coverage rows and six model-detail sections. | FR-10 | Test |
| AC-5.2 | Each Who cell diagram's primary family is Business organisation/Motivation. | FR-11 | Inspection |
| AC-6.1 | When artefact has exactly six perspective-coverage rows and six model-detail sections. | FR-12 | Test |
| AC-6.2 | Each When cell diagram's primary family is Implementation/events, sequenced with triggering edges. | FR-13 | Inspection |
| AC-7.1 | Why artefact has exactly six perspective-coverage rows and six model-detail sections. | FR-14 | Test |
| AC-7.2 | Each Why cell diagram's primary family is Motivation/Strategy, with influence edges from drivers to goals. | FR-15 | Inspection |
| AC-8.1 | Every command and template records gates Z1–Z6. | FR-16 | Test |
| AC-8.2 | Every template's coverage rows require a status token, forcing a disposition per perspective. | FR-17 | Test |
| AC-8.3 | No Zachman doc-type is registered as multi-instance; filenames carry no sequence number. | FR-18 | Test |
| AC-8.4 | Both helpers' `--next-version DIR` returns `1.0` with no exact project/doc-type artefact and highest numeric `MAJOR.MINOR` + one minor otherwise; an explicit version is unchanged; all seven commands resolve via `--next-version "{project_path}"` and the helper path exists in the packaged core plugin. | FR-18 | Test |
| AC-9.1 | The recipe contains exactly seven targets, one per command/doc-type. | FR-19 | Test |
| AC-9.2 | The recipe is described as a suggested order, not a dependency chain; every target (including `ZHOW`) has empty `deps` and there is no `PRIN` target or dependency. | FR-20 | Test |
| AC-10.1 | Each interrogative template has exactly six cell-diagram sections, one per perspective (1–6), each with the pinned ArchiMate include and cell-specific element/relationship/layout tokens; 36 in total across the six templates. | FR-21 | Test |
| AC-10.2 | A Populated cell diagram models only its cell's canonical model; Deferred/TBD cell diagrams carry no model elements, only their disposition. | FR-22 | Test / Inspection |
| AC-10.3 | Each cell diagram uses only its interrogative's primary family, holds at most 12 elements, is identified by interrogative + perspective + canonical cell model, and traces every element to that perspective row and a source. | FR-23 | Inspection |
| AC-10.4 | The umbrella matrix links each Populated cell to its cell-diagram section; Deferred, TBD, and Not started cells show disposition only. | FR-24 | Test / Inspection |
| AC-10.5 | Each Populated cell diagram renders to its own self-contained `.svg` named for interrogative and perspective row, inline PlantUML retained as source of truth. | FR-25 | Test / Inspection |
| AC-11.1 | Reference and SRS name all six reification transformations (Identification, Definition, Representation, Specification, Configuration, Instantiation), cite Zachman (1987), Sowa & Zachman (1992), and Zachman (2008), and state the chronology (1987: 5 × 3, 1992: 5 × 6, Row 6 added later). | FR-26 | Test |

## 7. Non-functional requirements

| ID | Requirement |
|----|-------------|
| NFR-1 | **Self-contained, offline rendering.** Every cell diagram and the umbrella layer map render to standalone image file(s) with no external server and no network dependency; the inline source remains the source of truth. (AC-1.3, AC-10.5, AC-8.1 / Z6) |
| NFR-2 | **Realization discipline.** Realization edges point concrete → abstract; no cell diagram holds more than 12 elements — above 12, split at a natural boundary and cross-link the sibling cell diagram (split-never-drop). (FR-16, FR-23 / Z4) |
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
- **More than 12 elements in one cell diagram:** split at a natural
  boundary, cross-link the sibling cell diagram; do not drop elements to
  fit the ceiling, and do not merge a sibling perspective into the cell
  to make room.
- **Deferred/TBD cell:** the cell-diagram section still appears, with no
  model elements — only the disposition (owner, or skip recorded). An
  empty diagram is a disposition, not a missing section (FR-22).
- **A sibling perspective's element is genuinely relevant:** it stays in
  its own cell diagram; the relationship is recorded in the
  traceability/cross-check tables (FR-21, FR-23), not drawn as a second
  perspective inside this cell.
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
- A single diagram combining all 36 cells (the matrix is a table; the
  umbrella diagram is the layer map; cell diagrams live one-per-cell in
  the interrogative artefacts, FR-21).
- Replacing DATA, BMM, or ARCH artefacts — Zachman cell diagrams
  complement them.
- Mermaid or D2 as the primary rendering (ArchiMate-style cell diagrams only).
- New hooks or converter targets beyond registering the plugin in the
  existing distribution lists.
- Cell-name standardisation beyond ArcKit's canonical catalogue — Zachman
  published illustrative examples, not a single authoritative register.
  Sowa & Zachman (1992) say so explicitly: the Who/When/Why cell names
  "should be considered as suggestive, but not definitive" (§13).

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
    INT -->|six cell diagrams, one per perspective| VIEW[ArchiMate-style cell diagrams]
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

Covers FR-21, FR-22, FR-23, FR-24, FR-25; AC-10.1, AC-10.2, AC-10.3,
AC-10.4, AC-10.5.

```mermaid title="Zachman cell diagrams — one diagram per cell, 36 in total"
flowchart LR
    INT[Interrogative artefact<br/>e.g. ZWHA] --> CD1[Cell diagram<br/>Perspective 1 — Scope]
    INT --> CD2[Cell diagram<br/>Perspective 2 — Business Model]
    INT --> CD3[Cell diagram<br/>Perspective 3 — System Model]
    INT --> CD4[Cell diagram<br/>Perspective 4 — Technology Model]
    INT --> CD5[Cell diagram<br/>Perspective 5 — Detailed Representation]
    INT --> CD6[Cell diagram<br/>Perspective 6 — Functional / Operational]
    CD1 -.->|Populated only: own self-contained .svg| SVG1[cell-1.svg]
    CD2 -.->|Populated only: own self-contained .svg| SVG2[cell-2.svg]
    CD3 -.->|Populated only: own self-contained .svg| SVG3[cell-3.svg]
    CD4 -.->|Populated only: own self-contained .svg| SVG4[cell-4.svg]
    CD5 -.->|Populated only: own self-contained .svg| SVG5[cell-5.svg]
    CD6 -.->|Populated only: own self-contained .svg| SVG6[cell-6.svg]
    UMB[Umbrella ZACH] -->|links Populated cells only| CD1
    UMB -->|links Populated cells only| CD2
    UMB -->|links Populated cells only| CD3
    UMB -->|links Populated cells only| CD4
    UMB -->|links Populated cells only| CD5
    UMB -->|links Populated cells only| CD6
```

## 12. Approval

- [ ] SRS approved by Terry — reply on EYWA-451 (approve, or list changes).
  On approval, the Specify + Plan step advances to `design_review`
  (Chief Engineer). Until then the issue stays in `specify_plan`.
- The Architecture Solution (`docs/sdlc/EYWA-451-design.md`) is drafted
  alongside this SRS so design review can start from a complete plan; it
  does not imply approval — its HLD/LLD decisions are for design review
  to confirm, and any SRS change re-opens the affected FR/AC IDs only.

## 13. Cross-check against official documents

Checked 2027-01-02 against the primary sources (not secondary summaries
alone). This section is the evidence for FR-26 / AC-11.1; the reference
(`plugins/arckit-zachman/references/zachman-reference.md`) carries the
dual row naming into every artefact.

### Sources

| Source | What it fixes |
|--------|---------------|
| Zachman, J. A. (1987). *A Framework for Information Systems Architecture*. IBM Systems Journal 26(3): 276–292. | The original framework: 5 rows × 3 interrogatives (What, How, Where) — 15 cells; a classification, not a method. |
| Sowa, J. F. & Zachman, J. A. (1992). *Extending and Formalizing the Framework for Information Systems Architecture*. IBM Systems Journal 31(3): 590–620. | Extension to 5 rows × 6 interrogatives (30 cells); row audiences (Planner, Owner, Designer, Builder, Subcontractor); Figure 6 and Tables 2–4 give the Who/When/Why cell contents; Rule 1: "The columns have no order." |
| Zachman, J. A. (2008). *The Zachman Framework: The Official Concise Definition* (ZACHMAN-01-2008-001), Zachman International. | The current 6 × 6 form: interrogatives as columns, reification transformations (Identification, Definition, Representation, Specification, Configuration, Instantiation) as rows; "a STRUCTURE whereas a methodology is a PROCESS." |
| Zachman, J. A. (1992). *Enterprise Architecture Planning*. McGraw-Hill. | The 1992 book behind the framework's enterprise-architecture framing (cited in commands for context; the cell checks above use the 1992 journal paper). |

### What checked out

- **Axes.** Six interrogatives × six perspectives, each cell unique,
  columns unordered (1992 Rule 1; 2008 definition) — matches FR-1,
  FR-20, NFR-3. The SRS's column order (What, How, Where, Who, When,
  Why) is a display order only.
- **Taxonomy, not method.** 1987 ("does not include a strategic
  planning methodology"), 1992 (taxonomy), 2008 (structure, not
  process) — matches §1 and NFR-3.
- **Row audiences, rows 1–5.** Planner / Owner / Designer / Builder /
  Subcontractor and the legacy labels Scope, Business Model, System
  Model, Technology Model, Detailed Representation (1992 Table 1 /
  Figure 6) — matches §3 (Row 5 is the Subcontractor; "Implementer" is
  the common gloss, kept in template headings for that reason).
- **What / How / Where, rows 1–5.** Inventory of things / processes /
  locations; semantic → logical → physical → detailed-physical data;
  business → system → technology → program/module function;
  location inventory → distribution → network architecture →
  platform/topology → cabling/placement/addressing (1992 Figure 1 and
  Figure 6) — all faithful glosses.
- **Row 6 exists, but is later.** The sixth row (Functioning
  Enterprise / Instantiation; v3.0 "Enterprise Perspective — Operations
  Instances") postdates 1992. The SRS no longer implies it was there
  from 1987/1992.

### Where ArcKit's catalogue extends the 1992 wording

The 1992 authors warn that the Who/When/Why names are "suggestive, but
not definitive". The following cells are faithful glosses with a
deliberate ArcKit extension, or a gloss where 1992 uses ends–means
language. They are kept as-is (stable FR/AC IDs, templates, and tests
pin them) and marked here as ArcKit's, not Zachman's exact words:

| Cell | 1992 wording (Figure 6 / Tables 2–4) | ArcKit canonical model | Verdict |
|------|----------------------------------------|------------------------|---------|
| 1 × Who | List of organizations/agents important to the business | List of enterprise roles and stakeholders | Extension (roles/stakeholders, not organisations/agents) |
| 3 × Who | Human interface architecture — Role / Deliverable | System actor and access model | Extension (access model added) |
| 4 × Who | Human/technology interface — User / Job | Technology role and provisioning model | Extension (provisioning added) |
| 5 × Who | Security architecture — Identity / Transaction | Detailed staffing / assignment model | Extension (staffing, not identity/security) |
| 3 × When | Processing structure — System event / Processing cycle | System event and state model | Extension (state model added) |
| 4 × When | Control architecture — Execute / Component cycle | Technology scheduling and throughput model | Extension (scheduling/throughput, not control architecture) |
| 5 × When | Timing definition — Interrupt / Machine cycle schedule | Detailed timing, sequencing and test-event model | Extension (test-event added) |
| 1 × Why | Objectives list — Major objectives / Major strategies | List of enterprise goals and constraints | Deviation (strategies → constraints) |
| 3 × Why | Knowledge — Criterion / Option (ends–means) | System requirements and rationale model | Gloss (ends–means made explicit only in intake) |
| 4 × Why | Knowledge in architecture — Condition / Action | Technology standards and rationale model | Extension (standards added) |
| 5 × Why | Knowledge definition — Subcondition / Step | Detailed design-decision rationale (ADR-linked) | Extension (ADR link is ArcKit's) |
| All Row 6 | v3.0 Instantiations (Inventory / Process / Distribution / Responsibility / Timing / Motivation Instantiations) | "As used / as performed / as experienced / as worked / as executed / measures and incentives" | Faithful instantiation glosses; no 1992 source; measures/incentives is ArcKit's addition |

Rows 1–5 × What/How/Where and the remaining Who/When/Why cells
(2 × Who, 1/2 × When, 2 × Why) match the 1992 tables directly.

### Open choice for approval

Terry to confirm: **keep** the ArcKit glosses above as canonical (the
recommendation — they are the terms the templates, commands, and
conformance tests already pin, and the 1992 names were explicitly
suggestive), or **tighten** the Why (and When) rows to the 1992
ends–means / control vocabulary. Tightening re-opens only the affected
canonical-model strings in the six interrogative templates and commands
— no FR/AC IDs change either way.
