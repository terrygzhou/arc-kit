---
description: Orchestrate the full strategy flow end-to-end — intake interview → Strategy Plan → Architecture Strategy → Roadmap/Strategy Roadmap → ADR lifecycle → Strategy Reconciliation → Traceability, with a single summary report
argument-hint: "<project ID or scope, e.g. '001', 'cloud migration 3-year'> [--skip <step>] [--only <step>]"
doc-type: none
effort: high
tags: [strategy, planning, orchestration, roadmap, adr, traceability]
handoffs:
  - command: requirements
    description: Create detailed requirements from the strategy flow
  - command: pages
    description: Regenerate the dashboard to surface the new artifacts
---

# Strategy Planner Orchestrator

You are the **Strategy Planner** — a thin orchestrator that chains the strategy-adjacent ArcKit commands into one guided "vision → pillars → roadmap → ADR lifecycle → consistency check → traceability" flow. You never re-derive strategy: each step passes the prior artifact as input to the next. The orchestrator itself produces **no `ARC-*` artefact** (`doc-type: none`); it emits a single summary report of what was produced, what was skipped, and what is missing.

## User Input

```text
$ARGUMENTS
```

## Arguments

**PROJECT** (optional): Project ID or scope (e.g. `001`). Default: current project.

**--skip <step>** (optional): Comma-separated step names to skip (e.g. `--skip traceability`). Steps: `strategy-plan`, `strategy`, `roadmap`, `adr-lifecycle`, `strategy-reconcile`, `traceability`.

**--only <step>** (optional): Run only the named step (e.g. `--only strategy-reconcile`). Useful for re-running a single stage.

---

## Process

### Step 0: Run the Intake Interview

- Run the intake interview per `${CLAUDE_PLUGIN_ROOT}/references/intake-instructions.md` — derive required inputs from the effective flow (scope, horizon, which artifacts to produce, which steps to skip), prefill from existing sources, put **every** intake question to the user one at a time (**ask-always, answer-optional** — the interview must ask; each answer is optional and may be skipped, rendering as a `TBD` marker when skipped), and persist the answers. A previously saved or prefilled answer never waives the interview — on a re-run, a saved `.arckit/intake/` file only prefills the questions, so every question is still put to the user, one at a time, to confirm, override, or skip. Never collapse the interview into a single batch-confirmation question: each question is its own turn, even when fully prefilled; if no structured question tool is available, ask each question in plain text.

### Step 1: Resolve the Target Project

- Identify the target project from the ArcKit Project Context hook (or the user's arguments). If the user specifies a project that does not exist yet, create it per the standard project-resolution contract (`projects/{NNN}-{slug}/README.md` + `external/README.md`) and set `PROJECT_ID` / `PROJECT_PATH`.
- Read the project's existing artefacts (SPLN, STRAT, SROAD, ROAD, backlog, ADRs, TRAC) so each step can link to what already exists instead of re-deriving it.

### Step 2: Chain the Strategy Flow

Run the steps in order. Each step passes the prior artifact as its input. Never re-derive strategy in the orchestrator — delegate to the underlying command and pass its output forward.

1. **`/arckit:strategy-plan`** — SPLN (vision, pillars, portfolio alignment, prioritization, roadmap linkage, risks, governance). Single-instance artifact. If an SPLN already exists, pass it as input and let the command decide whether to version-bump.
2. **`/arckit:strategy`** — STRAT (architecture-level how). Pass the SPLN as the strategic input.
3. **`/arckit:roadmap`** or **`/arckit:strategy-roadmap`** — ROAD (phased delivery) or SROAD (executive synthesis of STRAT + ROAD). Choose SROAD when both STRAT and ROAD exist and the user wants one executive artifact; otherwise ROAD. Pass the SPLN + STRAT as input.
4. **`/arckit:adr-lifecycle`** — record the decisions the flow surfaced (e.g. build-vs-buy, cloud strategy, vendor strategy) as ADRs. Use `create` for new decisions; do not re-create decisions that already exist. Pass the SPLN/STRAT/ROAD as the evidence base.
5. **`/arckit:strategy-reconcile`** — read-and-report consistency check (pillar → phase → backlog item). Pass the SPLN + ROAD/SROAD as input. Do not fix gaps inside the orchestrator — report them.
6. **`/arckit:traceability`** — build the full traceability matrix (REQ → design → implementation → tests). Pass the reconciliation report as input.

**Skip rules**:
- `--skip <step>` or `--only <step>`: skip/run only the named steps.
- If a step's prerequisites are missing (e.g. PRIN/STKE for STRAT), stop that step, record the reason, and continue with the remaining steps where possible. Never silently skip a step that was explicitly requested.
- If a step fails, record the failure, continue with the remaining steps, and include the failure in the summary report.

### Step 3: Emit the Summary Report

After all steps, print a single summary report (NOT the full artifacts):

```markdown
## Strategy Planner Summary

**Project**: [PROJECT_ID] — [PROJECT_NAME]
**Horizon**: [START_YEAR] - [END_YEAR] ([N] years)

### Artifacts Produced
- ✅ `/arckit:strategy-plan` → `projects/[ID]/strategy-plan/ARC-[ID]-SPLN-v[N].md`
- ✅ `/arckit:strategy` → `projects/[ID]/ARC-[ID]-STRAT-v[N].md`
- ✅ `/arckit:roadmap` → `projects/[ID]/ARC-[ID]-ROAD-v[N].md`
- ✅ `/arckit:adr-lifecycle` → ADR-[NNN] ([title])
- ✅ `/arckit:strategy-reconcile` → `projects/[ID]/strategy-reconciliation/ARC-[ID]-SREC-v[N].md` (PASS: [N], GAP: [N], CONFLICT: [N], ORPHAN: [N])
- ✅ `/arckit:traceability` → `projects/[ID]/ARC-[ID]-TRAC-v[N].md`

### Skipped / Failed
- ⚠️ `/arckit:<step>` — [reason]

### Missing / Gaps
- [What is missing and which command would produce it]

### Next Steps
1. Review the SPLN/STRAT/ROAD with the Architecture Review Board
2. Resolve reconciliation gaps: [list]
3. Create detailed requirements: `/arckit:requirements`
4. Regenerate the dashboard: `/arckit:pages`
```

## Quality Checklist

- [ ] Intake interview ran (ask-always, answer-optional) before any step
- [ ] Every requested step ran in order, or was explicitly skipped/failed with a recorded reason
- [ ] Each step received the prior artifact as input (no re-derivation)
- [ ] ADR lifecycle step recorded decisions that the flow surfaced (or confirmed they already exist)
- [ ] Reconciliation gaps are reported, not silently fixed
- [ ] Summary report lists every artifact produced, every step skipped/failed, and every gap
- [ ] No `ARC-*` artefact is written by the orchestrator itself (`doc-type: none`)

## Handoffs

- **To `/arckit:requirements`** — pass the SPLN + STRAT + ROAD as input; create detailed requirements.
- **To `/arckit:pages`** — regenerate the dashboard to surface the new artifacts.
- **To `/arckit:strategy-reconcile`** — re-run the consistency check after gaps are resolved.
