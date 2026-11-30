## 1. Author the OpenSpec change (this issue — Stage 1 / A)

- [x] 1.1 Create `openspec/changes/system-design-uml-plugin/proposal.md` (why, what changes, capabilities, impact, sequencing rule); verify by opening the file and confirming all sections are present
- [x] 1.2 Create `openspec/changes/system-design-uml-plugin/design.md` (context, goals/non-goals, decisions 1–5, structured-spec schema proposal, risks, migration plan, open questions); verify by opening the file and confirming all sections are present
- [x] 1.3 Create `openspec/changes/system-design-uml-plugin/specs/system-design-uml-plugin/spec.md` (ADDED requirements: SYSDES command, six-section diagram set, class-diagram backbone, PlantUML source of truth / Mermaid fallback, SYSDES doc-type registration, command reads from artefacts, structured-spec companion, conformance validator, template sections, handoffs); verify by opening the file and confirming all requirements are present
- [x] 1.4 Create `openspec/changes/system-design-uml-plugin/specs/slash-commands/spec.md` (MODIFIED: 79 commands ship, system-design declares `doc-type: SYSDES`); verify by opening the file and confirming the new scenarios are present
- [x] 1.5 Create `openspec/changes/system-design-uml-plugin/specs/plugin-skills/spec.md` (MODIFIED: system-design listed for UML diagram types + activity diagrams); verify by opening the file and confirming the new scenarios are present
- [x] 1.6 Create `openspec/changes/system-design-uml-plugin/.openspec.yaml` (`schema: spec-driven`, `created: 2026-11-30`); verify by opening the file
- [x] 1.7 Record the doc-type decision in-thread (new `SYSDES` code, `SOLN` retained) and post the proposed structured-spec schema for squad agreement; verify by the comment being posted

## 2. Structured-spec schema (pending sub-issue C sign-off)

- [ ] 2.1 Sub-issue C (Loop Factory intake contract) confirms the exact field set, required vs optional split, and file extension (`.yaml` vs `.json`); this change does NOT treat the schema as final until then
- [ ] 2.2 Sub-issue B (validator design note) confirms the conformance rule set; this change does NOT treat the validator semantics as final until then

## 3. Doc-type registration (sub-issue D — hard prerequisite for the command)

- [ ] 3.1 Add `SYSDES` to the `DOC_TYPES` map in `plugins/arckit-claude/config/doc-types.mjs` with `{ name: 'System Design', category: 'Architecture' }` and add `'SYSDES'` to the `MULTI_INSTANCE_TYPES` set; verify by `grep "SYSDES" plugins/arckit-claude/config/doc-types.mjs`
- [ ] 3.2 Add `SYSDES` to the `MULTI_INSTANCE_TYPES` string in `scripts/bash/generate-document-id.sh` and in `plugins/arckit-claude/scripts/bash/generate-document-id.sh`; verify by running `python3 scripts/check-multi-instance-parity.py`
- [ ] 3.3 Add a `SYSDES` row under the Architecture category in the known-artifact-types table in `plugins/arckit-claude/commands/pages.md` (pattern `ARC-*-SYSDES-*.md`, display name `System Design`); verify by running `python3 scripts/check-doc-type-registry.py`
- [ ] 3.4 Run both `python3 scripts/check-doc-type-registry.py` and `python3 scripts/check-multi-instance-parity.py`; verify both exit 0

## 4. New Reference (sub-issue D)

- [ ] 4.1 Write `plugins/arckit-claude/skills/plantuml-syntax/references/state-machine-diagrams.md` (if not already covered by `state-diagrams.md`) covering: PlantUML state syntax (`[*] --> State`, `State --> State : event`, `<<choice>>`, `<<fork>>`/`<<join>>`), a worked example of a state machine, and a worked example of an activity diagram; verify the example renders without syntax errors
- [ ] 4.2 Confirm the new file is picked up by the converter by running `python scripts/converter.py` and then `ls extensions/arckit-codex/skills/plantuml-syntax/references/` to confirm the new file is present; verify no manifest changes were required

## 5. New Template (sub-issue D)

- [ ] 5.1 Create `plugins/arckit-claude/templates/system-design-template.md` with: Document Control header (prose placeholder matching existing template style, NOT `<!-- DOC-CONTROL-HEADER -->`), Revision History table, Overview section, six diagram sections (Use Case, Class, Sequence, Component, Deployment, State Machine/Activity) each with a `plantuml`-fenced placeholder block and a "View this diagram" callout (ArcKit Pages / VS Code / CLI), Design Rationale section, Requirements Traceability table (BR/FR/NFR/INT/DR → design element), and External References section; verify by opening the file and confirming all ten sections are present
- [ ] 5.2 Copy the template to `.arckit/templates/system-design-template.md` (dual-tree rule); verify both files exist and are identical (`diff plugins/arckit-claude/templates/system-design-template.md .arckit/templates/system-design-template.md` exits 0)

## 6. New Command (sub-issue D)

- [ ] 6.1 Create `plugins/arckit-claude/commands/system-design.md` with frontmatter: `description` (detailed-level system design), `argument-hint: "<project ID, e.g. '001'>"`, `effort: high`, `doc-type: SYSDES`, `handoffs:` (traceability, diagram, hld-review); verify by `grep "doc-type" plugins/arckit-claude/commands/system-design.md` returning `SYSDES`
- [ ] 6.2 Write the command body following the `data-model.md` interactive pattern (max 2 question rounds): Q1 diagram subset (multi-select, default all six), Q2 notation confirmation (PlantUML-only — if user requests Mermaid, note the limitation and proceed with PlantUML); include the pre-check step that uses the ArcKit Project Context hook (NOT `create-project.sh --json`) to verify the project exists and has `ARC-NNN-REQ`; include the read-project-context step that reads `ARC-NNN-REQ` (mandatory), external HLD/DLD documents (`vendors/{vendor}/hld-v*.md` / `vendors/{vendor}/dld-v*.md`), `ARC-NNN-ADR-*`, and `ARC-NNN-DATA-*`; verify by reading the file and confirming: no `create-project.sh` reference, no `ARC-NNN-HLD`/`ARC-NNN-DLD` reference, HLD/DLD are referenced as external vendor documents
- [ ] 6.3 Add the "Generate document with Write tool" step (32K limit rule) writing to `projects/NNN/ARC-NNN-SYSDES-v1.0.md` using `${CLAUDE_PLUGIN_ROOT}/templates/system-design-template.md`; verify by `grep "Write tool" plugins/arckit-claude/commands/system-design.md`
- [ ] 6.4 Add the "Emit structured spec companion" step writing `ARC-NNN-SYSDES-v1.0.spec.yaml` (or `.json`) alongside the markdown artefact, using the schema in `design.md` (pending sub-issue C sign-off); verify by `grep "spec.yaml" plugins/arckit-claude/commands/system-design.md`
- [ ] 6.5 Add the "Run conformance validator" step invoking `scripts/validate-system-design.py` (or equivalent) and failing the run on non-conformant or ambiguous output; verify by `grep "validate-system-design" plugins/arckit-claude/commands/system-design.md`

## 7. New Guide (sub-issue D)

- [ ] 7.1 Write `docs/guides/system-design.md` covering: purpose, the six supported diagram types (table), when to use the command, argument examples (including the `sequence,class` subset syntax), PlantUML-source-of-truth / Mermaid-fallback rationale, viewing/export instructions (ArcKit Pages, PlantUML server, VS Code, CLI — note GitHub does not render PlantUML inline), link to `/arckit:solution-design` for the solution-design artefact, and a worked excerpt of a generated SYSDES document; verify by opening the file and confirming all sections are present
- [ ] 7.2 Run `python3 scripts/check-guide-parity.py --sync` to copy the guide into `plugins/arckit-claude/docs/guides/`; verify by `diff docs/guides/system-design.md plugins/arckit-claude/docs/guides/system-design.md` exiting 0

## 8. Conformance Validator (sub-issue E)

- [ ] 8.1 Implement `scripts/validate-system-design.py` (or equivalent) that fails on non-conformant or ambiguous UML output: missing multiplicity on a relationship, undeclared element reference, invalid visibility symbol, missing "View this diagram" callout, missing structured-spec companion; verify by running the validator against a deliberately ambiguous fixture and confirming it fails
- [ ] 8.2 Wire the validator into `scripts/ci-local.sh` gates; verify by running `SKIP_NETWORK=1 ./scripts/ci-local.sh` and confirming the validator gate appears and passes

## 9. Regenerate Extensions and Run CI Gates (sub-issue D)

- [ ] 9.1 Run `python scripts/converter.py` to regenerate all seven non-Claude extensions; verify by checking that `extensions/arckit-codex/skills/arckit-system-design/SKILL.md` and `extensions/arckit-codex/skills/arckit-system-design/agents/openai.yaml` both exist and that the SKILL.md contains a "Suggested Next Steps" section listing traceability, diagram, and hld-review
- [ ] 9.2 Run `pytest tests/codex/test_codex_extension.py` and confirm it passes (it imports the converter and validates the generated Codex structure, now covering the new skill)
- [ ] 9.3 Run `./scripts/ci-local.sh` (or `SKIP_NETWORK=1 ./scripts/ci-local.sh`) and confirm all gates pass, including `check-doc-type-registry.py` and `check-multi-instance-parity.py`

## 10. Documentation and Release Artifacts (sub-issue D)

- [ ] 10.1 Add `/arckit:system-design` to the command index in `README.md` (command list section); verify by `grep "system-design" README.md`
- [ ] 10.2 Update `docs/DEPENDENCY-MATRIX.md`: add a `system-design` row showing its dependencies (requirements M, HLD/DLD external R, ADR R, data-model R) and dependent commands (traceability, hld-review, diagram); verify by opening the file and confirming the row is present
- [ ] 10.3 Add a `CHANGELOG.md` entry under the next release heading describing the new command, the `SYSDES` doc-type registration, the structured-spec companion, and the conformance validator; verify by `grep "system-design" CHANGELOG.md`
- [ ] 10.4 Run `./scripts/bump-version.sh` to bump to the next patch version; verify the version string in `plugins/arckit-claude/.claude-plugin/plugin.json` and other version-bearing files was updated

## 11. Final Verification (sub-issue F — QA)

- [ ] 11.1 Test in a test repo: run `/arckit:system-design 001` on a real project with an existing `ARC-001-REQ` artefact; verify all six diagram sections are populated with `plantuml`-fenced blocks, the "View this diagram" callout appears under each section, and no 32K truncation occurred
- [ ] 11.2 Test the structured-spec companion: verify `ARC-001-SYSDES-v1.0.spec.yaml` (or `.json`) is written alongside the markdown artefact and is consumable by the Loop Factory DISCOVER stage
- [ ] 11.3 Test the Codex target: scaffold a test repo with `arckit init test-system-design --ai codex --no-git`; confirm `.agents/skills/arckit-system-design/SKILL.md` exists, is invocable as `$arckit-system-design`, and that the `plantuml-syntax` skill's `references/` folder includes the new reference file
- [ ] 11.4 Update `tests/codex/test_codex_extension.py` `PLUGIN_SOURCES` to include `commands/system-design.md` and `templates/system-design-template.md`; run `pytest tests/codex` and confirm the new entries are validated
- [ ] 11.5 Run `python3 scripts/check-guide-parity.py` (verify no drift) and `npx markdownlint-cli2 "**/*.md"` (Markdown style gate); verify both pass
- [ ] 11.6 Commit with conventional `feat:` prefix and open PR against `main`
