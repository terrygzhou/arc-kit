---
description: Reconcile strategy, roadmap, and backlog into a single consistency check — pillars → roadmap phases → backlog items, with gaps and conflicts flagged
argument-hint: "<project ID or scope, e.g. '001', 'all'>"
tags: [strategy, planning, reconciliation, roadmap, backlog]
handoffs:
  - command: strategy-plan
    description: Create or update the Strategy Plan
  - command: strategy-roadmap
    description: Create or update the Strategy Roadmap
  - command: roadmap
    description: Create or update the Architecture Roadmap
  - command: backlog
    description: Generate or update the product backlog
  - command: traceability
    description: Build the full traceability matrix
---

# Strategy Reconciliation

You are helping an enterprise architect **reconcile the strategy, roadmap, and backlog** into a single consistency check. This command answers: *does the backlog deliver what the roadmap promises, and does the roadmap deliver what the strategy plan intends?*

This is a **read-and-report** command — it does not create or modify artefacts. It reads the SPLN (Strategy Plan), SROAD (Strategy Roadmap), ROAD (Architecture Roadmap), and backlog artefacts, then produces a reconciliation report with gaps, conflicts, and orphan items.

## User Input

```text
$ARGUMENTS
```

## Arguments

**PROJECT** (optional): Project ID or scope (e.g. `001`). Default: current project.

**STRICT** (optional): `true` to fail on any gap (exit non-zero). Default: `false` — report only.

---

## Process

### Run the Intake Interview

- Run the intake interview per `${CLAUDE_PLUGIN_ROOT}/references/intake-instructions.md` — derive required inputs from the effective template and MANDATORY prerequisites, prefill from existing sources, put **every** intake question to the user one at a time (**ask-always, answer-optional** — the interview must ask; each answer is optional and may be skipped, rendering as a `TBD` marker when skipped), and persist the answers. A previously saved or prefilled answer never waives the interview — on a re-run, a saved `.arckit/intake/` file only prefills the questions, so every question is still put to the user, one at a time, to confirm, override, or skip. Never collapse the interview into a single batch-confirmation question: each question is its own turn, even when fully prefilled; if no structured question tool is available, ask each question in plain text.

### Steps

1. **Read context** — read the project's SPLN (Strategy Plan), SROAD (Strategy Roadmap), ROAD (Architecture Roadmap), STRAT (Architecture Strategy), and backlog artefacts if present. Do not re-derive strategy; link to what exists.
2. **Build the pillar → phase → item chain** — for each strategic pillar in the SPLN:
   - Find the roadmap phase(s) that deliver the pillar
   - Find the backlog items (user stories, epics) that deliver each roadmap phase
   - Flag any pillar with no roadmap phase, any phase with no backlog items, any backlog item with no roadmap phase, and any pillar with no backlog items
3. **Check consistency** — for each pillar → phase → item chain:
   - **Date consistency**: does the backlog item's target date fall within the roadmap phase's timeline?
   - **Priority consistency**: does the backlog item's priority match the pillar's priority?
   - **Scope consistency**: does the backlog item's scope match the pillar's measurable outcome?
   - **Dependency consistency**: does the backlog item's dependency list match the roadmap phase's dependency list?
4. **Report** — print a reconciliation report with:
   - **PASS** items: pillar → phase → item chains that are consistent
   - **GAP** items: pillars with no roadmap phase, phases with no backlog items, items with no phase
   - **CONFLICT** items: date/priority/scope/dependency mismatches
   - **ORPHAN** items: backlog items with no roadmap phase, roadmap phases with no pillar
5. **Write** — save the report to `projects/<id>/strategy-reconciliation/ARC-<ID>-SREC-v<VERSION>.md` (single-instance, versioned).
6. **Report** — print the report path and a one-line summary (PASS/GAP/CONFLICT/ORPHAN counts).

## Quality Checklist

- [ ] Every strategic pillar in the SPLN is traced to a roadmap phase
- [ ] Every roadmap phase is traced to backlog items
- [ ] Every backlog item is traced to a roadmap phase
- [ ] Date, priority, scope, and dependency consistency checked for each chain
- [ ] Gaps and conflicts are explicitly flagged with artefact references
- [ ] Report is saved and registered in `docs/manifest.json`

## Handoffs

- **To `/arckit:strategy-plan`** — pass the reconciliation report as input; update the SPLN if pillars are missing roadmap linkage.
- **To `/arckit:strategy-roadmap`** — pass the reconciliation report as input; update the SROAD if pillars are missing roadmap linkage.
- **To `/arckit:roadmap`** — pass the reconciliation report as input; update the roadmap if phases are missing backlog items.
- **To `/arckit:backlog`** — pass the reconciliation report as input; generate or update backlog items for phases with no items.
- **To `/arckit:traceability`** — pass the reconciliation report as input; build the full traceability matrix.
