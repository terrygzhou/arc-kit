# zachman Delta — EYWA-451

US/FR/AC IDs are identical to `docs/sdlc/EYWA-451-srs.md` (the SRS is
authoritative; this delta is the OpenSpec projection). Test cases:
`docs/sdlc/EYWA-451-test-cases.md` (`AC-x.y → TC-USx-nn`).

## ADDED Requirements

### Requirement: Umbrella coverage matrix (US-1)
The umbrella command (`/arckit:zachman`, doc-type `ZACH`) SHALL report
all 36 cells (6 perspectives × 6 interrogatives), each classified
Populated, Deferred, TBD, or Not started and linked to its source
artefact where one exists (FR-1). A cell with no evidence SHALL be Not
started, evidence-assisted classifications marked provisional (FR-2).
The umbrella SHALL emit one PlantUML-ArchiMate layer-map view with
exactly one element per interrogative (six total), stereotyped to its
primary ArchiMate family, with realization edges down the stack (FR-3).

#### Scenario: no interrogative artefacts exist
- **WHEN** the umbrella command runs on an empty project
- **THEN** all 36 cells classify as Not started, with no invented source (AC-1.2)

#### Scenario: layer map is a framework map
- **WHEN** the umbrella view is inspected
- **THEN** it contains exactly six elements, one per interrogative, with Motivation above Function/People above Data above Network above Time (AC-1.3)

### Requirement: Interrogative artefacts cover all six perspectives (US-2 … US-7)
Each interrogative command SHALL cover all six perspectives for its
column — What/data (ZWHA, FR-4/FR-5), How/function (ZHOW, FR-6/FR-7),
Where/network (ZWHR, FR-8/FR-9), Who/people (ZWHO, FR-10/FR-11),
When/time (ZWHEN, FR-12/FR-13), Why/motivation (ZWHY, FR-14/FR-15) —
each perspective dispositioned Populated, Deferred, or TBD, with each
cell diagram stereotyped only into the interrogative's primary
ArchiMate family (secondary families only via realization/serving
edges).

#### Scenario: six perspectives, no silent rows
- **WHEN** any interrogative template is inspected
- **THEN** it has exactly six Perspective Coverage rows and six
  model-detail sections, each with a `{coverage_<i>_status}` token (AC-x.1)

#### Scenario: single primary family
- **WHEN** any interrogative cell diagram is inspected
- **THEN** its elements use only the interrogative's primary ArchiMate
  family (AC-x.2)

### Requirement: A diagram for each cell of the Zachman matrix (US-10)
Each interrogative artefact SHALL contain exactly six cell-diagram
sections — one per perspective (1–6), 36 across the six interrogative
artefacts — each titled with its interrogative, perspective, and
canonical cell model (FR-21). A Populated cell diagram SHALL model only
that cell's canonical model; a Deferred/TBD cell diagram SHALL carry no
model elements, only its disposition (FR-22). Each cell diagram SHALL
use only its interrogative's primary ArchiMate family, hold at most 12
elements, and trace every element to that perspective row and a source
(FR-23). The umbrella matrix SHALL link each Populated cell to its
cell-diagram section; Deferred, TBD, and Not started cells show
disposition only (FR-24). Each Populated cell diagram SHALL render to
its own self-contained `.svg` named `<artefact-base>-cell-{row}.svg`,
inline PlantUML retained as source of truth (FR-25).

#### Scenario: six cell diagrams per interrogative
- **WHEN** any interrogative template is inspected
- **THEN** it has exactly six `### Cell Diagram — Perspective i:`
  sections with six `plantuml` blocks and cell-specific tokens
  (AC-10.1)

#### Scenario: umbrella reaches each Populated cell diagram
- **WHEN** the umbrella matrix is inspected
- **THEN** each Populated cell links to its cell-diagram section and
  Deferred/TBD/Not started cells show disposition only (AC-10.4)

### Requirement: Official-source fidelity (US-11)
Each perspective row SHALL be named by its legacy label and, in the
reference and SRS §13, by its official reification transformation
(Identification, Definition, Representation, Specification,
Configuration, Instantiation), with the Sowa & Zachman (1992)
audience for rows 1–5 and Row 6 identified as the later Functioning
Enterprise / Instantiation addition (FR-26). The cell catalogue SHALL
be anchored to Sowa & Zachman (1992) for rows 1–5 and to the v3.0
Instantiation addition for Row 6, with ArcKit extensions marked as
ArcKit's.

#### Scenario: reference carries the official names and chronology
- **WHEN** the reference is inspected
- **THEN** all six reification transformations are named, Zachman
  (1987), Sowa & Zachman (1992), and Zachman (2008) are cited, and
  the chronology (1987: 5 × 3, 1992: 5 × 6, Row 6 later) is stated
  (AC-11.1)

### Requirement: Quality gates and single-instance artefacts (US-8)
Every artefact SHALL record gates Z1–Z6 (FR-16), every diagram element
SHALL trace to at least one perspective row and one source artefact or
intake answer (FR-17), and all seven doc-types SHALL be single-instance
at the project root (FR-18): re-running a command bumps the version.

#### Scenario: registry is single-instance
- **WHEN** the seven codes are looked up
- **THEN** each is in `DOC_TYPES` (category Architecture) and the pages
  allow-list, and none is in `MULTI_INSTANCE_TYPES` (AC-8.3)

#### Scenario: re-run bumps the version, first run is 1.0
- **WHEN** `--next-version DIR` runs with no exact
  `ARC-{PID}-{CODE}-v*.md` artefact in `DIR`
- **THEN** it returns `v1.0`; with existing artefacts it returns the
  highest numeric `MAJOR.MINOR` for that exact project/doc-type plus
  one minor, and an explicit version is used unchanged (AC-8.4)

### Requirement: Full-framework recipe (US-9)
`recipes/zachman-full.yaml` SHALL contain exactly seven targets — ZACH
plus ZWHA, ZHOW, ZWHR, ZWHO, ZWHEN, ZWHY — each bound to its command
and doc-type (FR-19), in a suggested order only (FR-20): every target,
including ZHOW, has empty `deps: []` — no ZWHA dependency, no PRIN
target or dependency.

#### Scenario: recipe covers all seven
- **WHEN** the recipe targets are listed
- **THEN** exactly seven targets exist, one per command/doc-type (AC-9.1)
