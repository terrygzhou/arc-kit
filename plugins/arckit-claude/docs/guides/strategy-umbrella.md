# Strategy Umbrella Playbook

> **Guide Origin**: Official | **ArcKit Version**: [VERSION]

`/arckit:strategy-umbrella` is the guided umbrella command for the **enterprise architecture and strategy planner** objective. It walks a user through the full strategy chain in one session: **intake interview → strategy → phased roadmap → backlog items → traceability**, with traceability across every step.

It is not a new artifact type. It is a guided sequence that chains the existing commands and keeps the chain traceable.

---

## Purpose

Most enterprise architecture initiatives produce multiple strategic artifacts: principles, stakeholder analysis, architecture strategy, roadmap, backlog, and traceability matrix. New users should not have to know which command to run, in what order, or how the artifacts connect.

The `/arckit:strategy-umbrella` command **guides** the user through the full chain:

- Runs the intake interview to gather project context
- Presents a guided plan for the strategy chain
- Walks the user through each step, checking prerequisites
- Verifies each artifact after the user runs the command
- Reports the chain status and any gaps

---

## Inputs

| Artifact | Requirement | What It Provides |
|----------|-------------|------------------|
| Architecture Principles | **MANDATORY** | Decision framework, technology standards |
| Stakeholder Analysis | **MANDATORY** | Business drivers, goals, measurable outcomes |
| Architecture Strategy | Recommended | Vision, themes, key decisions, investment envelope |
| Architecture Roadmap | Recommended | Timeline, phases, milestones, capability evolution |
| Business Motivation Model | Optional | Strategic themes, outcomes → goals → objectives → measures ladder |
| Strategic Business Case (SOBC) | Optional | Investment figures, ROI, benefits |
| Wardley Maps | Optional | Build vs buy decisions, technology evolution |
| Risk Register | Optional | Strategic risks, mitigations |

> **Note**: The umbrella will STOP if principles or stakeholders are missing. The strategy and roadmap are recommended — if either is missing, the umbrella points the user at `/arckit:strategy` or `/arckit:roadmap` first.

---

## Command

```bash
/arckit:strategy-umbrella <project ID or initiative>
```

Outputs: Console only (no file created). The umbrella presents a guided plan and walks the user through the chain.

CLI equivalent (prints the same guided plan):

```bash
arckit strategy <project ID> [--horizon 3-year] [--goal traceability]
```

---

## The Guided Chain

```text
PRIN + STKE → STRAT → ROAD → BKLG → TRAC
```

| Step | Command | Output | Prerequisites |
|------|---------|--------|---------------|
| 1 | `/arckit:strategy` | `ARC-{P}-STRAT-v1.0.md` | PRIN + STKE (mandatory) |
| 2 | `/arckit:roadmap` | `ARC-{P}-ROAD-v1.0.md` | PRIN + STKE + STRAT (recommended) |
| 3 | `/arckit:backlog` | `ARC-{P}-BKLG-v1.0.md` | ROAD + STRAT (recommended) |
| 4 | `/arckit:traceability` | `ARC-{P}-TRAC-v1.0.md` | STRAT + ROAD + backlog (recommended) |

---

## What Happens

1. **Intake interview** — the umbrella asks the user for project identity, current stage, horizon, primary goal, and traceability requirement. Each question is asked one at a time (ask-always, answer-optional).
2. **Guided plan** — the umbrella presents the sequence of commands, the expected outputs, the prerequisites, and the traceability chain.
3. **Step-by-step walkthrough** — for each step, the umbrella checks prerequisites, presents the exact command, confirms with the user, and verifies the artifact after the user runs it.
4. **Chain report** — after the walkthrough, the umbrella reports the chain status (✅ / ⚠️), the traceability chain, any gaps, and the next steps.

---

## When To Use It

- **New users** who need to understand the strategy chain and how the artifacts connect.
- **Greenfield projects** where you want a guided path from intake to traceability.
- **Existing projects** where you want to verify the chain is complete and traceable.

## When Not To Use It

- **Existing projects with artifacts already on disk** — run `/arckit:navigator` first to see what is missing rather than regenerating.
- **Token-constrained sessions** — the full chain can run dozens of commands. Use the Claude Code session default, normally Claude Sonnet 5, and move to Claude Fable 5 only where your tenant exposes it and the work justifies the higher tier.

---

## Follow-On Commands

| Command | Purpose |
|---------|---------|
| `/arckit:strategy` | Generate the architecture strategy (STRAT) |
| `/arckit:roadmap` | Generate the phased architecture roadmap (ROAD) |
| `/arckit:backlog` | Generate the product backlog from the roadmap |
| `/arckit:traceability` | Build the full traceability matrix |
| `/arckit:strategy-roadmap` | Synthesise strategy + roadmap into one executive artifact |
| `/arckit:strategy-reconcile` | Reconcile SPLN/SROAD/ROAD/STRAT/backlog for consistency |

---

## UK Government Context

For UK Government projects, the umbrella will use:

- **Financial year notation**: FY 2024/25, FY 2025/26
- **GDS Service Standard**: Discovery/Alpha/Beta/Live phases
- **TCoP alignment**: Technology Code of Practice references
- **Spending Review**: SR period alignment
- **G-Cloud/DOS**: Procurement route references

---

## Output Example

```text
## Strategy Umbrella — Chain Report

**Project**: 001-nhs-appointment
**Horizon**: 3-year (UK FY)

### Chain status
- ✅ Strategy (STRAT): ARC-001-STRAT-v1.0.md
- ✅ Roadmap (ROAD): ARC-001-ROAD-v1.0.md
- ⚠️ Backlog (BKLG): not started — run `/arckit:backlog 001`
- ⚠️ Traceability (TRAC): not started — run `/arckit:traceability 001`

### Traceability chain
PRIN + STKE → STRAT ✅ → ROAD ✅ → BKLG ⚠️ → TRAC ⚠️

### Gaps
- Backlog: run `/arckit:backlog 001`
- Traceability: run `/arckit:traceability 001`

### Next steps
1. `/arckit:backlog 001` — generate the product backlog from the roadmap
2. `/arckit:traceability 001` — build the full traceability matrix
```
