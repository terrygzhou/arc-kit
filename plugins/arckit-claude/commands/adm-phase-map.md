---
description: Map artefacts to TOGAF ADM phases — which artefacts belong to which ADM phase, with gaps and phase-transition gates
argument-hint: "<project ID or scope, e.g. '001', 'all'>"
tags: [architecture, togaf, adm, phase-mapping, traceability]
handoffs:
  - command: strategy-plan
    description: Create or update the Strategy Plan
  - command: strategy-roadmap
    description: Create or update the Strategy Roadmap
  - command: roadmap
    description: Create or update the Architecture Roadmap
  - command: pages
    description: Regenerate the dashboard
---

# ADM Phase Map

You are helping an enterprise architect **map artefacts to TOGAF ADM phases**. This command answers: *which artefacts belong to which ADM phase, what is missing for each phase, and what gates must pass before the next phase begins?*

This is a **read-and-report** command — it does not create or modify artefacts. It reads the project's artefacts and the TOGAF ADM phase definitions, then produces a phase-mapping report.

## User Input

```text
$ARGUMENTS
```

## Arguments

**PROJECT** (optional): Project ID or scope (e.g. `001`). Default: current project.

**PHASE** (optional): Specific ADM phase to focus on (e.g. `A`, `B`, `C`). Default: all phases.

---

## ADM Phase Definitions

| Phase | Name | Key Artefacts |
|-------|------|---------------|
| Preliminary | Preliminary | Architecture Vision (ARCH-VISION), ADM phase scope |
| A | Architecture Vision | Architecture Vision, Stakeholder Analysis (STKE), Principles (PRIN) |
| B | Business Architecture | Business Capability Map (BCM), Business Architecture (BARC) |
| C | Information Systems Architecture | Data Architecture (DARC), Application Architecture (AARC) |
| D | Technology Architecture | Technology Architecture (TARC) |
| E | Opportunities & Solutions | Gap Analysis (GAP), Transition Architecture (TRN), Solution Architecture |
| F | Migration Planning | Migration Plan (MIG), Transition Architecture (TRN) |
| G | Implementation Governance | Architecture Repository (ARC-REPO), Architecture Change Request (ADR-CHG) |
| H | Architecture Change Management | Architecture Change Request (ADR-CHG), Architecture Repository (ARC-REPO) |

## Process

### Run the Intake Interview

- Run the intake interview per `${CLAUDE_PLUGIN_ROOT}/references/intake-instructions.md` — derive required inputs from the effective template and MANDATORY prerequisites, prefill from existing sources, put **every** intake question to the user one at a time (**ask-always, answer-optional** — the interview must ask; each answer is optional and may be skipped, rendering as a `TBD` marker when skipped), and persist the answers. A previously saved or prefilled answer never waives the interview — on a re-run, a saved `.arckit/intake/` file only prefills the questions, so every question is still put to the user, one at a time, to confirm, override, or skip. Never collapse the interview into a single batch-confirmation question: each question is its own turn, even when fully prefilled; if no structured question tool is available, ask each question in plain text.

### Steps

1. **Read context** — read the project's artefacts (PRIN, STKE, BCM, BARC, DARC, AARC, TARC, GAP, TRN, MIG, ARC-REPO, ADR-CHG, ARCH-VISION) if present. Do not re-derive artefacts; link to what exists.
2. **Map artefacts to phases** — for each ADM phase, list:
   - Artefacts present (with paths)
   - Artefacts missing (with the command that creates them)
   - Gate criteria: what must pass before the next phase begins
3. **Check phase transitions** — for each phase boundary, check:
   - Does the previous phase's gate pass? (e.g., Architecture Vision approved before Business Architecture)
   - Are there artefacts that belong to a later phase but are present in an earlier phase? (out-of-order artefacts)
   - Are there artefacts that are missing but required for the current phase?
4. **Report** — print a phase-mapping report with:
   - Per-phase: artefacts present / missing / gate status
   - Phase-transition gates: PASS / FAIL / BLOCKED
   - Out-of-order artefacts: artefacts present in an earlier phase than they belong to
   - Missing critical artefacts: artefacts required for the current phase that are absent
5. **Write** — save the report to `projects/<id>/adm-phase-map/ARC-<ID>-PHMAP-v<VERSION>.md` (single-instance, versioned).
6. **Report** — print the report path and a one-line summary (phases complete / incomplete / blocked).

## Quality Checklist

- [ ] Every ADM phase is accounted for (Preliminary through H)
- [ ] Every artefact is mapped to its ADM phase
- [ ] Gate criteria are checked for each phase boundary
- [ ] Out-of-order artefacts are flagged
- [ ] Missing critical artefacts are flagged with the command that creates them
- [ ] Report is saved and registered in `docs/manifest.json`

## Handoffs

- **To `/arckit:strategy-plan`** — pass the phase-map report as input; create or update the Strategy Plan.
- **To `/arckit:strategy-roadmap`** — pass the phase-map report as input; create or update the Strategy Roadmap.
- **To `/arckit:roadmap`** — pass the phase-map report as input; create or update the Architecture Roadmap.
- **To `/arckit:pages`** — regenerate the dashboard to surface the new phase-map report.
