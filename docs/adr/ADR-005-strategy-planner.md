# ADR-005: Strategy-Planner Orchestrator

> **Status**: Accepted | **Date**: 2026-12-02 | **Deciders**: Chief Engineer (fork maintainer)

## Context

ArcKit is a fork of `tractorjuice/arc-kit`. We deliberately diverge from upstream along five axes. The fifth is the strategy-planner orchestrator: the fork ships the pieces of a strategy flow — `strategy-plan` (SPLN), `strategy` (STRAT), `strategy-roadmap` (SROAD), `roadmap` (ROAD), `strategy-reconcile` (SREC), `adr-lifecycle`, and `traceability` — as separate commands with handoffs, but nothing chains them into one guided "vision → pillars → roadmap → ADR lifecycle → consistency check → traceability" flow. Today the user must manually chain 5–6 commands and remember the order.

## Decision

Ship a new thin orchestrator command `/arckit:strategy-planner` (`doc-type: none`, like `/arckit:build`) that:

1. Runs the intake interview (ask-always, answer-optional) to confirm scope, horizon, and which artifacts to produce.
2. Chains: `strategy-plan` → `strategy` (STRAT) → `roadmap`/`strategy-roadmap` → `adr-lifecycle` (record decisions) → `strategy-reconcile` → `traceability`.
3. Each step passes the prior artifact as input; the orchestrator never re-derives strategy.
4. Emits a single summary report (which artifacts were produced, which were skipped, what is missing).
5. Handoffs: `requirements` (from SROAD), `pages` (regenerate dashboard).

The orchestrator is a new divergence axis (a new command + a new workflow) and therefore ships with this ADR, following the ADR-001..004 pattern. It is `doc-type: none` — it produces no `ARC-*` artefact — so no `doc-types.mjs` / `pages.md` registration is required.

## Consequences

- **Positive**: one guided flow for the full strategy lifecycle; the 5–6 commands stay independently usable; the orchestrator is a thin wrapper, not a new source of truth.
- **Negative**: a new command surface to maintain; the chain order is duplicated in the orchestrator body (mitigated by the handoffs contract and the reconciliation step).
- **Mitigation**: the orchestrator never re-derives strategy — it delegates to the underlying commands and passes artifacts forward, so the underlying commands remain the source of truth.

## Evidence

- `plugins/arckit-claude/commands/strategy-planner.md`
- `plugins/arckit-claude/commands/strategy-plan.md`, `strategy.md`, `strategy-roadmap.md`, `roadmap.md`, `strategy-reconcile.md`, `adr-lifecycle.md`, `traceability.md`
- `docs/adr/ADR-001-conversational-intake.md`, `ADR-002-standards-command-sets.md`, `ADR-003-byo-llm.md`, `ADR-004-archimate-alongside-mermaid.md` (the four prior divergence axes)
