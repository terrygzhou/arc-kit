# Strategy Reconciliation

`/arckit:strategy-reconcile` reconciles the Strategy Plan (SPLN), Strategy Roadmap (SROAD), Architecture Roadmap (ROAD), and product backlog into a single consistency check. It answers: *does the backlog deliver what the roadmap promises, and does the roadmap deliver what the strategy plan intends?*

## When to use it

- After creating or updating the SPLN, SROAD, ROAD, or backlog artefacts
- Before a governance gate or investment review
- When you need to verify that strategic pillars trace to roadmap phases and backlog items

## What it does

1. Reads the SPLN, SROAD, ROAD, STRAT, and backlog artefacts
2. Builds the pillar → phase → item chain
3. Checks date, priority, scope, and dependency consistency for each chain
4. Reports PASS / GAP / CONFLICT / ORPHAN items
5. Saves the report to `projects/<id>/strategy-reconciliation/ARC-<ID>-SREC-v<VERSION>.md`

## Output

`projects/<id>/strategy-reconciliation/ARC-<ID>-SREC-v1.0.md` — single-instance, versioned.

## Relationship to other commands

| Command | Relationship |
|---------|-------------|
| `/arckit:strategy-plan` | SPLN is the strategic input; SREC checks consistency |
| `/arckit:strategy-roadmap` | SROAD is the synthesis; SREC checks consistency |
| `/arckit:roadmap` | ROAD is the phased delivery plan; SREC checks consistency |
| `/arckit:backlog` | Backlog is the sprint-ready output; SREC checks consistency |
| `/arckit:traceability` | SREC builds the pillar→phase→item chain; traceability builds the full matrix |
