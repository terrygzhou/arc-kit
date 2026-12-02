# Worked Example: Strategy Planner Chain — "Northwind Cloud Migration"

> **Guide Origin**: Official | **ArcKit Version**: 6.12.0 | **Companion to**: `docs/guides/flagship-strategy-workflow.md`

This is a concrete, end-to-end worked example of the flagship chain for a hypothetical initiative: **Northwind Traders — 3-year cloud migration** (project `002-northwind-cloud-migration`). It shows what each step produces, what the chain-status report looks like, and how the artifacts link. It is illustrative, not a real project — replace names, dates, and figures with your own.

## The initiative

- **Name**: Northwind Cloud Migration
- **Scope**: Migrate 14 legacy on-prem applications to a managed cloud platform over 3 years
- **Driver**: End-of-life support for the legacy platform in 2028; procurement deadline 2027
- **Stakeholders**: CIO (sponsor), CTO, Head of Infrastructure, Head of Security, 3 application owners

## Step 0 — Chain-status check (`/arckit:strategy-planner`)

The orchestrator runs first. It reads what exists and prints a chain-status report. For this initiative, on day one it reports:

| Step | Command | Artefact | Status |
|------|---------|----------|--------|
| 1. Architecture Strategy | `/arckit:strategy` | STRAT | ❌ missing |
| 2. Strategy Plan | `/arckit:strategy-plan` | SPLN | ❌ missing |
| 3. Architecture Roadmap | `/arckit:roadmap` | ROAD | ❌ missing |
| 4. ADR Lifecycle | `/arckit:adr-lifecycle` | ADR | ❌ missing |

**Verdict: RED** — no steps present. Hand off to `/arckit:strategy` first.

## Step 1 — Strategy Plan (`/arckit:strategy-plan`)

**Output**: `projects/002-northwind-cloud-migration/strategy-plan/ARC-002-SPLN-v1.0.md`

Excerpt (condensed):

| Field | Detail |
|-------|--------|
| **Vision** | A fully cloud-native application estate by Q4 2028, with zero on-prem dependencies |
| **Mission** | Migrate 14 applications to the managed cloud platform without service interruption |
| **Strategic Intent** | "Move the estate to cloud by 2028, with security and cost governance built in from day one" |
| **Stakeholder Alignment** | CIO (sponsor), CTO, Head of Infrastructure, Head of Security |

| # | Pillar | Measurable Outcome | Priority | Rationale |
|---|--------|--------------------|----------|-----------|
| 1 | Cloud-native estate | 14/14 apps on managed platform by Q4 2028 | Must | Legacy EOL 2028 |
| 2 | Security & compliance | 100% apps with cloud-native controls by Q2 2027 | Must | Regulatory + procurement |
| 3 | Cost governance | 30% TCO reduction by 2028 | Should | CIO mandate |
| 4 | Developer velocity | 25% faster deploy cycle by 2027 | Could | CTO aspiration |

| Pillar | Roadmap Phase / Milestone | Target Date |
|--------|--------------------------|-------------|
| 1 | Phase 1 (Q1 2027) — 4 pilot apps | 2027-03 |
| 2 | Phase 2 (Q3 2027) — security controls rollout | 2027-09 |
| 3 | Phase 3 (Q4 2028) — full estate | 2028-12 |

## Step 2 — ADM Phase Map (`/arckit:adm-phase-map`)

**Output**: `projects/002-northwind-cloud-migration/adm-phase-map/ARC-002-PHMAP-v1.0.md`

| Artefact | ADM Phase | Gap | Gate |
|----------|-----------|-----|------|
| SPLN | Preliminary + A | None — captured | Phase A gate: vision approved |
| STRAT | B | Missing — no target-state architecture | Phase B gate: target-state approved |
| ROAD | F | Missing — no phased delivery plan | Phase F gate: roadmap approved |
| ADR | G | Missing — no decisions recorded | Phase G gate: ADRs approved |

**Verdict**: Phase A done; B, F, G missing. The phase map is the audit checkpoint — it tells you exactly what is missing before you can proceed.

## Step 3 — Roadmap (`/arckit:roadmap`)

**Output**: `projects/002-northwind-cloud-migration/ARC-002-ROAD-v1.0.md`

| Phase | Timeline | Capability | Governance |
|-------|----------|------------|------------|
| Phase 1 | Q1 2027 | 4 pilot apps (low-risk) | Monthly steering |
| Phase 2 | Q3 2027 | Security controls + 5 more apps | Quarterly steering |
| Phase 3 | Q4 2028 | Full estate (14 apps) | Quarterly steering |

## Step 4 — Synthesis (`/arckit:strategy-roadmap`)

**Output**: `projects/002-northwind-cloud-migration/ARC-002-SROAD-v1.0.md` — executive synthesis of SPLN + ROAD for the CIO and steering committee.

## Step 5 — Reconciliation (`/arckit:strategy-reconcile`)

**Input**: SPLN + SROAD + ROAD + backlog.

**Output**: reconciliation report — pillar → phase → item chain, gaps, conflicts, orphan items.

Example finding:

> **Gap**: Pillar 3 (Cost governance, Should) has no roadmap milestone. Recommend adding a cost-governance milestone to Phase 2 or demoting the pillar to Could.

## Step 6 — ADR Lifecycle (`/arckit:adr-lifecycle`)

**Output**: ADRs for the key decisions — e.g. "Managed cloud platform selection" (ADR-006), "Security controls rollout approach" (ADR-007).

Each ADR follows the ADR-001..005 pattern: Context / Decision / Consequences / Auditability.

## Chain-status report (after all steps)

| Step | Command | Artefact | Status |
|------|---------|----------|--------|
| 1. Architecture Strategy | `/arckit:strategy` | STRAT | ✅ present |
| 2. Strategy Plan | `/arckit:strategy-plan` | SPLN | ✅ present |
| 3. Architecture Roadmap | `/arckit:roadmap` | ROAD | ✅ present |
| 4. ADR Lifecycle | `/arckit:adr-lifecycle` | ADR | ✅ present |

**Verdict: GREEN** — all four steps present and linked. Hand off to `/arckit:strategy-reconcile` for the final consistency check, then `/arckit:pages` to regenerate the dashboard.

## What this example demonstrates

1. **The chain is the differentiator** — each command is useful alone, but the chain (SPLN → PHMAP → ROAD → SROAD → SREC → ADR) is what makes the fork's strategy-planner value real.
2. **The phase map is the audit checkpoint** — it tells you exactly which ADM phases are covered and which are missing, before you commit to delivery.
3. **Reconciliation catches orphan pillars** — Pillar 3 had no roadmap milestone; the reconciliation step surfaces this before it becomes a delivery problem.
4. **Every step produces a versioned artifact** — SPLN, PHMAP, ROAD, SROAD, ADR — each with a revision history and a clear owner.

## How to use this as a template

1. Copy this file to `projects/<your-project>/worked-example.md` (or keep it as a reference).
2. Replace the initiative name, pillars, phases, and dates with your own.
3. Run `/arckit:strategy-planner` with your project ID — it will run the intake interview, check the chain, and point at the first missing step.
4. Follow the chain step by step, using this example as the shape of what each artifact should look like.
