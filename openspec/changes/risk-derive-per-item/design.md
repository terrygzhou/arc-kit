## Context

`arckit.risk` is a program-level Orange Book register generator: intake →
LLM-driven generation → persist RISK artefact. Projects that also run
`arckit.score` carry `vendors/scores.json` — structured per-item assessment
data (criterion scores, MQ gates, weighted totals, decisions). There is no
ArcKit-native path from that data to application-level risks; teams hand-write
derivation scripts in project vaults, which drift from the register and are
uncovered by registry/gates/traceability/MCP.

The MCP server (`arckit-mcp`) relays command bodies generically — per-command
tools read `plugins/{plugin}/commands/{name}.md` from the source tree
(`server.py::run_command` → `_resolve_command_content`) — so a new sub-action
in `risk.md` reaches every MCP-capable agent with zero server code.

## Goals / Non-Goals

**Goals:** deterministic, reproducible per-item risk derivation from structured
assessment data; rule table as project config (no hardcoded project logic);
roll-up guidance feeding the existing register flow; derived view stays
regenerable so register and assessment store cannot drift.

**Non-Goals:** new doc-type code; LLM judgment inside derivation; changes to
Orange Book methodology; non-JSON registers (rule table names the path, so a
loader rule is the only future extension); MCP server code changes.

## Decisions

- **Sub-action of `risk`, not a new command.** `score` already models derived
  views as sub-actions (`vendor`/`compare`/`audit` over scores.json) with no
  doc-type of their own; `derive` follows the same shape and inherits risk's
  gates, handoffs, and MCP relay for free. A new command would duplicate the
  gate/handoff/registry wiring for one mode.
- **Deterministic script, not LLM instructions, for the derivation step.**
  The rule application (field predicate → L/I anchor → 4T default) is pure
  arithmetic over JSON; an LLM re-deriving it per run reintroduces drift. The
  command body specifies the derivation as a deterministic pass the agent runs
  (precedent: `score compare`/`audit` are deterministic reads of scores.json).
  Judgment stays where it belongs: rule-table authoring and register generation.
- **Rule table = `.arckit/risk-rules.yaml`, hand-editable, never rendered into
  artefacts.** Same contract as `.arckit/intake/*.json`. Keys: `register`
  (path + item key field), `categories` (name → appetite cap), `rules`
  (predicate over item fields → category, inherent L×I, residual guidance,
  4T default, evidence basis), `rollup` (group-by fields, max-per-group,
  exceedance flagging). Project-specific concepts (MQ gates, zones, E8) are
  entries, not code.
- **`derive` emits no artefact; hand-off to the register flow.** The derived
  table + roll-up is guidance consumed by the existing risk generation
  (intake → generate → persist RISK vN+1). Revision history in the register
  marks derived vs. architect-judged entries. This keeps RISK as the single
  register artefact and avoids a second source of truth.
- **Default register is `vendors/scores.json`** (the reference shape the rule
  table points at); the `register` key makes the path configurable so a
  future non-score register (e.g. an APPR application inventory) only needs a
  loader rule.

## Risks / Trade-offs

- **Rule-table authoring burden.** A bad rule table yields wrong L/I values
  deterministically — worse than ad-hoc judgement because it looks
  reproducible. Mitigated by: (a) the derived table always carries the rule
  that fired per item (auditability), (b) register generation still requires
  architect review of every entry, (c) the determinism test pins fixture
  behaviour.
- **Two sources of truth (scores.json ↔ RISK).** Mitigated by derivation being
  regenerable + revision history marking derived entries; `arckit.health`'s
  VERSION-DRIFT/ORPHAN rules keep the pair honest.
- **Scope creep toward a generic "derive X from Y" engine.** Rejected for now:
  only risk has a consumer; the rule-table schema is written so a second
  consumer (e.g. backlog derivation) can reuse it later without rework.
- **Sub-action discoverability over MCP.** `arckit.list_commands` shows the
  command, not sub-actions; the argument-hint and the relayed command body
  carry the sub-action list (same as `score` today).