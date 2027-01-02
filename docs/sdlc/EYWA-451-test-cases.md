# EYWA-451 — Zachman Framework: Test Cases

- **Spec:** `docs/sdlc/EYWA-451-srs.md` (US / FR / AC IDs)
- **Design:** `docs/sdlc/EYWA-451-design.md`
- **Status:** Verified at the `verify` step (T-5), 2027-01-02, on the
  merged build tip `c2e66c44` (QA branch merge `f7649e0b`): all 29 TCs
  Pass — `tests/plugin/test_zachman_conformance.py` 90 passed, combined
  guard set (Zachman + ArchiMate + Codex + `test_commands_structure.py`)
  847 passed / 2 pre-existing `principles-compliance` failures / 235
  skipped, plus live PlantUML 1.2026.8 re-renders (fixture byte-identical;
  filled What × Perspective 3 cell diagram). Statuses below are from that
  verify run. US-10 (FR-21…FR-25) was added 2027-01-02 per
  Terry's "diagraming requirement for each cell" comment; US-11
  (FR-26, AC-11.1) was added 2027-01-02 per Terry's "cross check and
  research zachman framework official documents" comment. Their TCs are
  static, so they Pass in this run, while the runtime rendering (T-6)
  remains to be confirmed live.
- **Traceability:** `US-x → FR-x (US-x) → AC-x.y → TC-USx-nn`. One TC per
  SRS acceptance scenario, plus edge-case TCs.

## TC-US1-01: Umbrella matrix has all 36 cells

**User story:** US-1

**Traces to:** FR-1 (US-1), AC-1.1

**Type:** unit

**Priority:** Must

**Preconditions:** `plugins/arckit-zachman/templates/zachman-template.md` exists on the branch.

**Steps (Given / When / Then):**

1. Given the umbrella template
2. When its `{cell_<row>_<interrogative>}` tokens are extracted
3. Then exactly 36 tokens exist, covering rows 1–6 and all six interrogatives, and the template names all six perspectives and all six interrogatives

**Expected result:** 36 cell tokens; row set `{1,2,3,4,5,6}`; column set `{what,how,where,who,when,why}`.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_umbrella_template_has_36_cell_matrix`

**Status:** Pass

---

## TC-US1-02: Missing interrogative means Not started, not invented

**User story:** US-1

**Traces to:** FR-2 (US-1), AC-1.2

**Type:** e2e

**Priority:** Must

**Preconditions:** A project with no interrogative artefacts; the umbrella command is run with the "existing artefacts only" basis.

**Steps (Given / When / Then):**

1. Given no `ZWHA`/`ZHOW`/`ZWHR`/`ZWHO`/`ZWHEN`/`ZWHY` artefact exists
2. When the umbrella command classifies the cells
3. Then all 36 cells are Not started and none carries a source link

**Expected result:** Coverage counts read 0 Populated / 0 Deferred / 0 TBD / 36 Not started; no cell is assumed from unrelated evidence.

**Evidence:** `plugins/arckit-zachman/commands/zachman.md` Step 1 (missing
interrogative artefact → all six of its cells **Not started**, not assumed;
"Existing artefacts only" basis) + Step 3 (never invent a cell; no evidence
→ **Not started**) and `templates/zachman-template.md` coverage-counts
rule — verified by inspection at the verify step (the command is
LLM-driven, so no pytest covers runtime classification).

**Status:** Pass (inspection)

---

## TC-US1-03: Layer map has one element per interrogative, stacked

**User story:** US-1

**Traces to:** FR-3 (US-1), AC-1.3

**Type:** contract

**Priority:** Must

**Preconditions:** The rendered fixture `tests/fixtures/archimate/zachman/zachman-layer-map.{puml,svg}` exists.

**Steps (Given / When / Then):**

1. Given the fixture `.puml`
2. When it is inspected
3. Then it carries the pinned `!include <archimate/Archimate>`, `LAYOUT_TOP_DOWN()`, exactly one element per interrogative (Motivation_Goal, Business_Process, Business_Actor, Application_DataObject, Technology_Node, Implementation_Event), and `Rel_Realization`/`Rel_Triggering` edges

**Expected result:** Six elements, one per interrogative, no extra elements; the committed `.svg` contains all six labels, only W3C URLs, and Motivation above Function above Data above Network above Time.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_fixture_puml_one_element_per_interrogative`, `test_fixture_svg_self_contained_and_stacked`

**Status:** Pass

---

## TC-US2-01: What artefact has six perspective rows and six detail sections

**User story:** US-2

**Traces to:** FR-4 (US-2), AC-2.1

**Type:** unit

**Priority:** Must

**Preconditions:** `plugins/arckit-zachman/templates/zachman-what-template.md` exists.

**Steps (Given / When / Then):**

1. Given the What template
2. When its Perspective Coverage rows and model-detail sections are counted
3. Then there are exactly six coverage rows and six `### Perspective i — …` sections (Scope through Functional / Operational), each with a `{coverage_<i>_status}` token

**Expected result:** Exactly 6 rows, exactly 6 detail sections, one status token per perspective.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_interrogative_template_has_six_perspectives[zachman-what]`

**Status:** Pass

---

## TC-US2-02: What view uses only the data primary family

**User story:** US-2

**Traces to:** FR-5 (US-2), AC-2.2

**Type:** inspection

**Priority:** Must

**Preconditions:** `references/zachman-reference.md` mapping table and `commands/zachman-what.md` macro list are readable.

**Steps (Given / When / Then):**

1. Given the What command and reference
2. When their element/relationship macros are compared
3. Then the primary family is Application/Business data (`Application_DataObject`, `Business_Object`) and secondary families enter only via `Rel_Realization` / `Rel_Serving`

**Expected result:** No element is stereotyped into a second co-equal family.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_reference_covers_full_matrix` (asserts `Application_DataObject`); manual read of `commands/zachman-what.md` macro list.

**Status:** Pass

---

## TC-US3-01: How artefact has six perspective rows and six detail sections

**User story:** US-3

**Traces to:** FR-6 (US-3), AC-3.1

**Type:** unit

**Priority:** Must

**Preconditions:** `plugins/arckit-zachman/templates/zachman-how-template.md` exists.

**Steps (Given / When / Then):**

1. Given the How template
2. When its Perspective Coverage rows and model-detail sections are counted
3. Then there are exactly six coverage rows and six `### Perspective i — …` sections, each with a `{coverage_<i>_status}` token

**Expected result:** Exactly 6 rows, exactly 6 detail sections.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_interrogative_template_has_six_perspectives[zachman-how]`

**Status:** Pass

---

## TC-US3-02: How view uses only the behaviour primary family

**User story:** US-3

**Traces to:** FR-7 (US-3), AC-3.2

**Type:** inspection

**Priority:** Must

**Preconditions:** `references/zachman-reference.md` mapping table and `commands/zachman-how.md` macro list are readable.

**Steps (Given / When / Then):**

1. Given the How command and reference
2. When their macros are compared
3. Then the primary family is Business/Application behaviour (`Business_Process`, `Business_Function`, `Application_Process`) with realization edges from application to business

**Expected result:** No element is stereotyped outside the behaviour family except as a realization target.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_reference_covers_full_matrix` (asserts `Business_Process`).

**Status:** Pass

---

## TC-US4-01: Where artefact has six perspective rows and six detail sections

**User story:** US-4

**Traces to:** FR-8 (US-4), AC-4.1

**Type:** unit

**Priority:** Must

**Preconditions:** `plugins/arckit-zachman/templates/zachman-where-template.md` exists.

**Steps (Given / When / Then):**

1. Given the Where template
2. When its Perspective Coverage rows and model-detail sections are counted
3. Then there are exactly six coverage rows and six `### Perspective i — …` sections, each with a `{coverage_<i>_status}` token

**Expected result:** Exactly 6 rows, exactly 6 detail sections.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_interrogative_template_has_six_perspectives[zachman-where]`

**Status:** Pass

---

## TC-US4-02: Where view uses only the Technology/Physical family

**User story:** US-4

**Traces to:** FR-9 (US-4), AC-4.2

**Type:** inspection

**Priority:** Must

**Preconditions:** `references/zachman-reference.md` mapping table and `commands/zachman-where.md` macro list are readable.

**Steps (Given / When / Then):**

1. Given the Where command and reference
2. When their macros are compared
3. Then the primary family is Technology/Physical (`Technology_Node`, `Technology_CommunicationNetwork`, `Physical_Facility`) with realization edges from node to location

**Expected result:** No element is stereotyped outside the Technology/Physical family except as a realization target.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_reference_covers_full_matrix` (asserts `Technology_Node`).

**Status:** Pass

---

## TC-US5-01: Who artefact has six perspective rows and six detail sections

**User story:** US-5

**Traces to:** FR-10 (US-5), AC-5.1

**Type:** unit

**Priority:** Must

**Preconditions:** `plugins/arckit-zachman/templates/zachman-who-template.md` exists.

**Steps (Given / When / Then):**

1. Given the Who template
2. When its Perspective Coverage rows and model-detail sections are counted
3. Then there are exactly six coverage rows and six `### Perspective i — …` sections, each with a `{coverage_<i>_status}` token

**Expected result:** Exactly 6 rows, exactly 6 detail sections.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_interrogative_template_has_six_perspectives[zachman-who]`

**Status:** Pass

---

## TC-US5-02: Who view uses only the organisation/Motivation family

**User story:** US-5

**Traces to:** FR-11 (US-5), AC-5.2

**Type:** inspection

**Priority:** Must

**Preconditions:** `references/zachman-reference.md` mapping table and `commands/zachman-who.md` macro list are readable.

**Steps (Given / When / Then):**

1. Given the Who command and reference
2. When their macros are compared
3. Then the primary family is Business organisation/Motivation (`Business_Actor`, `Business_Role`, `Motivation_Stakeholder`) with assignment edges from role to process/actor

**Expected result:** No element is stereotyped outside the organisation/Motivation family except as an assignment target.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_reference_covers_full_matrix` (asserts `Business_Role`); fixture asserts `Business_Actor`.

**Status:** Pass

---

## TC-US6-01: When artefact has six perspective rows and six detail sections

**User story:** US-6

**Traces to:** FR-12 (US-6), AC-6.1

**Type:** unit

**Priority:** Must

**Preconditions:** `plugins/arckit-zachman/templates/zachman-when-template.md` exists.

**Steps (Given / When / Then):**

1. Given the When template
2. When its Perspective Coverage rows and model-detail sections are counted
3. Then there are exactly six coverage rows and six `### Perspective i — …` sections, each with a `{coverage_<i>_status}` token

**Expected result:** Exactly 6 rows, exactly 6 detail sections.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_interrogative_template_has_six_perspectives[zachman-when]`

**Status:** Pass

---

## TC-US6-02: When view uses only the Implementation/events family

**User story:** US-6

**Traces to:** FR-13 (US-6), AC-6.2

**Type:** inspection

**Priority:** Must

**Preconditions:** `references/zachman-reference.md` mapping table and `commands/zachman-when.md` macro list are readable.

**Steps (Given / When / Then):**

1. Given the When command and reference
2. When their macros are compared
3. Then the primary family is Implementation/events (`Implementation_Event`, `Implementation_Plateau`, `Business_Event`) and sequencing uses `Rel_Triggering`, not a timeline swimlane

**Expected result:** No element is stereotyped outside the Implementation/events family; no Gantt-style rendering.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_reference_covers_full_matrix` (asserts `Implementation_Event`); fixture asserts `Implementation_Event` + `Rel_Triggering`.

**Status:** Pass

---

## TC-US7-01: Why artefact has six perspective rows and six detail sections

**User story:** US-7

**Traces to:** FR-14 (US-7), AC-7.1

**Type:** unit

**Priority:** Must

**Preconditions:** `plugins/arckit-zachman/templates/zachman-why-template.md` exists.

**Steps (Given / When / Then):**

1. Given the Why template
2. When its Perspective Coverage rows and model-detail sections are counted
3. Then there are exactly six coverage rows and six `### Perspective i — …` sections, each with a `{coverage_<i>_status}` token

**Expected result:** Exactly 6 rows, exactly 6 detail sections.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_interrogative_template_has_six_perspectives[zachman-why]`

**Status:** Pass

---

## TC-US7-02: Why view uses only the Motivation/Strategy family

**User story:** US-7

**Traces to:** FR-15 (US-7), AC-7.2

**Type:** inspection

**Priority:** Must

**Preconditions:** `references/zachman-reference.md` mapping table and `commands/zachman-why.md` macro list are readable.

**Steps (Given / When / Then):**

1. Given the Why command and reference
2. When their macros are compared
3. Then the primary family is Motivation/Strategy (`Motivation_Driver`, `Motivation_Goal`, `Motivation_Constraint`, `Strategy_Capability`) and drivers influence goals through `Rel_Influence`

**Expected result:** No element is stereotyped outside the Motivation/Strategy family; goals are connected to drivers, not listed in isolation.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_reference_covers_full_matrix` (asserts `Motivation_Goal`); manual read of `commands/zachman-why.md` macro list.

**Status:** Pass

---

## TC-US8-01: Every artefact records gates Z1–Z6

**User story:** US-8

**Traces to:** FR-16 (US-8), AC-8.1

**Type:** unit

**Priority:** Must

**Preconditions:** All seven templates and `references/zachman-reference.md` exist.

**Steps (Given / When / Then):**

1. Given any of the seven templates
2. When its Quality Gate table is inspected
3. Then it contains rows for Z1, Z2, Z3, Z4, Z5, and Z6, and the reference defines all six gates

**Expected result:** 7 templates × 6 gates + 6 gate definitions in the reference.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_template_shell` (×7), `test_reference_covers_full_matrix`

**Status:** Pass

---

## TC-US8-02: Coverage rows force a disposition per perspective

**User story:** US-8

**Traces to:** FR-17 (US-8), AC-8.2

**Type:** unit

**Priority:** Must

**Preconditions:** An interrogative template exists.

**Steps (Given / When / Then):**

1. Given an interrogative template
2. When its coverage rows are inspected
3. Then each of the six rows carries a `{coverage_<i>_status}` token, so generation cannot leave a perspective silently absent

**Expected result:** Six status tokens, one per perspective row.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_interrogative_template_has_six_perspectives` (×6)

**Status:** Pass

---

## TC-US8-03: All seven doc-types are single-instance

**User story:** US-8

**Traces to:** FR-18 (US-8), AC-8.3

**Type:** unit

**Priority:** Must

**Preconditions:** `plugins/arckit-claude/config/doc-types.mjs` and `plugins/arckit-claude/commands/pages.md` are readable.

**Steps (Given / When / Then):**

1. Given the doc-type registry
2. When the seven Zachman codes are looked up
3. Then each is present in `DOC_TYPES` with category `Architecture`, absent from `MULTI_INSTANCE_TYPES`, and present in the `/arckit:pages` allow-list

**Expected result:** 7 codes registered, 0 multi-instance, 7 pages rows; `python3 scripts/check-doc-type-registry.py` and `python3 scripts/check-multi-instance-parity.py` both pass.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_all_codes_registered_in_doc_types`, `test_no_code_is_multi_instance`, `test_all_codes_in_pages_allow_list`; registry scripts run 2027-01-02.

**Status:** Pass

---

## TC-US8-04: More than 12 elements in a layer splits, never drops

**User story:** US-8

**Traces to:** FR-16 (US-8), AC-8.1

**Type:** inspection

**Priority:** Should

**Preconditions:** Any interrogative command and the reference gate table are readable.

**Steps (Given / When / Then):**

1. Given a generated view whose layer would hold more than 12 elements
2. When gate Z4 is applied
3. Then the cell diagram is split at a natural boundary and the sibling cell diagram is cross-linked, with no element dropped

**Expected result:** Z4 wording ("≤ 12 elements per cell diagram" in interrogative commands, "≤ 12 elements per layer" in the umbrella, "split-never-drop") appears in every command and in the reference.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_command_intake_and_svg_clauses` (asserts the per-cell/per-layer ceiling in all 7 commands); reference gate Z4.

**Status:** Pass

---

## TC-US8-05: --next-version resolves 1.0 first, then bumps the minor

**User story:** US-8

**Traces to:** FR-18 (US-8), AC-8.4

**Type:** unit

**Priority:** Must

**Preconditions:** All four helper copies exist: `scripts/bash/generate-document-id.sh`, `plugins/arckit-claude/scripts/bash/generate-document-id.sh`, `scripts/python/generate-document-id.py`, `plugins/arckit-claude/scripts/python/generate-document-id.py`.

**Steps (Given / When / Then):**

1. Given an empty directory, when `--next-version DIR` is run for `001 ZWHA` (Bash and Python, all copies), then the result is `ARC-001-ZWHA-v1.0`
2. Given `ARC-001-ZWHA-v1.0.md` in `DIR`, when `--next-version DIR` runs again, then the result is `ARC-001-ZWHA-v1.1` (no sequenced copy, no overwrite at `v1.0`)
3. Given `ARC-001-ZWHA-v1.9.md`, `ARC-001-ZWHA-v2.0.md`, plus decoys `ARC-002-ZWHA-v9.9.md` and `ARC-001-ZACH-v9.9.md`, then the result is `ARC-001-ZWHA-v2.1` — highest numeric `MAJOR.MINOR` for the exact project/doc-type only
4. Given an explicit version `3.2` with `--next-version DIR`, then the result is `ARC-001-ZWHA-v3.2` unchanged

**Expected result:** First run `v1.0`, subsequent runs bump the minor only; explicit versions win; other projects/doc-types are ignored.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_next_version_bash_first_run_is_1_0`, `test_next_version_bash_rerun_bumps_minor`, `test_next_version_bash_ignores_other_projects_and_types`, `test_next_version_bash_explicit_version_wins`, and the Python twins `test_next_version_python_*` (parametrised over all four copies)

**Status:** Pass

---

## TC-US8-06: All seven commands resolve the version via --next-version

**User story:** US-8

**Traces to:** FR-18 (US-8), AC-8.4

**Type:** unit

**Priority:** Must

**Preconditions:** All seven commands in `plugins/arckit-zachman/commands/` are readable; the packaged core plugin exists at `plugins/arckit-claude/`.

**Steps (Given / When / Then):**

1. Given any of the seven commands, when its Step 4 is read, then it invokes `generate-document-id.sh {P} {CODE} --next-version "{project_path}"` with no explicit version positional argument
2. Given the helper path referenced by the commands, then `plugins/arckit-claude/scripts/bash/generate-document-id.sh` (and its Python twin) exist in the packaged plugin

**Expected result:** 7/7 commands use `--next-version "{project_path}"`; the helper path exists in the packaged core plugin the Zachman overlay depends on.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_commands_use_next_version`, `test_helper_path_exists_in_packaged_plugin`

**Status:** Pass

---

## TC-US9-01: Recipe contains exactly the seven targets

**User story:** US-9

**Traces to:** FR-19 (US-9), AC-9.1

**Type:** unit

**Priority:** Must

**Preconditions:** `plugins/arckit-zachman/recipes/zachman-full.yaml` exists.

**Steps (Given / When / Then):**

1. Given the recipe
2. When its targets are listed
3. Then there are exactly seven targets — ZACH plus ZWHA, ZHOW, ZWHR, ZWHO, ZWHEN, ZWHY — each with `skill: arckit-zachman:<command>` and `output.type` equal to its doc-type, and no eighth target (in particular no `PRIN`)

**Expected result:** 7 targets, 7 distinct commands, 7 distinct doc-types, exact set `{ZACH, ZWHA, ZHOW, ZWHR, ZWHO, ZWHEN, ZWHY}`.

**Evidence:** `tests/plugin/test_zachman_conformance.py` — `test_recipe_covers_all_commands`

**Status:** Pass

---

## TC-US9-02: Recipe order is a suggestion, not a dependency chain

**User story:** US-9

**Traces to:** FR-20 (US-9), AC-9.2

**Type:** inspection

**Priority:** Should

**Preconditions:** `recipes/zachman-full.yaml` is readable.

**Steps (Given / When / Then):**

1. Given the recipe header and dependency lists
2. When they are read
3. Then the header states the order is a suggested display order only, and every target — including `ZHOW` — has empty `deps: []`, with no `PRIN` target or dependency anywhere

**Expected result:** No chain ZWHA → ZHOW → ZWHR → … and no `ZHOW ← ZWHA` edge; all seven targets are independent of each other.

**Evidence:** `plugins/arckit-zachman/recipes/zachman-full.yaml` (manual read, 2027-01-02).

**Status:** Pass

---

## TC-US10-01: Each interrogative template has six cell-diagram sections

**User story:** US-10

**Traces to:** FR-21 (US-10), AC-10.1

**Type:** unit

**Priority:** Must

**Preconditions:** All six interrogative templates exist in
`plugins/arckit-zachman/templates/`.

**Steps (Given / When / Then):**

1. Given an interrogative template
2. When its `### Cell Diagram — Perspective i:` headings are extracted
3. Then there are exactly six, for perspectives 1–6, each naming the
   perspective and its canonical cell model, and the template contains
   exactly six `plantuml` blocks, each with the pinned include and
   cell-specific `{cell_diagram_<i>_status}` / `{{plantuml_cell_<i>_*}}`
   tokens

**Expected result:** 6 headings, 6 `plantuml` blocks, 6×3 cell tokens
per template — 36 cell diagrams across the six templates.

**Evidence:** `tests/plugin/test_zachman_conformance.py` —
`test_interrogative_template_has_six_cell_diagrams` (×6)

**Status:** Pass

---

## TC-US10-02: Deferred/TBD cell diagrams carry no model elements

**User story:** US-10

**Traces to:** FR-22 (US-10), AC-10.2

**Type:** inspection

**Priority:** Must

**Preconditions:** An interrogative template and
`references/zachman-reference.md` § Cell diagrams are readable.

**Steps (Given / When / Then):**

1. Given a Deferred or TBD cell
2. When its cell-diagram section is inspected
3. Then the section still appears, states its disposition (owner for
   Deferred, skip recorded for TBD), and its diagram carries no model
   elements — only the disposition

**Expected result:** No perspective lacks a section; no Deferred/TBD
diagram invents elements.

**Evidence:** `tests/plugin/test_zachman_conformance.py` —
`test_interrogative_template_has_six_cell_diagrams` (asserts the
"no model elements" rule); `references/zachman-reference.md` § Cell
diagrams (manual read).

**Status:** Pass

---

## TC-US10-03: Each cell diagram stays in its interrogative's family and traces

**User story:** US-10

**Traces to:** FR-23 (US-10), AC-10.3

**Type:** inspection

**Priority:** Must

**Preconditions:** An interrogative command, its template, and the
reference mapping table are readable.

**Steps (Given / When / Then):**

1. Given any cell diagram is generated
2. When it is inspected
3. Then it uses only the interrogative's primary ArchiMate family
   (secondary families only via realization/serving edges), holds at
   most 12 elements, is identified by interrogative + perspective +
   canonical cell model, and every element traces to that perspective
   row and a source artefact or intake answer

**Expected result:** One primary family per cell diagram, ≤12 elements,
trace to its own cell row.

**Evidence:** `tests/plugin/test_zachman_conformance.py` —
`test_interrogative_command_has_six_cell_diagrams` (×6),
`test_reference_covers_full_matrix`; manual read of the command's macro
list against the reference table.

**Status:** Pass

---

## TC-US10-04: Umbrella links Populated cells to their cell diagrams

**User story:** US-10

**Traces to:** FR-24 (US-10), AC-10.4

**Type:** unit

**Priority:** Must

**Preconditions:** `plugins/arckit-zachman/templates/zachman-template.md`
and `commands/zachman.md` exist.

**Steps (Given / When / Then):**

1. Given an interrogative artefact with Populated cells
2. When the umbrella command reports the coverage matrix
3. Then each Populated cell links to its cell-diagram section in the
   interrogative artefact, and Deferred, TBD, and Not started cells
   show their disposition with no diagram link

**Expected result:** Populated → link; all other states → disposition
only.

**Evidence:** `tests/plugin/test_zachman_conformance.py` —
`test_umbrella_template_links_populated_cells_to_cell_diagrams`; manual
read of `commands/zachman.md` Step 3.

**Status:** Pass

---

## TC-US10-05: Each Populated cell diagram renders to its own .svg

**User story:** US-10

**Traces to:** FR-25 (US-10), AC-10.5

**Type:** inspection

**Priority:** Must

**Preconditions:** An interrogative template/command and the reference
§ Cell diagrams are readable.

**Steps (Given / When / Then):**

1. Given a Populated cell diagram is generated
2. When it is delivered
3. Then it renders to its own self-contained `.svg` named
   `<artefact-base>-cell-{row}.svg` next to the artefact (e.g.
   `ARC-001-ZWHA-cell-1.svg`), with the inline PlantUML source retained
   as the source of truth

**Expected result:** One `.svg` per Populated cell diagram, named for
interrogative + perspective row — not one shared file per artefact.
(Live render confirmation is design T-6; this TC verifies the static
contract.)

**Evidence:** `tests/plugin/test_zachman_conformance.py` —
`test_interrogative_template_has_six_cell_diagrams`,
`test_interrogative_command_has_six_cell_diagrams`,
`test_reference_has_cell_diagram_section`.

**Status:** Pass

---

## TC-US11-01: Reference cites official sources and dual row naming

**User story:** US-11

**Traces to:** FR-26 (US-11), AC-11.1

**Type:** unit

**Priority:** Must

**Preconditions:** `plugins/arckit-zachman/references/zachman-reference.md`
and all seven commands exist.

**Steps (Given / When / Then):**

1. Given the reference and commands
2. When their sources and row naming are inspected
3. Then the reference names all six reification transformations
   (Identification, Definition, Representation, Specification,
   Configuration, Instantiation), cites Zachman (1987), Sowa & Zachman
   (1992), and Zachman (2008, ZACHMAN-01-2008-001), states the 1987
   form was 5 rows × 3 interrogatives, and marks Row 6 as post-1992;
   every command cites Sowa & Zachman (1992) and Zachman (2008)

**Expected result:** All reification terms, citations, and chronology
statements present; no command cites only "1987/1992".

**Evidence:** `tests/plugin/test_zachman_conformance.py` —
`test_reference_cites_official_sources`,
`test_command_cites_sowa_and_zachman_2008` (×7)

**Status:** Pass

---

## Coverage summary

| Story | TCs | Must | Status at verify (T-5) |
|-------|-----|------|------------------------|
| US-1 | TC-US1-01 … TC-US1-03 | 3 | 3 Pass (TC-US1-02 by inspection) |
| US-2 | TC-US2-01 … TC-US2-02 | 2 | 2 Pass |
| US-3 | TC-US3-01 … TC-US3-02 | 2 | 2 Pass |
| US-4 | TC-US4-01 … TC-US4-02 | 2 | 2 Pass |
| US-5 | TC-US5-01 … TC-US5-02 | 2 | 2 Pass |
| US-6 | TC-US6-01 … TC-US6-02 | 2 | 2 Pass |
| US-7 | TC-US7-01 … TC-US7-02 | 2 | 2 Pass |
| US-8 | TC-US8-01 … TC-US8-06 | 5 + 1 Should | 6 Pass |
| US-9 | TC-US9-01 … TC-US9-02 | 1 + 1 Should | 2 Pass |
| US-10 | TC-US10-01 … TC-US10-05 | 5 | 5 Pass |
| US-11 | TC-US11-01 | 1 | 1 Pass |
| **Total** | **29** | | **29 Pass** |

TC-US1-02 (runtime classification of an empty project) is verified by
inspection of `commands/zachman.md` Step 1/3 rather than a live AI run;
the live per-cell render (design T-6) was re-confirmed at verify with
pinned PlantUML 1.2026.8. All Must TCs pass, so EYWA-451 advances from
`verify` to `in_review`.
