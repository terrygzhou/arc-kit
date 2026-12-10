## Why

`arckit.risk` produces a **program-level** Orange Book register: risks are
identified from stakeholder/principle/requirement context and scored by
architect judgement on the 5×5 Likelihood × Impact scale. That works for
program risks, but projects that already carry **structured per-item
assessment data** — most concretely the `score` command's
`vendors/scores.json` (per-tool criterion scores, MQ gates, weighted totals,
rationalisation decisions) — have no ArcKit-native way to turn that data into
a *consistent, reproducible* application-level risk view.

Today the gap is filled with hand-written derivation scripts in project
vaults (e.g. `app-risk-gen.py` pattern: read scores.json → apply rule table →
emit per-item derived table → roll up into the register). Those scripts:

1. live outside ArcKit, so every project re-invents the pipeline;
2. are not covered by the doc-type registry, gate logic, traceability, or the
   MCP relay;
3. drift from the register because nothing re-derives them when scores.json
   changes.

The derivation *pipeline* is generic (structured per-item data → configured
rule table → per-item derived view + register roll-up); only the *rules* are
project-specific. This change moves the pipeline into `arckit.risk` as a
`derive` sub-action and keeps the rules in project config.

## What Changes

- **New `risk derive --project=NNN` sub-action.** Mirrors the `score`
  command's sub-action pattern (`vendor`/`compare`/`audit`): reads the
  project's structured assessment register (default: `vendors/scores.json`;
  future registers selectable via rule config), applies the project's rule
  table, and emits a per-item derived risk table plus a roll-up section
  (per-category maxima, appetite exceedances) as guidance for the existing
  register-generation flow. Deterministic: same inputs + same rules → same
  output; regenerable on demand so the register and the assessment store can
  never silently drift.
- **Rule table in project config.** `.arckit/risk-rules.yaml` (hand-editable,
  never rendered into artefacts themselves): categories, triggers (field
  predicates over the register), inherent/residual L-I anchors, response 4T
  defaults, and appetite caps per category. No project-specific logic is
  hardcoded in the command — AusPost MQ gates, zone weighting, and Essential
  Eight anchors are all rule-table entries.
- **Hand-off to register generation.** `derive` does not write RISK itself.
  It emits the derived table and the updated `risk` flow (existing intake →
  generate → persist) consumes it as input, producing RISK vN+1 with revision
  history noting which items were derived vs. architect-judged.
- **Docs + guide parity.** `docs/guides/risk.md` gains a "Derive per-item
  risks from assessment data" section; the `risk` command's argument-hint and
  sub-action list are updated.

## Capabilities

### Modified Capabilities

- `slash-commands`: the **Command Execution Contract** requirement gains a
  *derived per-item risk view* clause — `risk derive` SHALL be deterministic,
  rule-table-driven, and SHALL NOT write artefacts itself (hand-off to the
  existing generation flow); and the **Doc-Type Declaration** requirement is
  unchanged (derive emits no new doc-type code; the derived table is a
  project view, precedent: `score compare`/`score audit`).

### New Capabilities

<!-- none — the rule table is project config, not a new capability -->

## Non-goals

- No new doc-type code (no `RISKD`); the derived table is a regenerable view.
- No LLM judgment inside the derivation — L/I calibration stays with the
  architect via the rule table and the existing register flow.
- No change to Orange Book methodology, 4Ts, or appetite semantics.
- No support for registers other than JSON for now (scores.json is the
  reference shape; the rule table names the register path, so a future
  non-JSON register only needs a loader rule).
- No MCP server code change: per-command tools relay command bodies
  generically (`arckit-mcp` reads `commands/risk.md` from the plugin tree),
  so `derive` rides the existing relay. Verified against
  `arckit_mcp/server.py::run_command`.

## Impact

- Command body: `plugins/arckit-claude/commands/risk.md` (new sub-action
  section + argument-hint + sub-action list), propagated to mirrors per
  existing sync tooling (`sync-shared-assets.py` / `converter.py` for
  `extensions/*`).
- Config schema: new `.arckit/risk-rules.yaml` shape documented in the
  command + guide; validated by a new regression test
  `tests/plugin/test_risk_derive_rules.py` (rule-table schema + determinism
  on a fixture register).
- Spec: `openspec/specs/slash-commands/spec.md` (1 MODIFIED requirement).
- Docs: `docs/guides/risk.md` section; no new guide page.
- MCP: no code change (generic relay); `arckit.list_commands` description for
  `risk` picks up the sub-action from the command frontmatter automatically.
- Precedent alignment: `score.md` sub-actions (vendor/compare/audit),
  `backlog.md` derived-from-upstream pattern, `score compare`/`audit` as
  non-persisted derived views.