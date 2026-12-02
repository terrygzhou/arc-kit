# Strategy Plan Guide

The Strategy Plan (SPLN) is the strategic-level artifact that defines vision, pillars, portfolio alignment, prioritization, roadmap linkage, risks, and governance for an initiative. It is distinct from the Architecture Strategy (STRAT), which captures the current-state/target-state architecture and gap analysis.

## When to Use

- At the start of a transformation program or major initiative
- When you need to define strategic pillars before committing to architecture
- When you need to link strategic intent to roadmap phases and milestones

## What It Contains

- Vision & Mission (explicit, stakeholder-aligned)
- Strategic Pillars / Objectives (measurable outcomes, MoSCoW priority, rationale) — each pillar carries a stable ID (`P-1`, `P-2`, ...)
- Requirements Traceability (pillar → requirement IDs, coverage target)
- Portfolio Alignment (pillar → product/capability → owner)
- Prioritization (pillar → priority → rationale → dependencies)
- Roadmap Linkage (pillar → phase/milestone → target date)
- Risks & Dependencies (impact, mitigation, owner)
- Governance (owner, review cadence, decision rights, review date)

## How to Create

```bash
/arckit:strategy-plan <project ID>
```

## Relationship to Other Artifacts

| Artifact | Relationship |
|----------|-------------|
| STRAT (Architecture Strategy) | SPLN is the strategic input; STRAT captures the architecture-level how |
| ROAD (Roadmap) | SPLN is the strategic input; ROAD captures the phased delivery plan |
| SOBC (Strategic Outline Business Case) | SPLN aligns with SOBC's strategic intent |
| ADR | SPLN does not make decisions; ADRs record decisions |
| REQ (Requirements) | SPLN is the strategic input; every requirement declares its pillar (`**Pillar**: P-x`) |
| TRAC (Traceability Matrix) | SPLN pillars anchor the matrix's Pillar ID column and Pillar Coverage table |

## Quality Checklist

- [ ] Vision and mission are explicit and traceable to stakeholder goals
- [ ] Strategic pillars/objectives are defined with measurable outcomes
- [ ] Portfolio alignment: each pillar maps to a product or capability
- [ ] Prioritization: pillars carry priority and rationale
- [ ] Roadmap linkage: each pillar traces to a roadmap phase or milestone
- [ ] Requirements traceability: each pillar maps to at least one requirement ID; every requirement declares its pillar
- [ ] Risks and dependencies called out with mitigation
- [ ] Governance: owner, review cadence, and decision rights defined
