# Zachman Framework — design

Full Architecture Solution: `docs/sdlc/EYWA-451-design.md` (HLD, LLD,
gate mapping, FR/AC → test mapping, task plan). Summary here:

## Context

ArcKit framework overlays are separate community plugins depending on
core `arckit` (registry, filename validation, project creation, shared
references). The Zachman taxonomy needs seven commands whose only shared
asset is the 6×6 catalogue; per-command self-containment (the repo
pattern) is retained.

## Decisions

- **D-1 Separate plugin** `arckit-zachman`, not core commands.
- **D-2 Single-instance, project-root** artefacts (`ARC-{P}-{CODE}-v{VERSION}.md`,
  version bump on re-run); codes absent from `MULTI_INSTANCE_TYPES`.
  `--next-version DIR` in both helpers (all four copies) returns `1.0`
  when no exact `ARC-{P}-{CODE}-v*.md` exists in `DIR`, else the highest
  numeric `MAJOR.MINOR` for that exact project/doc-type plus one minor;
  an explicit version wins. All seven commands pass
  `--next-version "{project_path}"` with no explicit version (AC-8.4).
- **D-3 Umbrella = 36-cell table + 6-element layer map**, never a
  36-cell diagram (the 36 cell diagrams live in the interrogative
  artefacts, D-9).
- **D-4 One primary ArchiMate family per interrogative**; secondary
  families only via realization/serving edges (mapping pinned in
  `references/zachman-reference.md`).
- **D-5 Static conformance tests, no renderer in CI**; one rendered
  fixture proves the layer stack.
- **D-6 Pinned PlantUML API:** `!include <archimate/Archimate>`,
  PlantUML 1.2026.8, `java -jar plantuml-1.2026.8.jar -tsvg`,
  `LAYOUT_TOP_DOWN()`.
- **D-7 Recipe order is suggested**, not a dependency chain: exactly
  seven targets (ZACH + six interrogatives, no `PRIN`), every target
  with empty `deps: []` (including `ZHOW` — no `ZWHA` dependency).
- **D-8 Ask-always, answer-optional intake**, one question at a time;
  skipped → TBD, so no perspective is ever silent.
- **D-9 One cell diagram per cell** (FR-21…FR-25): six cell-diagram
  sections per interrogative template, titled by interrogative +
  perspective + canonical cell model; Populated cells model only their
  cell, Deferred/TBD cells carry no model elements; each Populated cell
  diagram renders to its own `<artefact-base>-cell-{row}.svg`; the
  umbrella links each Populated cell to its cell-diagram section.
- **D-10 Dual row naming, legacy labels kept** (FR-26): templates and
  commands keep the legacy perspective labels; the reference and SRS
  §13 add the official reification names (Identification …
  Instantiation) and 1992 audiences, with the cell catalogue anchored
  to Sowa & Zachman (1992) for rows 1–5 and the v3.0 Instantiation
  addition for Row 6.

## Risks / Trade-offs

- Experimental PlantUML ArchiMate surface → pinned version everywhere,
  fixture as known-good rendering.
- Static tests cannot catch a bad render → Z6 self-containment test +
  live re-render smoke at verify (T-3 in the design doc).
- Near-duplicate interrogative templates → accepted for now; factor
  only after the gates prove stable.
