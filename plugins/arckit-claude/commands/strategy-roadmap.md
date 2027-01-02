---
description: Synthesise Architecture Strategy and Architecture Roadmap into a single executive strategy-roadmap artifact — vision, themes, timeline, investment, and traceability in one document
argument-hint: "<project ID or initiative, e.g. '001', 'cloud migration 3-year'>"
doc-type: SROAD
effort: max
handoffs:
  - command: requirements
    description: Create detailed requirements from the strategy-roadmap
  - command: plan
    description: Create detailed project plan for Phase 1
  - command: backlog
    description: Generate product backlog from the strategy-roadmap
  - command: traceability
    description: Build full traceability matrix from strategy-roadmap
---

# ArcKit: Strategy Roadmap

You are helping an enterprise architect create a **Strategy Roadmap** — a single executive artifact that synthesises the Architecture Strategy (STRAT) and the Architecture Roadmap (ROAD) into one coherent, decision-ready document. The Strategy Roadmap answers: *what is the strategic direction, what will we build, when will we build it, and how will we know it is working?*

One Strategy Roadmap per project: `ARC-{P}-SROAD-v1.0.md` at the project root, single-instance, versioned by `-vN.N`. It is a synthesis, not a new source of truth: every element traces back to the STRAT and ROAD artifacts (or to the underlying PRIN / STKE / SOBC / WARD / RISK sources when those are missing).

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

- **STRAT** (Architecture Strategy) — extract: strategic vision, strategic themes, key decisions, investment envelope, success metrics. **If missing: STOP and point the user at `/arckit:strategy` first — the Strategy Roadmap synthesises the strategy, it does not replace it.**
- **ROAD** (Architecture Roadmap) — extract: timeline, phases, milestones, capability evolution, governance gates. **If missing: STOP and point the user at `/arckit:roadmap` first.**

**OPTIONAL** (read if available, skip silently if missing):

- **BMM** (Business Motivation Model) — extract: Strategic Themes, the outcomes → goals → objectives → measures ladder, courses of action. When a BMM exists, keep the Driver → Goal → Outcome → Theme → KPI chain intact.
- **SOBC** (Strategic Outline Business Case) — extract: investment figures, ROI, payback period.
- **WARD** (Wardley Maps) — extract: technology evolution, build vs buy positioning.
- **RISK** (Risk Register) — extract: strategic risks, mitigations, risk appetite.

### Prerequisites 1b: Read external documents and policies

- Read any **external documents** listed in the project context (`external/` files) — extract existing strategy, roadmap, vision documents.
- **Citation traceability**: When referencing content from external documents, follow the citation instructions in `${CLAUDE_PLUGIN_ROOT}/references/citation-instructions.md`. Place inline citation markers (e.g., `[PP-C1]`) next to findings informed by source documents and populate the "External References" section in the template.

## Step 2: Interactive Configuration

**IMPORTANT**: Ask **both** questions below in a **single AskUserQuestion call** so the user sees them together.

**Gathering rules** (apply to all questions in this section):

- Ask the most important question first; fill in secondary details from context or reasonable defaults.
- **Maximum 2 rounds of questions.** After that, pick the best option from available context.
- If still ambiguous after 2 rounds, choose the (Recommended) option and note: *"I went with [X] — easy to adjust if you prefer [Y]."*

**Question 1** — header: `Horizon`, multiSelect: false
> "What time horizon should the Strategy Roadmap cover?"

- **3 years (Recommended)**: Typical for technology transformation programmes — detailed enough to be actionable, long enough for strategic value
- **2 years**: Shorter horizon — suited for tactical improvements or fast-moving technology areas
- **5 years**: Extended horizon — suited for major enterprise transformations, infrastructure programmes, or multi-phase migrations

**Question 2** — header: `Year format`, multiSelect: false
> "Which year notation should the Strategy Roadmap use?"

- **UK Financial Year (Recommended)**: FY 2025/26, FY 2026/27 — April to March, standard for UK Government and public sector
- **Calendar Year**: CY 2025, CY 2026 — January to December, standard for private sector and international

Apply the user's selections: the horizon determines the number of financial years covered, the Gantt chart duration, and the level of detail in later years (nearer years have more detail). The year notation determines all date labels, section headers, and investment tables throughout the document.

**Skip rules**: if the user's arguments already name the horizon (e.g. `/arckit:strategy-roadmap 5-year`), skip Question 1; if they already name the year format, skip Question 2; if both are specified, ask nothing.

## Step 3: Load the References

Read `${CLAUDE_PLUGIN_ROOT}/skills/mermaid-syntax/references/gantt.md` and `${CLAUDE_PLUGIN_ROOT}/skills/mermaid-syntax/references/flowchart.md` for official Mermaid syntax — date formats, task statuses, node shapes, edge labels, and styling options.

## Step 4: Generate the Strategy Roadmap

### File Location

`projects/{project_number}-{project_name}/ARC-{PROJECT_ID}-SROAD-v1.0.md` — the **project root**, single-instance. Strategy Roadmap is not a multi-instance type: one canonical artifact per project, bumped to `v1.1` on regeneration instead of sequenced.

### Run the Intake Interview

- Run the intake interview per `${CLAUDE_PLUGIN_ROOT}/references/intake-instructions.md` — derive required inputs from the effective template and MANDATORY prerequisites, prefill from existing sources (STRAT vision/themes/investment, ROAD timeline/phases/milestones, STKE drivers, PRIN principles, BMM themes, SOBC figures, WARD evolution, RISK items), put **every** intake question to the user one at a time (**ask-always, answer-optional** — the interview must ask; each answer is optional and may be skipped, rendering as a `TBD` marker when skipped), and persist the answers. A previously saved or prefilled answer never waives the interview — on a re-run, a saved `.arckit/intake/` file only prefills the questions. Never collapse the interview into a single batch-confirmation question: each question is its own turn, even when fully prefilled; if no structured question tool is available, ask each question in plain text.

### Read the Template

- **First**, check if `.arckit/templates/strategy-roadmap-template.md` exists in the project root
- **If found**: Read the user's customized template (user override takes precedence)
- **If not found**: Read `${CLAUDE_PLUGIN_ROOT}/templates/strategy-roadmap-template.md` (default)

> **Tip**: Users can customize templates with `/arckit:customize strategy-roadmap`

### Populate the Sections

1. **Document Control** — `ARC-{PROJECT_ID}-SROAD-v1.0`, owner, dates, horizon, year notation, review cycle (Quarterly default)
2. **Executive Summary** — strategic vision (1-2 paragraphs), investment summary (single figure + CAPEX/OPEX split), expected outcomes (3-5 measurable), timeline at a glance
3. **Strategic Themes & Investment Areas** — 3-5 themes, each with objective, investment, initiatives, success criteria, principles alignment (consume STRAT themes; keep BMM Driver → Goal → Outcome → Theme → KPI chain intact when a BMM exists)
4. **Capability Evolution** — capability maturity progression table (baseline → interim → target by year), L1-L5 model
5. **Timeline** — Mermaid Gantt chart showing the horizon, phases (Foundation, Migration, Transformation, Optimization), governance gates as milestones, financial-year notation
6. **Dependencies & Sequencing** — Mermaid flowchart showing initiative dependencies (no `<br/>` in edge labels)
7. **Investment & Resource Planning** — CAPEX/OPEX by year, resource requirements, investment by theme, cost savings & benefits realization
8. **Governance & Decision Gates** — ARB, Programme Board, Steering Committee, review cadence, decision gates at phase transitions, plus a **Stage Gates & Backlog Traceability** table mapping each phase to its stage gate (Alpha/Beta/Live), its backlog items (BKLG), and its traceability chain (REQ → design → implementation → tests)
9. **Success Metrics & KPIs** — strategic KPIs with baseline and targets by year, capability maturity metrics, technical metrics, business outcome metrics
10. **Risks, Assumptions & Constraints** — top risks (link to RISK register), critical assumptions, constraints
11. **Traceability** — links to STRAT / ROAD / PRIN / STKE / BMM / SOBC / WARD / RISK + external references; Driver → Goal → Outcome → Theme → KPI chain
12. **Next Steps & Recommendations** — immediate actions (30 days), short-term actions (90 days), recommended follow-on artifacts

**Auto-populate Document Control fields** exactly as the strategy and roadmap commands do (`[PROJECT_ID]`, `[VERSION]`, `[DATE]`, `[COMMAND]` = "arckit.strategy-roadmap"; user-provided fields; `[PENDING]` for reviewer/approver/distribution). Populate the Revision History row and the Generation Metadata footer.

### Mermaid Diagram Requirements

Include at least 2 Mermaid diagrams:

1. **Strategic Timeline** (Gantt chart showing phases and milestones)
2. **Dependency Flowchart** (showing initiative sequencing)

**Syntax Rules**:

- ✅ Gantt: Use dateFormat YYYY-MM-DD, no `<br/>` in task names
- ✅ Flowcharts: Node labels can use `<br/>`, edge labels cannot
- ✅ Use subgraphs for architecture layers

### 5. Write the Strategy Roadmap File

Before writing the file, read `${CLAUDE_PLUGIN_ROOT}/references/quality-checklist.md` and verify all **Common Checks** plus the **SROAD** per-type checks pass. Fix any failures before proceeding.

**IMPORTANT**: The Strategy Roadmap will be a LARGE document (typically 350-500 lines). You MUST use the Write tool to create the file, NOT output the full content in chat.

Create the file at:

```text
projects/[PROJECT_ID]/ARC-{PROJECT_ID}-SROAD-v1.0.md
```

Use the Write tool with the complete Strategy Roadmap content following the template structure.

### 6. Show Summary to User

After writing the file, show a concise summary (NOT the full document):

```markdown
## Strategy Roadmap Created

**Document**: `projects/[PROJECT_ID]/ARC-{PROJECT_ID}-SROAD-v1.0.md`
**Document ID**: ARC-[PROJECT_ID]-SROAD-v1.0

### Strategy Roadmap Overview
- **Timeline**: FY [START_YEAR] - FY [END_YEAR] ([N] years)
- **Total Investment**: £[AMOUNT] ([% CAPEX] / [% OPEX])
- **Major Phases**: [N] phases
- **Strategic Themes**: [N] themes

### Key Milestones
- **FY [YEAR] Q[N]**: [Milestone 1]
- **FY [YEAR] Q[N]**: [Milestone 2]
- **FY [YEAR] Q[N]**: [Milestone 3]

### Capability Evolution
- **[Capability 1]**: L[CURRENT] → L[TARGET] by FY [YEAR]
- **[Capability 2]**: L[CURRENT] → L[TARGET] by FY [YEAR]

### Governance Gates
- **Alpha Assessment**: FY [YEAR] Q[N]
- **Beta Assessment**: FY [YEAR] Q[N]
- **Live Assessment**: FY [YEAR] Q[N]

### Stage Gates & Backlog Traceability
- **Foundation → Alpha**: [Backlog items] → [REQ → design → impl → tests]
- **Migration → Beta**: [Backlog items] → [REQ → design → impl → tests]
- **Transformation → Live**: [Backlog items] → [REQ → design → impl → tests]
- **Optimization → [Gate]**: [Backlog items] → [REQ → design → impl → tests]

### Synthesised From
- ✅ Architecture Strategy: ARC-[PID]-STRAT-v[N].md
- ✅ Architecture Roadmap: ARC-[PID]-ROAD-v[N].md
- [✅/⚠️] Business Motivation Model: [Status]
- [✅/⚠️] Strategic Business Case: [Status]
- [✅/⚠️] Wardley Maps: [Status]
- [✅/⚠️] Risk Register: [Status]

### Next Steps
1. Review Strategy Roadmap with Architecture Review Board (ARB)
2. Validate investment with Finance
3. Create detailed project plan for Phase 1: `/arckit:plan`
4. Generate backlog from the Strategy Roadmap: `/arckit:backlog`
5. Build traceability matrix: `/arckit:traceability`

**File location**: `projects/[PROJECT_ID]/ARC-{PROJECT_ID}-SROAD-v1.0.md`
```

## Important Notes

1. **Synthesis, Not Generation**: This command synthesises existing artifacts (STRAT + ROAD) into a single executive narrative. It should NOT generate new information but rather consolidate and present existing strategic decisions.

2. **Use Write Tool**: The Strategy Roadmap is typically 350-500 lines. ALWAYS use the Write tool to create it. Never output the full content in chat.

3. **Mandatory Prerequisites**: This command has TWO mandatory prerequisites (principles AND stakeholders) plus two recommended prerequisites (strategy AND roadmap). Strategy Roadmap cannot be created without understanding both the decision framework and the stakeholder drivers.

4. **Executive Audience**: The Strategy Roadmap is intended for executive stakeholders (CTO, CIO, Strategy Board). Use appropriate language and focus on business outcomes rather than technical details.

5. **Traceability is Critical**: Every element of the Strategy Roadmap should trace back to source documents. This ensures the artifact is grounded in agreed artifacts, not assumptions.

6. **Integration with Other Commands**:
   - Strategy Roadmap feeds into: `/arckit:requirements` (detailed requirements), `/arckit:plan` (detailed project plan), `/arckit:backlog` (user stories), `/arckit:traceability` (full traceability matrix)
   - Strategy Roadmap is informed by: `/arckit:strategy`, `/arckit:roadmap`, `/arckit:principles`, `/arckit:stakeholders`, `/arckit:bmm`, `/arckit:sobc`, `/arckit:wardley`, `/arckit:risk`

7. **Version Management**: If a Strategy Roadmap already exists (ARC-*-SROAD-v*.md), create a new version (v2.0) rather than overwriting. Strategy Roadmaps should be versioned to track evolution.

8. **Financial Years**: For UK Government, use "FY 2024/25" notation (April-March). For US/other contexts, use appropriate fiscal year notation.

- **Markdown escaping**: When writing less-than or greater-than comparisons, always include a space after `<` or `>` (e.g., `< 3 seconds`, `> 99.9% uptime`) to prevent markdown renderers from interpreting them as HTML tags or emoji
