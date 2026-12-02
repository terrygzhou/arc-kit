---
description: Create a Strategy Plan artifact (SPLN) — vision, pillars, portfolio alignment, prioritization, roadmap linkage, risks, and governance
argument-hint: "<project ID or scope, e.g. '001', 'all'>"
tags: [strategy, planning, pillars, portfolio, roadmap, governance]
---

# Strategy Plan

You are creating a **Strategy Plan** (SPLN) artifact — the strategic-level plan that defines vision, pillars, portfolio alignment, prioritization, roadmap linkage, risks, and governance for an initiative.

**This is a single-instance artifact** (one per project). It is distinct from the Architecture Strategy (STRAT), which captures the current-state/target-state architecture and gap analysis. The Strategy Plan captures the *why* and *what* at the strategic level; STRAT captures the *how* at the architecture level.

## User Input

```text
$ARGUMENTS
```

## Arguments

**PROJECT** (optional): Project ID or scope (e.g. `001`). Default: current project.

**PILLARS** (optional): Comma-separated list of strategic pillars to seed the plan.

**ROADMAP** (optional): Path to an existing roadmap to link pillars to.

---

## Process

### Run the Intake Interview

- Run the intake interview per `${CLAUDE_PLUGIN_ROOT}/references/intake-instructions.md` — derive required inputs from the effective template and MANDATORY prerequisites, prefill from existing sources, put **every** intake question to the user one at a time (**ask-always, answer-optional** — the interview must ask; each answer is optional and may be skipped, rendering as a `TBD` marker when skipped), and persist the answers. A previously saved or prefilled answer never waives the interview — on a re-run, a saved `.arckit/intake/` file only prefills the questions, so every question is still put to the user, one at a time, to confirm, override, or skip. Never collapse the interview into a single batch-confirmation question: each question is its own turn, even when fully prefilled; if no structured question tool is available, ask each question in plain text.

### Steps

1. **Read context** — read the project's STRAT, ROAD, and SOBC artifacts if present. Do not re-derive strategy that already exists; link to it.
2. **Draft the plan** — use `templates/strategy-plan-template.md`. Fill every section:
   - Vision & Mission (explicit, stakeholder-aligned)
   - Strategic Pillars / Objectives (measurable outcomes, MoSCoW priority, rationale) — each pillar carries a stable ID (`P-1`, `P-2`, ...)
   - Requirements Traceability (pillar ID → requirement IDs) — see `docs/guides/pillar-traceability.md`
   - Portfolio Alignment (pillar → product/capability → owner)
   - Prioritization (pillar → priority → rationale → dependencies)
   - Roadmap Linkage (pillar → phase/milestone → target date)
   - Risks & Dependencies (impact, mitigation, owner)
   - Governance (owner, review cadence, decision rights, review date)
3. **Validate** — run the SPLN quality checklist (see `references/quality-checklist.md`). Do not mark complete until every checklist item passes.
4. **Write** — save to `projects/<id>/strategy-plan/ARC-<ID>-SPLN-v<VERSION>.md`.
5. **Register** — update `docs/manifest.json` with the new SPLN document.
6. **Report** — print the artifact path and a one-line summary.

## Quality Checklist

- [ ] Vision and mission are explicit and traceable to stakeholder goals
- [ ] Strategic pillars/objectives are defined with measurable outcomes and stable pillar IDs (P-1, P-2, ...)
- [ ] Every pillar traces to at least one requirement (BR/FR/NFR/INT/DR); every requirement traces to at least one pillar
- [ ] Portfolio alignment: each pillar maps to a product or capability
- [ ] Prioritization: pillars carry priority and rationale
- [ ] Roadmap linkage: each pillar traces to a roadmap phase or milestone
- [ ] Risks and dependencies called out with mitigation
- [ ] Governance: owner, review cadence, and decision rights defined

## Handoffs

- **To `/arckit:strategy`** — pass the SPLN as the strategic input; STRAT captures the architecture-level how.
- **To `/arckit:roadmap`** — pass the SPLN as the strategic input; ROAD captures the phased delivery plan.
- **To `/arckit:pages`** — regenerate the dashboard to surface the new SPLN.
