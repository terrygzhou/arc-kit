# ADR-005: Strategy-Planner Orchestrator

> **Status**: Accepted | **Date**: 2026-12-02 | **Deciders**: Chief Engineer (fork maintainer)

## Context

ArcKit is a fork of `tractorjuice/arc-kit`. We deliberately diverge from upstream along five axes. The fifth is the strategy-planner orchestrator: the fork ships the pieces of a strategy flow — `strategy-plan` (SPLN), `strategy` (STRAT), `roadmap` (ROAD), `strategy-roadmap` (SROAD), `adr-lifecycle`, `strategy-reconcile` (SREC), and `traceability` — but no first-class command chains them into one guided "vision → pillars → roadmap → ADR lifecycle → reconciliation → traceability" flow. Today the user must manually chain 5–6 commands and remember the order.

This is a orchestration/packaging gap, not a content gap: each command is well-formed and independently useful. The missing piece is the chain.

## Decision

Ship `/arckit:strategy-planner` as a **thin orchestrator command** (`doc-type: none`, like `/arckit:build`) that:

1. Runs the intake interview (ask-always, answer-optional) to confirm scope, horizon, and which artifacts to produce.
2. Chains: `strategy-plan` → `strategy` (STRAT) → `roadmap`/`strategy-roadmap` → `adr-lifecycle` (record decisions) → `strategy-reconcile` → `traceability`.
3. Each step passes the prior artifact as input; the orchestrator never re-derives strategy.
4. Emits a single summary report (which artifacts were produced, which were skipped, what is missing).
5. Handoffs: `requirements` (from SROAD), `pages` (regenerate dashboard).

The orchestrator is a new divergence axis (a new command + a new workflow), not a new doc-type: it produces no `ARC-*` artefact of its own, so no `doc-types.mjs` / `pages.md` registration is required.

## Consequences

- **Positive**: one command runs the full strategy flow end-to-end; the chain order is enforced by the command, not by user memory; each step remains independently runnable and artefacts remain the source of truth.
- **Negative**: a new command surface to maintain; the orchestrator must stay thin (no strategy re-derivation) or it drifts into a second strategy command.
- **Mitigation**: the command delegates every artefact-producing step to the existing commands and passes artefacts as input; the orchestrator's body is prose instructions only, and the CI check (`scripts/check-divergence-adrs.py`) flags any new fork-divergence command that lacks a matching ADR.

## Auditability

- `plugins/arckit-claude/commands/strategy-planner.md` — the orchestrator command (frontmatter + chain definition).
- `docs/adr/ADR-005-strategy-planner.md` — this ADR.
- `scripts/check-divergence-adrs.py` — CI gate that flags any command tagged `fork-divergence` without a matching ADR in `docs/adr/`.
- `plugins/arckit-claude/config/guide-groups.mjs` — registration of the command in the command set.
