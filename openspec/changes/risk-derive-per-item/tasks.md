# Tasks — risk-derive-per-item

## 1. Rule-table schema + fixture

- [x] 1.1 Define `.arckit/risk-rules.yaml` schema in `plugins/arckit-claude/commands/risk.md` (new "Rule table" section): `register` (path, item-key field), `categories` (name → appetite cap), `rules` (predicate → category, inherent L×I, residual guidance, 4T default, evidence basis), `rollup` (group-by, max-per-group, exceedance flagging)
- [x] 1.2 Add fixture rule table + fixture scores register under `tests/plugin/fixtures/risk-derive/` (≥3 rules covering: gate-fail trigger, evidence-coverage trigger, threshold trigger; ≥2 categories with distinct appetite caps)
- [x] 1.3 Write `tests/plugin/test_risk_derive_rules.py` — schema validation of the fixture rule table + determinism assertion (same fixture → byte-identical derived table across two runs) — run RED

## 2. `derive` sub-action in the command body

- [x] 2.1 Add `### Action 4: \`derive --project=NNN\`` to `risk.md` following the `score.md` sub-action pattern: read rule table → read register → apply rules deterministically → emit per-item derived table (item, category, inherent L×I, residual, 4T, rule-that-fired, evidence basis) + roll-up section (per-group maxima, appetite exceedances) → hand-off note to the register-generation flow
- [x] 2.2 Update `risk.md` frontmatter: `argument-hint` to include `'derive --project=NNN'`; sub-action list in the body; "When to use" note (after `score` when a structured register exists)
- [x] 2.3 Add the no-artefact clause: `derive` SHALL NOT write RISK or any doc-type artefact; output is guidance for the existing generation flow — run GREEN

## 3. Propagation + parity

- [x] 3.1 Propagate `risk.md` to mirrors per existing sync tooling (`sync-shared-assets.py` for community plugins; `converter.py` for `extensions/*`); assert md5 parity of the changed file across copies
- [x] 3.2 `python3 scripts/check-doc-type-registry.py` (no new doc-type code — confirm registry still OK)
- [x] 3.3 `python3 scripts/check-multi-instance-parity.py` (RISK stays single-instance — confirm unchanged)
- [x] 3.4 Run `tests/plugin/test_risk_derive_rules.py` + `tests/plugin/test_commands_structure.py` (frontmatter/sub-action structure)

## 4. Spec delta + validate

- [x] 4.1 Write spec delta `openspec/changes/risk-derive-per-item/specs/slash-commands/spec.md` — MODIFIED "Command Execution Contract" (derived per-item risk view clause: deterministic, rule-table-driven, no self-persist) with scenarios: derive from scores.json; rule-table-missing error; determinism; no-artefact hand-off
- [x] 4.2 `openspec validate risk-derive-per-item`
- [x] 4.3 `npx markdownlint-cli2` over changed files (run escalated if repo config excludes `openspec/**`)

## 5. Docs + commit

- [x] 5.1 Add "Derive per-item risks from assessment data" section to `docs/guides/risk.md` (rule-table example, derive → register flow, drift prevention via regeneration)
- [x] 5.2 Conventional commit: `feat: add risk derive sub-action for per-item risk derivation from assessment registers` — staged: the change dir + `risk.md` + test + fixture + guide section