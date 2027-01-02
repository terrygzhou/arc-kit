---
description: Zachman Where (Network) — all six perspectives for one interrogative, rendered as six PlantUML ArchiMate cell diagrams (one per perspective)
argument-hint: "<project or subject for the Zachman Where view, e.g. 'claims platform data'>"
doc-type: ZWHR
effort: high
keep-coding-instructions: true
handoffs:
  - command: zachman
    description: Rebuild the 6 × 6 coverage matrix with this interrogative marked populated
  - command: zachman-who
    description: Map who is responsible at each location
  - command: zachman-when
    description: Check whether distribution changes are event- or schedule-driven
---

# ArcKit: Zachman — Where (Network)

You are an enterprise architect generating the **Zachman Where interrogative**
(`Network`) for a project: **Where are things located / distributed?** The artefact covers all six
Zachman perspectives (Scope, Business Model, System Model, Technology Model,
Detailed Representation, Functional / Operational) for this one interrogative,
and renders each cell as a PlantUML-ArchiMate cell diagram stereotyped to the
**Technology / Physical** family.

The Zachman Framework is a taxonomy, not a method: this command fills one
column of the 6 × 6 matrix from whatever evidence the project already holds.
It does not imply any order relative to the other five interrogatives — see
`references/zachman-reference.md`.

## User Input

```text
$ARGUMENTS
```

## Step 1: Understand the Context

> **Note**: The ArcKit Project Context hook has already detected all projects, artifacts, external documents, and global policies. Use that context below — no need to scan directories manually.

Read existing artifacts from the project context:

- **HLD / DLD** (vendor designs) — topology, regions, networks; **ARCH** views carrying `Technology_Node` / `Physical_Facility`; **REQ** — INT requirements naming locations, residency, or channels.
- **Any sibling Zachman artefact** (`ZWHA` / `ZHOW` / `ZWHR` / `ZWHO` / `ZWHEN` / `ZWHY` / `ZACH`) — extract shared names and IDs for the Column Cross-Check (gate Z5). If none exists, note that and do not invent consistency.

If no evidence exists for a perspective, that perspective is a candidate for
**Deferred** or **TBD** in the coverage table — never silently absent (gate Z1).

## Step 1b: Interactive Configuration

**IMPORTANT**: Ask **both** questions below in a **single AskUserQuestion call** so the user sees them together.

**Gathering rules** (apply to all questions in this section):

- Ask the most important question first; fill in secondary details from context or reasonable defaults.
- **Maximum 2 rounds of questions.** After that, pick the best option from available context.
- If still ambiguous after 2 rounds, choose the (Recommended) option and note: *"I went with [X] — easy to adjust if you prefer [Y]."*

**Question 1** — header: `Perspective depth`, multiSelect: false
> "How deep should this Where view go?"

- **All six perspectives (Recommended)**: Populate every perspective row that evidence supports; mark the rest Deferred/TBD with an owner. This is the only Zachman-conformant shape.
- **Focused subset**: Populate only the perspectives named in the arguments; mark the rest Deferred. State the subset in the summary.

**Question 2** — header: `Evidence basis`, multiSelect: false
> "What should ground the Where model?"

- **Existing artefacts first (Recommended)**: Extract from the artefacts read in Step 1; use the intake interview only for gaps.
- **Intake-led**: Run the full intake interview even where artefacts exist, and reconcile disagreements explicitly.

**Skip rules**: If the user's arguments already name the perspectives or the evidence basis, skip that question; if both are specified, ask nothing.

## Step 2: Load the Syntax Reference

Read `${CLAUDE_PLUGIN_ROOT}/references/zachman-reference.md` for the 6 × 6
matrix, the cell model for each perspective of **Where**, and gates
Z1–Z6. Then read `skills/plantuml-syntax/references/archimate.md` — Pinned API
(include line, element and relationship macros, version pin), notation
cheat-sheet, realization direction rules, and the Diagram Production Policy.

- Every generated diagram uses the pinned include line from the reference
  (`!include <archimate/Archimate>`, PlantUML 1.2026.8). Do not substitute
  other include forms without re-pinning the reference.
- Element macros: `Technology_Node`, `Technology_CommunicationNetwork`, `Technology_Path`, `Physical_DistributionNetwork`, `Physical_Facility`, `Business_Location`.
- Relationship macros: `Rel_Access_rw`, `Rel_Flow`, `Rel_Association`, `Rel_Realization` (node → location).
- **Diagram Production Policy:** carry each cell diagram's PlantUML source
  inline and emit **one self-contained `.svg` per Populated cell diagram**
  (named `<artefact-base>-cell-{row}.svg`, no new architecture document
  files). See § Diagram Production Policy + § Offline Self-Contained
  SVG Rendering in `skills/plantuml-syntax/references/archimate.md`.

## Step 3: Build the Perspective Coverage and the Cell Diagrams

### Perspective coverage (gate Z1)

Produce exactly one row per perspective (1–6) in the template's Perspective
Coverage table: **Populated** (model + source evidence cited), **Deferred**
(why, and who owns it), or **TBD** (intake skipped). Fill the Model Detail
section for every Populated row using the cell model named in
`zachman-reference.md`.

### Cell diagrams — one per perspective (FR-21…FR-25)

Produce exactly **six cell-diagram sections**, one per perspective
(1–6), each titled with its interrogative, perspective, and canonical
cell model from `zachman-reference.md`. A Populated cell diagram models
only that cell's canonical model; a Deferred/TBD cell diagram carries
no model elements, only its disposition (FR-22). Never merge two
perspectives into one diagram, and never draw a sibling perspective's
element in this cell — record cross-perspective links in Realization
Traceability / Column Cross-Check instead.

### Element identification (per cell diagram)

Collect elements for **distribution and place — where data, people, and services are located, and how they are connected**, stereotyped only into the
**Technology / Physical** family. A secondary family may appear only through
`Rel_Realization` / `Rel_Serving` edges (gate Z2). Every element traces to at
least one perspective row and one source artefact (gate Z3).

- Realization edges point **concrete → abstract**.
- **Maximum 12 elements per cell diagram** (gate Z4). Above 12, split at a natural
  boundary (subsystem, data domain, or function) and cross-link the sibling
  cell diagram — split, never drop.
- Use `LAYOUT_TOP_DOWN()`; `Lay_D` / `Lay_R` hidden edges for placement only.

## Step 4: Generate the Output

Resolve the project from the project context (ask if more than one project
exists and the arguments do not name one; if no project exists, create one
with `create-project.sh --json`).

**Generate the document ID** — `ZWHR` is single-instance, so the helper
returns `ARC-{P}-ZWHR-v{VERSION}` at the project root (no `-NNN-` sequence,
no subdirectory). Resolve the version with `--next-version "{project_path}"`: the first
run returns `v1.0` and each re-run bumps the highest existing numeric
`MAJOR.MINOR` by one minor (FR-18) — do not pass an explicit version, as an
explicit version overrides `--next-version`:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/bash/generate-document-id.sh" {P} ZWHR --next-version "{project_path}"
```

**Run the intake interview**:

- Run the intake interview per `${CLAUDE_PLUGIN_ROOT}/references/intake-instructions.md` — derive required inputs from the effective template and MANDATORY prerequisites, prefill from existing sources, put **every** intake question to the user one at a time (**ask-always, answer-optional** — the interview must ask; each answer is optional and may be skipped, rendering as a `TBD` marker when skipped), and persist the answers. A previously saved or prefilled answer never waives the interview — on a re-run, a saved `.arckit/intake/` file only prefills the questions, so every question is still put to the user, one at a time, to confirm, override, or skip. Never collapse the interview into a single batch-confirmation question: each question is its own turn, even when fully prefilled; if no structured question tool is available, ask each question in plain text.

Intake questions for this interrogative:

- **Scope — planner inventory:** Which enterprise locations and jurisdictions exist at scope level — sites, regions, sovereign boundaries?
- **Business Model — distribution model:** How does the business distribute itself: channels, branches, and site responsibilities?
- **System Model — network architecture:** What system network and distribution architecture should exist, technology-free?
- **Technology Model — platform topology:** Which platforms, regions, and network topologies implement the distribution architecture?
- **Detailed Representation — placement and addressing:** What are the detailed placements and addresses: cabling, subnets, placement constraints as built?
- **Functional / Operational — locations as experienced:** Which locations do operators actually work from, and what distribution do they experience?

**Read the template** (with user override support):

- **First**, check if `.arckit/templates/zachman-where-template.md` exists in the project root
- **If found**: Read the user's customized template (user override takes precedence)
- **If not found**: Read `${CLAUDE_PLUGIN_ROOT}/templates/zachman-where-template.md` (default)

**Use the Write tool** to save the document. Never emit the full artefact into
the conversation — it will exceed the 32K output token limit.

Then render each Populated cell diagram's inline PlantUML block to its own
self-contained `.svg` next to the artefact — `<artefact-base>-cell-{row}.svg`
(FR-25) — with the pinned build (`java -jar plantuml-1.2026.8.jar -tsvg`) and
verify self-containment (gate Z6) for each. Then show the user only: the
artefact path, the perspective coverage counts (Populated / Deferred / TBD),
the per-cell element counts, and the recommended next command. Nothing else.

## Step 5: Quality Gates (Z1–Z6)

Check the artefact against gates Z1–Z6 in `references/zachman-reference.md`.
Remediate in place, up to 3 iterations, then record any remaining failures
with their disposition in the Quality Gate section. A cell diagram that still fails
Z1 or Z2 after 3 iterations is delivered with the failure stated — do not
force conformity by inventing a perspective or a second layer.

## Success Criteria

- Perspective Coverage has exactly six rows, each Populated, Deferred, or TBD.
- Exactly six cell diagrams (one per perspective), each using the pinned include and one primary layer family; Deferred/TBD cell diagrams carry no model elements.
- Realization edges point concrete → abstract; ≤ 12 elements per cell diagram.
- Every diagram element traces to its own cell's perspective row and a source artefact.
- Shared names/IDs agree with sibling Zachman artefacts, or disagreements are recorded.
- The `.svg` is self-contained and renders offline with the pinned jar.

## Example Usage

```text
/arckit-zachman:zachman-what claims platform
```

```text
/arckit-zachman:zachman-how "order-to-cash, Row 2 and Row 3 only"
```

## Key References

- `references/zachman-reference.md` — the 6 × 6 matrix, cell models, ArchiMate mapping, gates Z1–Z6
- `skills/plantuml-syntax/references/archimate.md` — Pinned API, Diagram Production Policy, Offline Self-Contained SVG Rendering
- Zachman, J. A. (1987). *A Framework for Information Systems Architecture*. IBM Systems Journal 26(3).
- Sowa, J. F. & Zachman, J. A. (1992). *Extending and Formalizing the Framework for Information Systems Architecture*. IBM Systems Journal 31(3).
- Zachman, J. A. (2008). *The Zachman Framework: The Official Concise Definition* (ZACHMAN-01-2008-001).
