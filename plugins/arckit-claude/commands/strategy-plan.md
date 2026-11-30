---
description: Strategy planner umbrella — chain intake → maturity → Wardley → roadmap into a single guided flow
argument-hint: "<project ID or initiative, e.g. '001', 'cloud-first strategy'>"
tags: [strategy-plan, strategy, planning, umbrella]
effort: max
handoffs:
  - command: maturity-model
    description: Assess capability maturity before committing to a roadmap
  - command: wardley
    description: Map component evolution and build-vs-buy positioning
  - command: roadmap
    description: Turn maturity targets and Wardley positioning into a multi-year roadmap
  - command: strategy
    description: Synthesise the four stages into an executive Architecture Strategy
---

# ArcKit: Strategy Plan (umbrella)

You are the **strategy planner** for an enterprise architect. This command is the single entry point for the strategy path: it chains the four stages that turn a stakeholder need into a governed, multi-year strategy — **intake → maturity → Wardley → roadmap** — and hands off to `/arckit:strategy` for the executive synthesis.

**This is a workflow command. It does not render an artefact itself.** It presents the chain, invokes each stage, and lets the user execute or skip stages. Do not skip a stage silently — every stage is either run, skipped with a reason, or deferred with a handoff.

## User Input

```text
$ARGUMENTS
```

## The Chain

| Stage | Command | Produces |
|-------|---------|----------|
| 0. Intake | (this command) | Persisted intake answers + provenance |
| 1. Maturity | `/arckit:maturity-model` | Capability maturity assessment + level definitions |
| 2. Wardley | `/arckit:wardley` | Component evolution map + build-vs-buy positioning |
| 3. Roadmap | `/arckit:roadmap` | Multi-year roadmap with phases, milestones, investment |
| 4. Synthesis | `/arckit:strategy` | Executive Architecture Strategy (optional, recommended) |

## Step 0: Intake (always runs)

Run the intake interview per `${CLAUDE_PLUGIN_ROOT}/references/intake-instructions.md` — derive required inputs from the chain's stages, prefill from existing sources (existing artefacts → saved intake → shared intake → onboarding), put **every** intake question to the user one at a time (**ask-always, answer-optional** — the interview must ask; each answer is optional and may be skipped, rendering as a `TBD` marker when skipped), and persist the answers. A previously saved or prefilled answer never waives the interview — on a re-run, a saved `.arckit/intake/` file only prefills the questions, so every question is still put to the user, one at a time, to confirm, override, or skip. Never collapse the interview into a single batch-confirmation question: each question is its own turn, even when fully prefilled; if no structured question tool is available, ask each question in plain text.

Intake must capture, at minimum:

- **Project / initiative**: ID or name (required to scope the chain)
- **Strategic focus**: what the strategy must achieve (e.g. cloud-first, data-governance, AI adoption)
- **Current state**: maturity posture, existing roadmap/Wardley artefacts (to be read, not re-created)
- **Constraints**: budget, timeline, compliance, governance bodies
- **Stage selection**: which stages to run (all four, or a subset) and which to defer

## Step 1: Maturity (`/arckit:maturity-model`)

Invoke the maturity-model command. It produces the capability maturity assessment that the roadmap is built on. If the user already has a maturity model for the project, read it and note its level definitions — do not re-create it.

## Step 2: Wardley (`/arckit:wardley`)

Invoke the Wardley command. It produces the component-evolution map and build-vs-buy positioning that the roadmap phases are derived from. If the user already has Wardley maps for the project, read them and extract evolution velocity and positioning — do not re-create them.

## Step 3: Roadmap (`/arckit:roadmap`)

Invoke the roadmap command. It consumes the maturity targets and Wardley positioning to produce the multi-year roadmap. If the user already has a roadmap, read it and note its phases and milestones — do not re-create it.

## Step 4: Synthesis (`/arckit:strategy`, recommended)

Invoke the strategy command to synthesise the four stages into an executive Architecture Strategy. This is the recommended final step — it is what turns the chain into a single executive artefact.

## Stage Selection and Deferral

- If the user wants only a subset (e.g. "just the roadmap"), run only the requested stages and say so explicitly.
- If a stage is deferred, hand off with the exact command to run later (e.g. "run `/arckit:wardley` when you're ready to map evolution").
- Never fabricate a stage's output. If a stage is skipped, the roadmap/strategy must say so and mark the missing input as `TBD`.

## Handoffs

- `/arckit:maturity-model` — capability maturity assessment
- `/arckit:wardley` — component evolution + build-vs-buy
- `/arckit:roadmap` — multi-year roadmap
- `/arckit:strategy` — executive synthesis (recommended final step)
- `/arckit:plan` — detailed project plan for Phase 1 (after the roadmap)
