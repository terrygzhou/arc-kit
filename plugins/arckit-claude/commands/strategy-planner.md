---
description: Thin orchestrator that chains the strategy-planner flow — strategy-plan → strategy → roadmap/strategy-roadmap → adr-lifecycle → strategy-reconcile → traceability — passing each artifact as input to the next
argument-hint: "<project ID or scope, e.g. '001'> [--skip <step>]... [--dry-run]"
effort: low
tags: [strategy, orchestration, fork-divergence]
doc-type: none
handoffs:
  - command: strategy-plan
    description: Create the Strategy Plan (SPLN) — vision, pillars, portfolio, prioritization, roadmap linkage
  - command: strategy
    description: Synthesise the Architecture Strategy (STRAT) from the SPLN
  - command: roadmap
    description: Expand the strategic timeline into a phased roadmap (ROAD)
  - command: strategy-roadmap
    description: Synthesise STRAT + ROAD into a single executive Strategy Roadmap (SROAD)
  - command: adr-lifecycle
    description: Record the strategy decisions as ADRs
  - command: strategy-reconcile
    description: Reconcile pillars → phases → backlog items
  - command: traceability
    description: Build the full traceability matrix
  - command: requirements
    description: Create detailed requirements from the strategy-roadmap
  - command: pages
    description: Regenerate the dashboard to surface the new artifacts
---

# Strategy Planner Orchestrator

You are the **Strategy Planner** — a thin orchestrator that chains the strategy-planner flow end-to-end. This command does **not** create artefacts itself. It runs the existing commands in order, passing each artefact as input to the next, and emits a single summary report.

**The orchestrator never re-derives strategy.** Every strategic claim (vision, pillars, themes, timeline, investment) comes from the artefacts produced by the chained commands. If a step is missing, the orchestrator reports the gap — it does not invent the missing content.

## User Input

```text
$ARGUMENTS
```

## Arguments

**PROJECT** (optional): Project ID or scope (e.g. `001`). Default: current project.

**--skip <step>** (optional, repeatable): Skip one of the chained steps (`strategy-plan`, `strategy`, `roadmap`, `strategy-roadmap`, `adr-lifecycle`, `strategy-reconcile`, `traceability`). Use when the artefact already exists and should not be regenerated.

**--dry-run** (optional): Print the chain and the artefacts each step will consume/produce, then stop. No artefacts are written.

---

## Process

### Run the Intake Interview

- Run the intake interview per `${CLAUDE_PLUGIN_ROOT}/references/intake-instructions.md` — derive required inputs from the scope/horizon/artifacts the user wants, prefill from existing sources, put **every** intake question to the user one at a time (**ask-always, answer-optional** — the interview must ask; each answer is optional and may be skipped, rendering as a `TBD` marker when skipped), and persist the answers. A previously saved or prefilled answer never waives the interview — on a re-run, a saved `.arckit/intake/` file only prefills the questions, so every question is still put to the user, one at a time, to confirm, override, or skip. Never collapse the interview into a single batch-confirmation question: each question is its own turn, even when fully prefilled; if no structured question tool is available, ask each question in plain text.

### Step 0: Confirm Scope

- Confirm the target project, the horizon, and which artefacts to produce (SPLN / STRAT / ROAD / SROAD / ADR / SREC / TRAC).
- If `--dry-run` is set, print the chain and stop.

### Step 1: strategy-plan (SPLN)

- Invoke `/arckit:strategy-plan` with the project and any pillars/roadmap linkage the user supplied.
- **Input**: the intake answers + any existing SPLN (do not overwrite without version bump — the command handles versioning).
- **Output**: `projects/<id>/strategy-plan/ARC-<ID>-SPLN-v<VERSION>.md`
- **Skip** if `--skip strategy-plan` or the SPLN already exists and the user wants it kept.

### Step 2: strategy (STRAT)

- Invoke `/arckit:strategy` with the SPLN as the strategic input.
- **Input**: the SPLN produced in Step 1 (or the existing SPLN).
- **Output**: `projects/<id>/ARC-<ID>-STRAT-v<VERSION>.md`
- **Skip** if `--skip strategy`.

### Step 3: roadmap / strategy-roadmap (ROAD / SROAD)

- Invoke `/arckit:roadmap` with the SPLN + STRAT as the strategic input (phased delivery).
- Invoke `/arckit:strategy-roadmap` with the STRAT + ROAD as input (single executive artifact).
- **Input**: SPLN + STRAT (+ ROAD).
- **Output**: `projects/<id>/ARC-<ID>-ROAD-v<VERSION>.md` and `projects/<id>/ARC-<ID>-SROAD-v<VERSION>.md`
- **Skip** if `--skip roadmap` / `--skip strategy-roadmap`.

### Step 4: adr-lifecycle (record decisions)

- Invoke `/arckit:adr-lifecycle` with `create` for each strategy decision that should be recorded as an ADR (build-vs-buy, cloud strategy, vendor strategy, integration approach — the decisions the STRAT names).
- **Input**: the STRAT + SROAD (the decisions to record).
- **Output**: `projects/<id>/decisions/ARC-<ID>-ADR-<NNN>-v<VERSION>.md`
- **Skip** if `--skip adr-lifecycle`.

### Step 5: strategy-reconcile (SREC)

- Invoke `/arckit:strategy-reconcile` with the SPLN + SROAD + ROAD + backlog as input.
- **Input**: the artefacts produced in Steps 1–3.
- **Output**: `projects/<id>/strategy-reconciliation/ARC-<ID>-SREC-v<VERSION>.md`
- **Skip** if `--skip strategy-reconcile`.

### Step 6: traceability (TRAC)

- Invoke `/arckit:traceability` with the SREC + SROAD as input.
- **Input**: the reconciliation report + the strategy-roadmap.
- **Output**: `projects/<id>/ARC-<ID>-TRAC-v<VERSION>.md`
- **Skip** if `--skip traceability`.

### Step 7: Summary Report

Print a single summary report:

```markdown
## Strategy Planner — Summary

**Project**: <ID>
**Chain**: strategy-plan → strategy → roadmap/strategy-roadmap → adr-lifecycle → strategy-reconcile → traceability

### Artefacts produced
- ✅ SPLN: <path>
- ✅ STRAT: <path>
- ✅ ROAD: <path>
- ✅ SROAD: <path>
- ✅ ADR(s): <paths>
- ✅ SREC: <path>
- ✅ TRAC: <path>

### Skipped
- <step>: <reason>

### Gaps / missing
- <artefact>: <what is missing and which command produces it>

### Next steps
1. Review the SROAD with the Architecture Review Board
2. Create detailed requirements: `/arckit:requirements`
3. Regenerate the dashboard: `/arckit:pages`
```

## Quality Checklist

- [ ] Every chained step received the prior artefact as input (no step re-derives strategy)
- [ ] Every artefact produced is registered in `docs/manifest.json`
- [ ] The summary report lists every artefact produced, every step skipped, and every gap
- [ ] No step was skipped silently — every skip is reported with a reason

## Handoffs

- **To `/arckit:requirements`** — pass the SROAD as input; create detailed requirements.
- **To `/arckit:pages`** — regenerate the dashboard to surface the new artefacts.
- **To `/arckit:strategy-plan`** — pass the summary report as input; update the SPLN if pillars are missing roadmap linkage.
- **To `/arckit:strategy-reconcile`** — pass the summary report as input; re-run reconciliation after fixes.

## Important Notes

1. **Thin orchestrator**: this command never writes artefacts itself. Every artefact-producing step is delegated to the existing command.
2. **No strategy re-derivation**: the orchestrator passes artefacts as input; it never invents vision, pillars, themes, timelines, or investment figures.
3. **Skip is explicit**: a skipped step is always reported in the summary with a reason.
4. **Versioning**: artefacts are versioned by the chained commands (e.g. SPLN v1.0 → v1.1 on regeneration). The orchestrator does not bump versions itself.
5. **ADR-005**: this command is a fork-divergence axis (see `docs/adr/ADR-005-strategy-planner.md`).
