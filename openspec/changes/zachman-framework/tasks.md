# Tasks — zachman-framework (EYWA-451)

Shipped in commit `f8d7e27e` (ratified by the SRS/design docs in this
change). Remaining tasks are the gates, not new code.

## 1. Shipped

- [x] 1.1 Plugin scaffold: manifest, VERSION, README, CHANGELOG, 7 commands, 7 templates, 5 references, recipe — `plugins/arckit-zachman/`
- [x] 1.2 Registry: `doc-types.mjs` (7 single-instance codes), `pages.md` allow-list, marketplace, converter/sync/push lists, Codex `PLUGIN_COMMAND_DIRS`
- [x] 1.3 Nested mirror under `plugins/arckit-claude/plugins/zachman/` (generated)
- [x] 1.4 Conformance suite (44 tests, now 90 with per-cell diagram + official-source + FR-18/FR-19 rework tests) + rendered `tests/fixtures/archimate/zachman/` fixture
- [x] 1.7 Official-source cross-check (US-11 / FR-26, D-10): SRS §13 cell-by-cell verdict, reference dual row naming + source basis, command citations (Sowa & Zachman 1992, Zachman 2008) — 2027-01-02 revision, awaiting SRS approval
- [x] 1.6 Per-cell diagrams (US-10 / FR-21…FR-25, D-9): six cell-diagram sections per interrogative template, commands, reference § Cell diagrams, umbrella FR-24 link rule — 2027-01-02 revision, awaiting SRS approval
- [x] 1.5 SRS + Architecture Solution + test cases (`docs/sdlc/EYWA-451-{srs,design,test-cases}.md`)
- [x] 1.8 CE rework (FR-19 / FR-18, D-2 / D-7): recipe exactly 7 targets, empty `deps` everywhere (no PRIN, no ZHOW ← ZWHA); `--next-version DIR` in all four helper copies + all seven commands; AC-8.4, TC-US8-05/TC-US8-06 — 2027-01-02, SRS already approved, awaiting CE re-review

## 2. Gates

- [ ] 2.1 **T-1** Terry approves the SRS on EYWA-451 → advance to `design_review` (no code change)
- [ ] 2.2 **T-2** `python scripts/converter.py`, then `pytest tests/plugin/test_zachman_conformance.py tests/plugin/test_archimate_conformance.py tests/plugin/test_commands_structure.py tests/codex/test_codex_extension.py -q` + `check-doc-type-registry.py` + `sync-claude-plugin-layout.py --check` (2 `principles-compliance` failures are baseline, out of scope)
- [ ] 2.3 **T-3** Live re-render of the layer-map fixture with the pinned jar; confirm structure (or record "render deferred")
- [ ] 2.4 **T-4** Design-review decisions: D-2 root placement, D-5 static-only CI, self-contained templates — record changes in the design doc §1.2
- [ ] 2.5 **T-5** Verify: run TC-US1-01 … TC-US10-05 from `docs/sdlc/EYWA-451-test-cases.md` (TC-US1-02 is a live run), set Status from the actual run, advance to `in_review` when every Must TC passes
- [ ] 2.6 **T-6** Cell-diagram live render: one Populated cell per interrogative, confirm `<artefact-base>-cell-{row}.svg` naming and self-containment (or record "render deferred")
