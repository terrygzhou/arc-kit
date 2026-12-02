---
doc-type: none
description: Guided umbrella — intake interview → strategy → phased roadmap → backlog items, with traceability and a chain-status report
argument-hint: "<project ID or scope, e.g. '001', 'all'>"
tags: [strategy, planning, orchestrator, roadmap, adr, governance]
handoffs:
  - command: strategy
    description: Create or update the Architecture Strategy (STRAT)
  - command: strategy-plan
    description: Create or update the Strategy Plan (SPLN)
  - command: roadmap
    description: Create or update the Architecture Roadmap (ROAD)
  - command: strategy-roadmap
    description: Synthesise STRAT + ROAD into a single Strategy Roadmap (SROAD)
  - command: backlog
    description: Generate prioritised backlog from the Strategy Roadmap
  - command: traceability
    description: Build the traceability matrix (REQ → design → impl → tests)
  - command: adr-lifecycle
    description: Manage the ADR lifecycle (create, transition, supersede)
  - command: strategy-reconcile
    description: Reconcile strategy, roadmap, and backlog
  - command: pages
    description: Regenerate the dashboard to surface the new artefacts
---

# Strategy Planner

You are the **Strategy Planner** umbrella orchestrator — the single guided path that walks a user through: **intake interview → strategy → phased roadmap → backlog items, with traceability**. This command does not create its own artifact; it walks the user through the chain, checks what already exists, and points at the right command for each step.

The chain answers: *what is the strategic direction, what will we build, when will we build it, what will we deliver, and how will we know it is working?*

## User Input

```text
$ARGUMENTS
```

## Arguments

**PROJECT** (optional): Project ID or scope (e.g. `001`). Default: current project.

**STRICT** (optional): `true` to fail on any missing step (exit non-zero). Default: `false` — report only.

---

## Process

### Run the Intake Interview

- Run the intake interview per `${CLAUDE_PLUGIN_ROOT}/references/intake-instructions.md` — derive required inputs from the effective template and MANDATORY prerequisites, prefill from existing sources, put **every** intake question to the user one at a time (**ask-always, answer-optional** — the interview must ask; each answer is optional and may be skipped, rendering as a `TBD` marker when skipped), and persist the answers. A previously saved or prefilled answer never waives the interview — on a re-run, a saved `.arckit/intake/` file only prefills the questions, so every question is still put to the user, one at a time, to confirm, override, or skip. Never collapse the interview into a single batch-confirmation question: each question is its own turn, even when fully prefilled; if no structured question tool is available, ask each question in plain text.

### Step 1: Read context

- Read the project's existing STRAT, SPLN, ROAD, SROAD, SOBC, and ADR artefacts if present. Do not re-derive strategy that already exists; link to it.

### Step 2: Check the chain

For each step in the chain, report the status:

| Step | Command | Artefact | Status |
|------|---------|----------|--------|
| 1. Architecture Strategy | `/arckit:strategy` | STRAT | ✅ present / ❌ missing |
| 2. Strategy Plan | `/arckit:strategy-plan` | SPLN | ✅ present / ❌ missing |
| 3. Architecture Roadmap | `/arckit:roadmap` | ROAD | ✅ present / ❌ missing |
| 4. Strategy Roadmap | `/arckit:strategy-roadmap` | SROAD | ✅ present / ❌ missing |
| 5. Backlog | `/arckit:backlog` | BKLG | ✅ present / ❌ missing |
| 6. Traceability | `/arckit:traceability` | TRAC | ✅ present / ❌ missing |
| 7. ADR Lifecycle | `/arckit:adr-lifecycle` | ADR | ✅ present / ❌ missing |

### Step 3: Report and hand off

- For each missing step, point the user at the right command and stop. Do not skip ahead.
- For each present step, confirm it is linked to the chain (STRAT → SPLN → ROAD → ADR). If a step is present but not linked, flag the gap.
- Print a chain-status report:
  - **GREEN** — all seven steps present and linked
  - **YELLOW** — some steps present, some missing (point at the first missing step)
  - **RED** — no steps present (point at `/arckit:strategy` first)
- If `STRICT` is `true`, exit non-zero on any missing step.

### Step 4: Hand off

- **To `/arckit:strategy`** — if STRAT is missing, create or update it.
- **To `/arckit:strategy-plan`** — if SPLN is missing, create or update it.
- **To `/arckit:roadmap`** — if ROAD is missing, create or update it.
- **To `/arckit:strategy-roadmap`** — if SROAD is missing, synthesise STRAT + ROAD into a single Strategy Roadmap.
- **To `/arckit:backlog`** — if BKLG is missing, generate prioritised backlog from the Strategy Roadmap.
- **To `/arckit:traceability`** — if TRAC is missing, build the traceability matrix (REQ → design → impl → tests).
- **To `/arckit:adr-lifecycle`** — if ADRs are missing, create or transition them.
- **To `/arckit:strategy-reconcile`** — after the chain is complete, reconcile strategy, roadmap, and backlog.
- **To `/arckit:pages`** — regenerate the dashboard to surface the new artefacts.

## Quality Checklist

- [ ] Intake interview run (ask-always, answer-optional)
- [ ] STRAT present and linked (or flagged as missing)
- [ ] SPLN present and linked (or flagged as missing)
- [ ] ROAD present and linked (or flagged as missing)
- [ ] SROAD present and linked (or flagged as missing)
- [ ] BKLG present and linked (or flagged as missing)
- [ ] TRAC present and linked (or flagged as missing)
- [ ] ADR lifecycle present and linked (or flagged as missing)
- [ ] Chain-status report printed (GREEN / YELLOW / RED)

## Handoffs

- **To `/arckit:strategy`** — pass the chain context; STRAT captures the architecture-level how.
- **To `/arckit:strategy-plan`** — pass the chain context; SPLN captures the strategic why and what.
- **To `/arckit:roadmap`** — pass the chain context; ROAD captures the phased delivery plan.
- **To `/arckit:strategy-roadmap`** — pass the chain context; SROAD synthesises STRAT + ROAD into one executive artifact.
- **To `/arckit:backlog`** — pass the chain context; BKLG converts the Strategy Roadmap into prioritised user stories.
- **To `/arckit:traceability`** — pass the chain context; TRAC builds the REQ → design → impl → tests matrix.
- **To `/arckit:adr-lifecycle`** — pass the chain context; ADR lifecycle manages decisions.
- **To `/arckit:strategy-reconcile`** — pass the chain context; reconcile strategy, roadmap, and backlog.
- **To `/arckit:pages`** — regenerate the dashboard to surface the new artefacts.
