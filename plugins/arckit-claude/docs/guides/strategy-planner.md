# Strategy Planner Guide

> **Guide Origin:** Core
> **Status:** Beta
> **Command:** `/arckit:strategy-planner`

The Strategy Planner is the single guided path that walks a user through: **intake interview → strategy → phased roadmap → backlog items, with traceability**. It does not create its own artifact — it walks the user through the chain, checks what already exists, and points at the right command for each step.

## When to use it

- Starting a new initiative and you want the full strategy-planner flow in one guided path
- Checking whether an existing project has a complete strategy chain (GREEN / YELLOW / RED)
- Handing off to the right command for the first missing step

## Syntax

```text
/arckit:strategy-planner <project ID or scope> [STRICT]
```

- **PROJECT** (optional): Project ID or scope (e.g. `001`). Default: current project.
- **STRICT** (optional): `true` to fail on any missing step (exit non-zero). Default: `false` — report only.

## The chain

| Step | Command | Artefact |
|------|---------|----------|
| 1. Architecture Strategy | `/arckit:strategy` | STRAT |
| 2. Strategy Plan | `/arckit:strategy-plan` | SPLN |
| 3. Architecture Roadmap | `/arckit:roadmap` | ROAD |
| 4. Strategy Roadmap | `/arckit:strategy-roadmap` | SROAD |
| 5. Backlog | `/arckit:backlog` | BKLG |
| 6. Traceability | `/arckit:traceability` | TRAC |
| 7. ADR Lifecycle | `/arckit:adr-lifecycle` | ADR |

## How it works

1. **Intake interview** — runs per `references/intake-instructions.md` (ask-always, answer-optional).
2. **Read context** — reads existing STRAT, SPLN, ROAD, SROAD, SOBC, and ADR artefacts.
3. **Check the chain** — reports the status of each step (✅ present / ❌ missing).
4. **Report and hand off** — prints a chain-status report (GREEN / YELLOW / RED) and points at the first missing step.

## Handoffs

- **To `/arckit:strategy`** — if STRAT is missing, create or update it.
- **To `/arckit:strategy-plan`** — if SPLN is missing, create or update it.
- **To `/arckit:roadmap`** — if ROAD is missing, create or update it.
- **To `/arckit:strategy-roadmap`** — if SROAD is missing, synthesise STRAT + ROAD into a single Strategy Roadmap.
- **To `/arckit:backlog`** — if BKLG is missing, generate prioritised backlog from the Strategy Roadmap.
- **To `/arckit:traceability`** — if TRAC is missing, build the traceability matrix (REQ → design → impl → tests).
- **To `/arckit:adr-lifecycle`** — if ADRs are missing, create or transition them.
- **To `/arckit:strategy-reconcile`** — after the chain is complete, reconcile strategy, roadmap, and backlog.
- **To `/arckit:pages`** — regenerate the dashboard to surface the new artefacts.

## Related commands

- `/arckit:strategy` — Architecture Strategy (STRAT)
- `/arckit:strategy-plan` — Strategy Plan (SPLN)
- `/arckit:roadmap` — Architecture Roadmap (ROAD)
- `/arckit:strategy-roadmap` — Strategy Roadmap (SROAD)
- `/arckit:backlog` — Product Backlog (BKLG)
- `/arckit:traceability` — Traceability Matrix (TRAC)
- `/arckit:adr-lifecycle` — ADR lifecycle management
- `/arckit:strategy-reconcile` — reconcile strategy, roadmap, and backlog
