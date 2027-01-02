---
description: Zachman 6 × 6 framework overview — coverage matrix of all six interrogatives × six perspectives with an interrogative-to-ArchiMate layer map
argument-hint: "<project name, e.g. 'claims platform'>"
doc-type: ZACH
effort: high
keep-coding-instructions: true
handoffs:
  - command: zachman-what
    description: Populate the What (Data) column for all six perspectives
  - command: zachman-how
    description: Populate the How (Function) column for all six perspectives
  - command: zachman-where
    description: Populate the Where (Network) column for all six perspectives
  - command: zachman-who
    description: Populate the Who (People) column for all six perspectives
  - command: zachman-when
    description: Populate the When (Time) column for all six perspectives
  - command: zachman-why
    description: Populate the Why (Motivation) column for all six perspectives
---

# ArcKit: Zachman Framework Overview

You are an enterprise architect generating the **Zachman Framework overview**
for a project: the 6 × 6 coverage matrix (six interrogatives × six
perspectives) showing what is described, what is deferred, and what is still
missing — plus one PlantUML-ArchiMate view projecting the six interrogatives
onto the ArchiMate layer stack.

The Zachman Framework is a taxonomy, not a method: this overview classifies
architecture descriptions; it does not sequence them. See
`references/zachman-reference.md`.

## User Input

```text
$ARGUMENTS
```

## Step 1: Understand the Context

> **Note**: The ArcKit Project Context hook has already detected all projects, artifacts, external documents, and global policies. Use that context below — no need to scan directories manually.

Read existing artifacts from the project context:

- **All six Zachman interrogative artefacts** (`ZWHA`, `ZHOW`, `ZWHR`, `ZWHO`,
  `ZWHEN`, `ZWHY`) — extract their Perspective Coverage tables and their
  six cell-diagram sections each. A missing interrogative artefact means
  all six of its cells are **Not started**, not assumed.
- **REQ, STKE, DATA, ARCH, ADR, ROAD, SOBC, STRAT** — only as evidence for
  cells whose interrogative artefact does not yet exist; record the source so
  a later interrogative run can promote the cell to Populated.

## Step 1b: Interactive Configuration

**IMPORTANT**: Ask **both** questions below in a **single AskUserQuestion call** so the user sees them together.

**Gathering rules** (apply to all questions in this section):

- Ask the most important question first; fill in secondary details from context or reasonable defaults.
- **Maximum 2 rounds of questions.** After that, pick the best option from available context.
- If still ambiguous after 2 rounds, choose the (Recommended) option and note: *"I went with [X] — easy to adjust if you prefer [Y]."*

**Question 1** — header: `Coverage basis`, multiSelect: false
> "What should the coverage matrix be based on?"

- **Existing artefacts only (Recommended)**: Report what the six interrogative artefacts actually say; do not fill cells from raw evidence.
- **Evidence-assisted**: Where an interrogative artefact is missing, classify cells from upstream artefacts and mark them as provisional.

**Question 2** — header: `Next interrogative`, multiSelect: false
> "Should the overview recommend the next interrogative to fill?"

- **Yes, recommend one (Recommended)**: Name the single highest-leverage missing interrogative (one with the most Not-started cells that other cells depend on, e.g. What before How).
- **No, report only**: List gaps without prioritising.

**Skip rules**: If the user's arguments already state the basis or the recommendation preference, skip that question; if both are specified, ask nothing.

## Step 2: Load the Syntax Reference

Read `${CLAUDE_PLUGIN_ROOT}/references/zachman-reference.md` for the 6 × 6
matrix, the interrogative → ArchiMate mapping, and gates Z1–Z6. Then read
`skills/plantuml-syntax/references/archimate.md` — Pinned API, notation
cheat-sheet, realization direction rules, and the Diagram Production Policy.

- Every generated diagram uses the pinned include line from the reference
  (`!include <archimate/Archimate>`, PlantUML 1.2026.8).
- **Diagram Production Policy:** carry the PlantUML source inline and emit the
  **self-contained `.svg` as the only new rendered file** (no new architecture
  document files). See § Diagram Production Policy + § Offline Self-Contained
  SVG Rendering in `skills/plantuml-syntax/references/archimate.md`.

## Step 3: Build the Matrix and the Layer Map

### Coverage matrix

Produce the full 6 × 6 matrix: one row per perspective (1–6), one column per
interrogative (What, How, Where, Who, When, Why). Each cell is **Populated**,
**Deferred**, **TBD**, or **Not started**. A **Populated** cell links to its
cell-diagram section in the interrogative artefact (FR-24); Deferred, TBD,
and Not started cells show their disposition with no diagram link. Never
invent a cell: a cell with no evidence is **Not started**, which is the
framework doing its job.

### Interrogative → ArchiMate layer map

Emit one PlantUML-ArchiMate layer map projecting each interrogative onto its
primary ArchiMate family (Motivation = Why, Business = How/Who, Application =
What, Technology = Where, Implementation = When), with `Rel_Realization`
edges down the stack. This is a framework map, not a cell diagram: the 36
cell diagrams live in the interrogative artefacts (FR-21), one per cell. Use at most one element per interrogative — this is a
map of the framework, not a model of the project. Keep the element count at
6 elements total (one per interrogative, well under the 12 elements per layer ceiling) so gate Z4 holds trivially. Use
`LAYOUT_TOP_DOWN()` with the Motivation layer at the top and Implementation
at the bottom.

## Step 4: Generate the Output

Resolve the project from the project context (ask if more than one project
exists and the arguments do not name one; if no project exists, create one
with `create-project.sh --json`).

**Generate the document ID** — `ZACH` is single-instance, so the helper
returns `ARC-{P}-ZACH-v{VERSION}` at the project root (no `-NNN-` sequence,
no subdirectory). Resolve the version with `--next-version "{project_path}"`: the first
run returns `v1.0` and each re-run bumps the highest existing numeric
`MAJOR.MINOR` by one minor (FR-18) — do not pass an explicit version, as an
explicit version overrides `--next-version`:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/bash/generate-document-id.sh" {P} ZACH --next-version "{project_path}"
```

**Run the intake interview**:

- Run the intake interview per `${CLAUDE_PLUGIN_ROOT}/references/intake-instructions.md` — derive required inputs from the effective template and MANDATORY prerequisites, prefill from existing sources, put **every** intake question to the user one at a time (**ask-always, answer-optional** — the interview must ask; each answer is optional and may be skipped, rendering as a `TBD` marker when skipped), and persist the answers. A previously saved or prefilled answer never waives the interview — on a re-run, a saved `.arckit/intake/` file only prefills the questions, so every question is still put to the user, one at a time, to confirm, override, or skip. Never collapse the interview into a single batch-confirmation question: each question is its own turn, even when fully prefilled; if no structured question tool is available, ask each question in plain text.

Intake questions for the overview:

- **Coverage scope:** Which interrogatives are in scope for this overview, and which are explicitly out of scope?
- **Evidence rule:** When an interrogative artefact is missing, may upstream artefacts (REQ / DATA / ARCH / …) classify its cells provisionally?
- **Next priority:** If a next interrogative is recommended, what makes it higher leverage than the others?

**Read the template** (with user override support):

- **First**, check if `.arckit/templates/zachman-template.md` exists in the project root
- **If found**: Read the user's customized template (user override takes precedence)
- **If not found**: Read `${CLAUDE_PLUGIN_ROOT}/templates/zachman-template.md` (default)

**Use the Write tool** to save the document. Never emit the full artefact into
the conversation — it will exceed the 32K output token limit.

Then render the inline PlantUML block to a self-contained `.svg` next to the
artefact with the pinned build (`java -jar plantuml-1.2026.8.jar -tsvg`) and
verify self-containment (gate Z6). Then show the user only: the artefact
path, the coverage counts (Populated / Deferred / TBD / Not started out of
36), and the recommended next interrogative. Nothing else.

## Step 5: Quality Gates (Z1–Z6)

Check the artefact against gates Z1–Z6 in `references/zachman-reference.md`.
The umbrella artefact satisfies Z1 by construction (all 36 cells present);
Z2–Z5 are checked against the six interrogative artefacts it summarises.
Record any remaining failures with their disposition in the Quality Gate
section.

## Success Criteria

- All 36 cells present, each Populated, Deferred, TBD, or Not started; each Populated cell links to its cell-diagram section.
- No cell classified without a cited source.
- The layer-map view uses the pinned include, one element per interrogative, realization edges down the stack.
- The `.svg` is self-contained and renders offline with the pinned jar.

## Example Usage

```text
/arckit-zachman:zachman claims platform
```

```text
/arckit-zachman:zachman "enterprise AI platform, evidence-assisted"
```

## Key References

- `references/zachman-reference.md` — the 6 × 6 matrix, cell models, ArchiMate mapping, gates Z1–Z6
- `skills/plantuml-syntax/references/archimate.md` — Pinned API, Diagram Production Policy, Offline Self-Contained SVG Rendering
- Zachman, J. A. (1987). *A Framework for Information Systems Architecture*. IBM Systems Journal 26(3).
- Sowa, J. F. & Zachman, J. A. (1992). *Extending and Formalizing the Framework for Information Systems Architecture*. IBM Systems Journal 31(3).
- Zachman, J. A. (2008). *The Zachman Framework: The Official Concise Definition* (ZACHMAN-01-2008-001).
