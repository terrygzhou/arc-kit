# ADR-005: Strategy-Planner Orchestrator — Thin `doc-type: none` Command

> **Status**: Accepted | **Date**: 2026-12-02 | **Deciders**: Chief Engineer (fork maintainer)

## Context

ArcKit is a fork of `tractorjuice/arc-kit`. The fork has the pieces of a strategy-planner flow — `strategy-plan` (SPLN), `strategy` (STRAT), `strategy-roadmap` (SROAD), `roadmap` (ROAD), `strategy-reconcile` (SREC), `adr-lifecycle`, and `traceability` — but no first-class orchestrator that chains them into one guided flow. The user must manually chain 5–6 commands and remember the order.

The four existing divergences (conversational intake, standards plugins, BYO-LLM, ArchiMate) each have a matching ADR (ADR-001..004). The strategy-planner orchestrator is a fifth divergence axis — a new command + a new workflow — and has no ADR.

## Decision

Add `/arckit:strategy-planner` — a thin orchestrator command (`doc-type: none`, like `/arckit:build`) that:

1. Runs the intake interview (ask-always, answer-optional) to confirm scope, horizon, and which artifacts to produce.
2. Chains: `strategy-plan` → `strategy` (STRAT) → `roadmap`/`strategy-roadmap` → `adr-lifecycle` (record decisions) → `strategy-reconcile` → `traceability`.
3. Each step passes the prior artifact as input; the orchestrator never re-derives strategy.
4. Emits a single summary report (which artifacts were produced, which were skipped, what's missing).
5. Handoffs: `requirements` (from SROAD), `pages` (regenerate dashboard).

The orchestrator is `doc-type: none` — it does not create its own artifact. It is a read-and-report command that checks what already exists and points at the first missing step.

## Consequences

- **Positive**: the strategy-planner flow is one guided path, not 5–6 manual commands; the chain is auditable (GREEN/YELLOW/RED status report); the orchestrator is a single entry point for the strategy-planner angle of the fork.
- **Negative**: one more command in the surface area; the orchestrator is a thin wrapper, not a new source of truth.
- **Mitigation**: the orchestrator never re-derives strategy — it links to the existing commands and reports what is missing.

## Auditability

- `plugins/arckit-claude/commands/strategy-planner.md` (the orchestrator command)
- `docs/adr/ADR-005-strategy-planner-orchestrator.md` (this ADR)
- `docs/guides/strategy-planner.md` (the guide)
- `docs/llms.txt` (the llms.txt entry)
- `docs/guides.html` (the guides.html entry)

## Evidence

- `plugins/arckit-claude/commands/strategy-planner.md`
- `plugins/arckit-claude/commands/strategy-plan.md` (SPLN)
- `plugins/arckit-claude/commands/strategy.md` (STRAT)
- `plugins/arckit-claude/commands/roadmap.md` (ROAD)
- `plugins/arckit-claude/commands/strategy-roadmap.md` (SROAD)
- `plugins/arckit-claude/commands/strategy-reconcile.md` (SREC)
- `plugins/arckit-claude/commands/adr-lifecycle.md` (ADR lifecycle)
- `plugins/arckit-claude/commands/traceability.md` (traceability)
