# Flagship Workflow: Strategy Plan → ADM Phase Map → Roadmap

> **Guide Origin**: Official | **ArcKit Version**: 6.12.0

This is the flagship end-to-end workflow for the Arckit fork (enterprise architecture and strategy planner). It chains three commands into a single guided path that takes an initiative from strategic intent to a phased delivery plan, with TOGAF ADM phase traceability throughout.

## Why this chain

Each command is individually useful, but the fork's differentiating value is the **chain**: strategy intent → phase-mapped architecture → phased roadmap. The chain answers, in order:

1. **What are we trying to achieve?** (Strategy Plan)
2. **Where does this land in the TOGAF ADM?** (ADM Phase Map)
3. **How do we deliver it?** (Roadmap)

## The chain

```mermaid
graph TD
    A[/arckit:strategy-plan/] -->|SPLN: vision, pillars, portfolio alignment, prioritisation, roadmap linkage| B[/arckit:adm-phase-map/]
    B -->|PHMAP: artefacts → ADM phases, gaps, gates| C[/arckit:roadmap/]
    C -->|ROAD: multi-year timeline, capability evolution, governance| D[/arckit:strategy-roadmap/]
    D -->|SROAD: executive synthesis| E[/arckit:strategy-reconcile/]
    E -->|SREC: pillar → phase → item consistency check| F[/arckit:backlog/]
    F -->|backlog items| G[/arckit:plan/]
```

### Step 1 — Strategy Plan (`/arckit:strategy-plan`)

**Input**: project ID or scope; optional pillars; optional existing roadmap to link.

**Output**: `projects/<id>/strategy-plan/ARC-<ID>-SPLN-v<VERSION>.md` — vision & mission, strategic pillars (measurable outcomes, MoSCoW priority), portfolio alignment, prioritisation, roadmap linkage, risks & dependencies, governance.

**Why first**: the Strategy Plan is the strategic source of truth. It captures the *why* and *what*; the Architecture Strategy (STRAT) captures the *how*. Do not re-derive strategy here — link to STRAT / SOBC / PRIN / STKE where they exist.

### Step 2 — ADM Phase Map (`/arckit:adm-phase-map`)

**Input**: project ID or scope; optional ADM phase focus.

**Output**: `projects/<id>/adm-phase-map/ARC-<ID>-PHMAP-v<VERSION>.md` — artefact → ADM phase mapping (Preliminary → A → B → C → D → E → F → G → H), gaps per phase, phase-transition gates.

**Why second**: the phase map is a read-and-report command that validates the Strategy Plan against TOGAF ADM. It answers: which artefacts belong to which phase, what is missing, and what gates must pass before the next phase begins. It is the audit checkpoint between strategy intent and delivery planning.

### Step 3 — Roadmap (`/arckit:roadmap`)

**Input**: project ID or initiative; optional multi-year scope.

**Output**: `projects/<id>/ARC-<ID>-ROAD-v<VERSION>.md` — multi-year timeline, capability evolution, governance cycles.

**Why third**: the roadmap is the delivery plan. It consumes the Strategy Plan's pillars and the ADM Phase Map's phase gates, and produces the phased delivery plan. It is the artifact that feeds backlog and detailed planning.

### Step 4 — Synthesis (`/arckit:strategy-roadmap`)

**Input**: project ID; STRAT + ROAD artifacts.

**Output**: `projects/<id>/ARC-<ID>-SROAD-v1.0.md` — executive synthesis of strategy and roadmap.

### Step 5 — Reconciliation (`/arckit:strategy-reconcile`)

**Input**: project ID; SPLN + SROAD + ROAD + backlog.

**Output**: reconciliation report — pillar → phase → item chain, gaps, conflicts, orphan items.

## Artifact flow

| Step | Command | Artifact | Type |
|------|---------|----------|------|
| 1 | `/arckit:strategy-plan` | `ARC-<ID>-SPLN-v<VERSION>.md` | SPLN (single-instance) |
| 2 | `/arckit:adm-phase-map` | `ARC-<ID>-PHMAP-v<VERSION>.md` | PHMAP (single-instance) |
| 3 | `/arckit:roadmap` | `ARC-<ID>-ROAD-v<VERSION>.md` | ROAD |
| 4 | `/arckit:strategy-roadmap` | `ARC-<ID>-SROAD-v1.0.md` | SROAD (single-instance) |
| 5 | `/arckit:strategy-reconcile` | reconciliation report | read-and-report |

## Prerequisites and gates

- **PRIN** (Architecture Principles) — mandatory for roadmap; STOP if missing.
- **STKE** (Stakeholder Analysis) — mandatory for strategy-roadmap; STOP if missing.
- **STRAT** — recommended for strategy-roadmap; point at `/arckit:strategy` if missing.
- **SOBC** — optional; investment figures and ROI.
- **WARD** — optional; build vs buy positioning.
- **RISK** — optional; strategic risks.

## Handoffs

- `strategy-plan` → `adm-phase-map` (via `handoffs` in `adm-phase-map.md`)
- `adm-phase-map` → `strategy-plan`, `strategy-roadmap`, `roadmap`, `pages`
- `roadmap` → `backlog`, `plan`
- `strategy-roadmap` → `requirements`, `plan`, `backlog`, `traceability`
- `strategy-reconcile` → `strategy-plan`, `strategy-roadmap`, `roadmap`, `backlog`, `traceability`

## Why this is the flagship workflow

1. **It is the only chain that goes from strategy intent to delivery plan with TOGAF ADM phase traceability.** No other chain in the repo does this end-to-end.
2. **It is the fork's differentiating value.** The upstream tractorjuice/arc-kit has the commands; the fork's value is the documented chain.
3. **It is auditable.** Each step produces a versioned artifact; the ADM Phase Map provides the phase-gate audit trail; the reconciliation step provides the consistency check.
4. **It is the natural entry point for the BYO-LLM and ArchiMate divergence axes.** The chain is the workflow that benefits most from BYO-LLM (any OpenAI-compatible endpoint) and from ArchiMate layer views (one view per ADM phase).

## Worked example

A concrete, end-to-end walkthrough of this chain — "Northwind Cloud Migration", a hypothetical 3-year cloud migration — is at [flagship-strategy-workflow-worked-example.md](flagship-strategy-workflow-worked-example.md). It shows what each step produces, the chain-status report at each stage, and how the artifacts link.
