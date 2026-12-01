# ADM Phase Map

`/arckit:adm-phase-map` maps artefacts to TOGAF ADM phases — which artefacts belong to which phase, what is missing for each phase, and what gates must pass before the next phase begins.

## When to use it

- After creating artefacts in a TOGAF ADM engagement
- Before a phase transition or governance gate
- When you need to verify that artefacts are present and in the right phase

## What it does

1. Reads the project's artefacts (PRIN, STKE, BCM, BARC, DARC, AARC, TARC, GAP, TRN, MIG, ARC-REPO, ADR-CHG, ARCH-VISION)
2. Maps each artefact to its ADM phase (Preliminary through H)
3. Checks gate criteria for each phase boundary
4. Flags out-of-order artefacts and missing critical artefacts
5. Saves the report to `projects/<id>/adm-phase-map/ARC-<ID>-PHMAP-v<VERSION>.md`

## Output

`projects/<id>/adm-phase-map/ARC-<ID>-PHMAP-v1.0.md` — single-instance, versioned.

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

## Relationship to other commands

| Command | Relationship |
|---------|-------------|
| `/arckit:adm-preliminary` | Creates the Architecture Vision artefact (TOGAF ADM plugin) |
| `/arckit:architecture-repository` | Creates the Architecture Repository (TOGAF ADM plugin) |
| `/arckit:architecture-change` | Creates an Architecture Change Request (TOGAF ADM plugin) |
| `/arckit:strategy-plan` | Creates or updates the Strategy Plan |
| `/arckit:strategy-roadmap` | Creates or updates the Strategy Roadmap |
| `/arckit:roadmap` | Creates or updates the Architecture Roadmap |
| `/arckit:pages` | Regenerates the dashboard |
