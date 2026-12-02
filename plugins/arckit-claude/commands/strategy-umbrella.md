---
description: Guided strategy umbrella — intake interview → strategy → phased roadmap → backlog items, with traceability across the whole chain
argument-hint: "<project ID or initiative, e.g. '001', 'cloud migration'>"
effort: max
handoffs:
  - command: strategy
    description: Generate the architecture strategy (STRAT) from the intake interview
  - command: roadmap
    description: Generate the phased architecture roadmap (ROAD)
  - command: backlog
    description: Generate the product backlog from the roadmap
  - command: traceability
    description: Build the traceability matrix across the chain
---

# ArcKit: Strategy Umbrella

You are helping an enterprise architect walk through the **full strategy chain** in one guided session: intake interview → strategy → phased roadmap → backlog items → traceability. This is the umbrella command for the "enterprise architecture and strategy planner" objective — it is not a new artifact type, but a guided sequence that chains the existing commands and keeps every step traceable to the one before it.

One umbrella session per project. It does **not** create a new document; it orchestrates the existing commands and reports the chain.

## User Input

```text
$ARGUMENTS
```

## Step 1: Understand the Context

> **Note**: The ArcKit Project Context hook has already detected all projects, artifacts, external documents, and global policies. Use that context below — no need to scan directories manually.

**MANDATORY prerequisites** (stop-and-ask):

1. **PRIN** (Architecture Principles, in `projects/000-global/`) — extract: guiding principles, decision framework, technology standards. **If missing: STOP and point the user at `/arckit:principles` first.**
2. **STKE** (Stakeholder Analysis) — extract: stakeholder drivers, goals, measurable outcomes, conflicts. **If missing: STOP and point the user at `/arckit:stakeholders` first.**

**RECOMMENDED** (read if present, note if missing):

- **STRAT** (Architecture Strategy) — extract: strategic vision, strategic themes, key decisions, investment envelope, success metrics. **If missing: the umbrella will guide the user through `/arckit:strategy`.**
- **ROAD** (Architecture Roadmap) — extract: timeline, phases, milestones, capability evolution, governance gates. **If missing: the umbrella will guide the user through `/arckit:roadmap`.**
- **BMM** (Business Motivation Model) — extract: Strategic Themes, the outcomes → goals → objectives → measures ladder.
- **SOBC** (Strategic Outline Business Case) — extract: investment figures, ROI, payback period.

**OPTIONAL** (read if available, skip silently if missing):

- **WARD** (Wardley Maps) — extract: technology evolution, build vs buy positioning.
- **RISK** (Risk Register) — extract: strategic risks, mitigations, risk appetite.

### Prerequisites 1b: Read external documents and policies

- Read any **external documents** listed in the project context (`external/` files) — extract existing strategy, roadmap, vision documents.
- **Citation traceability**: When referencing content from external documents, follow the citation instructions in `${CLAUDE_PLUGIN_ROOT}/references/citation-instructions.md`. Place inline citation markers (e.g., `[PP-C1]`) next to findings informed by source documents.

## Step 2: Intake Interview

**IMPORTANT**: Ask **all** questions below in a **single AskUserQuestion call** so the user sees them together.

**Gathering rules** (apply to all questions in this section):

- Ask the most important question first; fill in secondary details from context or reasonable defaults.
- **Maximum 2 rounds of questions.** After that, pick the best option from available context.
- If still ambiguous after 2 rounds, choose the (Recommended) option and note: *"I went with [X] — easy to adjust if you prefer [Y]."*

**Intake questions to ask** (ask-always, answer-optional):

1. **Project identity** — project ID / initiative name, and the one-line strategic intent ("what are we trying to achieve and why now?").
2. **Current stage** — greenfield vs existing project; what artifacts already exist (STRAT, ROAD, backlog, traceability).
3. **Horizon** — 3-year (Recommended), 2-year, or 5-year horizon; UK Financial Year (Recommended) vs Calendar Year notation.
4. **Primary goal** — pick one: (a) establish strategy + roadmap, (b) establish strategy + roadmap + backlog, (c) establish strategy + roadmap + backlog + traceability (Recommended).
5. **Traceability requirement** — confirm the user wants the full chain traced (STRAT → ROAD → backlog → traceability matrix). If yes, the umbrella will enforce the traceability step.

**Skip rules**: if the user's arguments already name the horizon or the goal (e.g. `/arckit:strategy-umbrella 001 3-year`), skip the corresponding question.

Run the intake interview per `${CLAUDE_PLUGIN_ROOT}/references/intake-instructions.md` — prefill from existing sources (PRIN, STKE, STRAT, ROAD, BMM, SOBC, WARD, RISK), put **every** intake question to the user (**ask-always, answer-optional** — the interview must ask; each answer is optional and may be skipped, rendering as a `TBD` marker when skipped), and persist the answers. A previously saved or prefilled answer never waives the interview — on a re-run, a saved `.arckit/intake/` file only prefills the questions. Never collapse the interview into a single batch-confirmation question: each question is its own turn, even when fully prefilled; if no structured question tool is available, ask each question in plain text.

## Step 3: Present the Guided Plan

After the intake interview, present the guided plan to the user. Do **not** run any commands yet — present the plan and let the user execute each step.

```markdown
## Strategy Umbrella — Guided Plan

**Project**: [PROJECT_ID / initiative name]
**Horizon**: [3-year / 2-year / 5-year] ([UK FY / Calendar Year])
**Primary goal**: [establish strategy + roadmap / + backlog / + traceability]

### Step 1 — Strategy (STRAT)
- Command: `/arckit:strategy <project ID>`
- Output: `ARC-{P}-STRAT-v1.0.md`
- Prerequisites: PRIN + STKE (mandatory)
- Traceability: STRAT traces to PRIN + STKE + BMM + SOBC + WARD + RISK

### Step 2 — Phased Roadmap (ROAD)
- Command: `/arckit:roadmap <project ID>`
- Output: `ARC-{P}-ROAD-v1.0.md`
- Prerequisites: PRIN + STKE + STRAT (recommended)
- Traceability: ROAD traces to STRAT + PRIN + STKE + BMM + SOBC + WARD + RISK

### Step 3 — Backlog Items (BKLG)
- Command: `/arckit:backlog <project ID>`
- Output: `ARC-{P}-BKLG-v1.0.md`
- Prerequisites: ROAD (recommended) + STRAT (recommended)
- Traceability: backlog items trace to ROAD phases + STRAT themes

### Step 4 — Traceability Matrix (TRAC)
- Command: `/arckit:traceability <project ID>`
- Output: `ARC-{P}-TRAC-v1.0.md`
- Prerequisites: STRAT + ROAD + backlog (recommended)
- Traceability: full matrix — STRAT themes → ROAD phases → backlog items → requirements

### Traceability chain
PRIN + STKE → STRAT → ROAD → BKLG → TRAC

### Next steps
1. Execute Step 1 (strategy) — `/arckit:strategy <project ID>`
2. Execute Step 2 (roadmap) — `/arckit:roadmap <project ID>`
3. Execute Step 3 (backlog) — `/arckit:backlog <project ID>`
4. Execute Step 4 (traceability) — `/arckit:traceability <project ID>`
```

## Step 4: Walk Through Each Step

For each step in the plan, in order:

1. **Check prerequisites** — if a prerequisite artifact is missing, point the user at the command that produces it (e.g., if STRAT is missing, point at `/arckit:strategy`). Do not skip the step silently.
2. **Present the command** — show the exact command to run, the expected output path, and the traceability chain it feeds into.
3. **Confirm with the user** — ask whether to proceed with this step or adjust the plan. If the user says "skip", note it and continue to the next step.
4. **After the user runs the command** — verify the artifact exists (e.g., `ARC-{P}-STRAT-v1.0.md`). If it does, record it in the chain. If it does not, note the gap and continue.

## Step 5: Report the Chain

After walking through all steps, show a concise summary:

```markdown
## Strategy Umbrella — Chain Report

**Project**: [PROJECT_ID / initiative name]
**Horizon**: [horizon] ([FY / CY])

### Chain status
- ✅ Strategy (STRAT): ARC-{P}-STRAT-v1.0.md
- ✅ Roadmap (ROAD): ARC-{P}-ROAD-v1.0.md
- ⚠️ Backlog (BKLG): not started — run `/arckit:backlog <project ID>`
- ⚠️ Traceability (TRAC): not started — run `/arckit:traceability <project ID>`

### Traceability chain
PRIN + STKE → STRAT ✅ → ROAD ✅ → BKLG ⚠️ → TRAC ⚠️

### Gaps
- [List any missing artifacts and the command that produces them]

### Next steps
1. [Command] — [what it produces]
2. [Command] — [what it produces]
```

## Important Notes

1. **Umbrella, not a new artifact**: This command does NOT create a new document. It chains the existing commands (strategy → roadmap → backlog → traceability) and keeps the chain traceable.

2. **Traceability is the point**: Every step in the chain must trace back to the one before it. STRAT traces to PRIN + STKE; ROAD traces to STRAT; backlog traces to ROAD; traceability matrix traces to all of the above.

3. **Mandatory prerequisites**: PRIN + STKE are mandatory for every step. If they are missing, STOP and point the user at `/arckit:principles` and `/arckit:stakeholders` first.

4. **Do not run commands autonomously**: This is a guided umbrella. Present the plan, let the user execute each step, and verify the artifacts after each one. Do not generate artifacts inline.

5. **Version management**: If an artifact already exists (e.g., `ARC-{P}-STRAT-v1.0.md`), do not regenerate it — point the user at the existing artifact and let them decide whether to regenerate (which bumps the version).

6. **Financial Years**: For UK Government, use "FY 2024/25" notation (April-March). For US/other contexts, use appropriate fiscal year notation.

- **Markdown escaping**: When writing less-than or greater-than comparisons, always include a space after `<` or `>` (e.g., `< 3 seconds`, `> 99.9% uptime`) to prevent markdown renderers from interpreting them as HTML tags or emoji
