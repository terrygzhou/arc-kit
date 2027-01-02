# Zachman Framework — proposal

## Why

ArcKit's method-shaped frameworks (TOGAF ADM, OAA, IT4IT) prescribe an
order of work, but none answers the prior classificatory question: which
kinds of architecture description exist at all, and which are still
missing? The Zachman Framework is that taxonomy — six interrogatives (What,
How, Where, Who, When, Why) crossed with six perspectives (Scope,
Business Model, System Model, Technology Model, Detailed
Representation, Functional/Operational) — 36 cells. It is a taxonomy,
not a method: it prescribes no sequence. The 6 × 6 form is the
current (v3.0) form: Zachman (1987) published 5 rows × 3
interrogatives, Sowa & Zachman (1992) extended it to 5 × 6, and the
sixth row (Functioning Enterprise / Instantiation) was added later
(US-11 / FR-26; SRS §13 cross-check). EYWA-451 adds it as
generated, first-class artefacts so a gap shows up as a named, empty cell
instead of an unasked question. The implementation already shipped in
commit `f8d7e27e`; this change ratifies it with the SRS
(`docs/sdlc/EYWA-451-srs.md`) and Architecture Solution
(`docs/sdlc/EYWA-451-design.md`).

## What Changes

- **New plugin `arckit-zachman`** (7 commands): `/arckit:zachman` (ZACH)
  publishes the full 36-cell coverage matrix plus an interrogative →
  ArchiMate layer map (one element per interrogative); the six
  interrogative commands (ZWHA, ZHOW, ZWHR, ZWHO, ZWHEN, ZWHY) each
  cover all six perspectives for that interrogative and render **one
  PlantUML-ArchiMate cell diagram per cell** — six per artefact, 36 in
  total — stereotyped to the interrogative's primary ArchiMate family
  (US-10, FR-21…FR-25).
- **New doc-types** ZACH, ZWHA, ZHOW, ZWHR, ZWHO, ZWHEN, ZWHY —
  single-instance, project-root artefacts, registered in
  `config/doc-types.mjs` and the `/arckit:pages` allow-list.
- **Gates Z1–Z6** (perspective coverage, single-interrogative focus,
  perspective traceability, realization discipline ≤12/layer,
  column cross-check, self-contained SVG) defined in
  `references/zachman-reference.md` with the canonical 6×6 cell catalogue.
- **Recipe** `zachman-full.yaml`: overview first, then the six
  interrogatives in a suggested (not mandatory) order; every target has
  empty `deps` (no ZHOW ← ZWHA, no PRIN).
- **Tests:** `tests/plugin/test_zachman_conformance.py` (44 static
  conformance tests) and a rendered `tests/fixtures/archimate/zachman/`
  fixture proving the layer stack.

## Capabilities

### New Capabilities

- `zachman`: the 6×6 taxonomy as seven single-instance, template-driven,
  gate-checked artefacts (see `specs/zachman/spec.md` — US/FR/AC IDs
  identical to the SRS).

## Non-goals

- No prescribed Zachman method, lifecycle, or phase order.
- No single diagram combining all 36 cells; no replacement for DATA, BMM, or ARCH.
- No Mermaid/D2 primary rendering; no new hooks.
- No multi-instance sequencing for Zachman doc-types.

## Impact

- New: `plugins/arckit-zachman/` (7 commands, 7 templates, 5 references,
  1 recipe, manifest), nested mirror under
  `plugins/arckit-claude/plugins/zachman/`, 1 pytest file, 1 fixture.
- Edits: `config/doc-types.mjs`, `commands/pages.md`,
  `.claude-plugin/marketplace.json`, `scripts/{converter,sync-claude-plugin-layout,push-extensions}.sh/py`,
  `tests/codex/test_codex_extension.py`, README, CHANGELOG.
- Status: DRAFT — awaiting Terry's SRS approval; advance to
  `design_review` only on approval.
