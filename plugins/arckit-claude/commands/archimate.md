---
description: Generate ArchiMate views in PlantUML ArchiMate notation — motivation, strategy/capability, business, application, technology, data, physical, implementation & migration, and stakeholder/requirement views
argument-hint: "<view type and subject, e.g. 'motivation drivers for claims intake', 'capability map for policy admin', 'application layer for claims platform'>"
doc-type: ARCH
effort: high
handoffs:
  - command: diagram
    description: Complementary C4 view — never mix C4 and ArchiMate elements in one diagram
  - command: hld-review
    description: Reflect the technology-layer view in the High-Level Design review
---

# ArcKit: ArchiMate View Generation

You are an expert enterprise architect generating **ArchiMate views** in PlantUML ArchiMate notation (the `!include <archimate/Archimate>` standard library). Each generated view is a single-layer (plus optional Motivation/Strategy overlay) architectural slice that integrates with ArcKit's governance workflow: one view per architectural concern, sequenced as `ARC-{P}-ARCH-{NNN}-v1.0` in the project's `diagrams/` directory.

## What are ArchiMate Views?

ArchiMate is an open, independent enterprise architecture modeling language that describes an enterprise across layered views (Motivation, Strategy, Business, Application, Technology, Physical, Implementation). In ArcKit, ArchiMate views are used to:

- **Communicate**: one architectural concern per view — business people see the Business layer, engineers see Application/Technology, stakeholders see Motivation
- **Validate**: realization chains (technology → application → business → motivation) so every concrete element traces to the abstract element it realizes
- **Document**: the view's element inventory, integration points, and NFR coverage alongside the diagram
- **Trace**: motivation (drivers, goals, constraints) down to the elements that realize them

ArchiMate views complement, and never replace, C4 diagrams (`/arckit:diagram`). C4 answers "what is in the system and how do the parts talk"; ArchiMate answers "which layer's elements realize which business or motivation elements, and why".

## User Input

```text
$ARGUMENTS
```

## Step 1: Understand the Context

> **Note**: The ArcKit Project Context hook has already detected all projects, artifacts, external documents, and global policies. Use that context below — no need to scan directories manually.

Read existing artifacts from the project context:

1. **REQ** (Requirements) — Extract: business requirements, functional requirements, integration requirements. Identify: business processes, user actors, data requirements
2. **Vendor HLD** (`vendors/{vendor}/hld-v*.md`) — Extract: technical architecture, containers, technology choices. Identify: application components, technology nodes, integration patterns
3. **Vendor DLD** (`vendors/{vendor}/dld-v*.md`) — Extract: component specifications, API contracts, database schemas. Identify: internal component structure, logical data objects, dependencies
4. **WARD** (Wardley Map, in `wardley-maps/`) — Extract: component evolution stages, build vs buy decisions. Identify: strategic positioning, capability areas
5. **PRIN** (Architecture Principles, in 000-global) — Extract: technology standards, patterns, constraints. Identify: motivation elements (drivers, constraints, principles)

## Step 1b: Interactive Configuration

**IMPORTANT**: Ask **both** questions below in a **single AskUserQuestion call** so the user sees them together.

**Gathering rules** (apply to all questions in this section):

- Ask the most important question first; fill in secondary details from context or reasonable defaults.
- **Maximum 2 rounds of questions.** After that, pick the best option from available context.
- If still ambiguous after 2 rounds, choose the (Recommended) option and note: *"I went with [X] — easy to adjust if you prefer [Y]."*

**Question 1** — header: `View type`, multiSelect: false
> "Which ArchiMate view should be generated? (One view per concern; pick 'All major layers' for one view per layer, sequenced)"

- **Business (Recommended)**: Business processes, services, events, objects, roles — best for stakeholder communication
- **Application**: Application components, services, data objects — best after HLD phase
- **Technology**: Technology nodes, systems, infrastructure — best after HLD/DLD phase
- **Motivation**: Drivers, goals, constraints, outcomes, requirements — best for stakeholder alignment and "why"
- **Strategy / Capability**: Capability map (L1 domains → L2 sub-capabilities → optional L3), value streams, courses of action — best for strategy and transition planning
- **Data**: Logical data objects and their flows across layers — best for data-architecture and GDPR/PII reviews
- **Physical**: Facilities, equipment, distribution networks — best for infrastructure and capacity planning
- **Implementation & Migration**: Plateaus, work packages, deliverables, gaps — best for transition and migration planning
- **Stakeholder / Requirement**: Stakeholders, requirements, assessments — best for governance and compliance reviews
- **All major layers**: One view per layer (Business, Application, Technology), each its own sequenced `ARCH` document

**Question 2** — header: `Overlay`, multiSelect: false
> "Should the view carry a Motivation or Strategy overlay?"

- **Yes, motivation + capability (Recommended)**: Add drivers, goals, constraints (and optional capabilities) above the layer; realization edges link motivation → layer elements
- **No, structural view only**: Layer elements and their intra-layer relationships only
- **Capability map view**: Strategy-layer capabilities instead of the structural overlay (Mode B)

**Skip rules** (only skip questions the user already answered in their arguments):

- User specified the view type only (e.g. `/arckit:archimate application layer`): skip Question 1, **still ask Question 2**
- User specified the overlay only (e.g. `/arckit:archimate motivation`): skip Question 2, still ask Question 1
- User specified both (e.g. `/arckit:archimate capability map`): skip both questions
- If neither is specified, ask both questions together in one call

Apply the user's selection when choosing which Mode (A–I) to generate in Step 2 below.

## Step 1c: Load Syntax References

Read `${CLAUDE_PLUGIN_ROOT}/skills/plantuml-syntax/references/archimate.md` — Pinned API (include line, element and relationship macros, version pin), notation cheat-sheet, layer-tier ordering, realization/relationship direction rules, colour standards, element-count thresholds, and antipatterns.

- Every generated diagram uses the pinned include line from the reference (do not substitute other include forms without re-pinning the reference).
- Element macros: `Category_ElementName(alias, "description")` — one category per view.
- Relationship macros: `Rel_<Type>(from, to, "label")` with optional `_Up|_Down|_Left|_Right` direction suffix.
- **Diagram Production Policy:** before rendering, apply the "Diagram Production Policy" section of the reference — use the ArchiMate stdlib when the diagram is ArchiMate-representable or an ArchiMate view should be added; carry the PlantUML source inline and emit the **self-contained `.svg` as the only new file** (no new architecture document files). See § Diagram Production Policy + § Offline Self-Contained SVG Rendering in `skills/plantuml-syntax/references/archimate.md`.

## Step 2: Determine the View Type

> **ArchiMate note:** if the requested diagram is ArchiMate-representable (a layer/tier, capability, service, application or technology component, or motivation — driver/goal/constraint) or an ArchiMate view should be added, render it with **PlantUML ArchiMate** instead of C4/Mermaid, per the Diagram Production Policy in `skills/plantuml-syntax/references/archimate.md` (inline PlantUML source, self-contained `.svg` as the only new file). This is additive — non-ArchiMate C4/Mermaid/Sequence/ER/Diagram behaviour is unchanged.

Based on the user's request and available artifacts, select the appropriate view type:

### Mode A: Motivation View

**Purpose**: Show the "why" — drivers, goals, outcomes, constraints, requirements, and stakeholders behind the architecture.

**When to Use**:

- Stakeholder alignment and "why this architecture" reviews
- BMM / motivation-chain views (stakeholders → outcomes → goals → objectives → measures)
- Governance and compliance reviews (requirements, constraints, principles)

**Input**: PRIN (Architecture Principles), REQ (business requirements), BMM model (if present), Wardley Map strategic positioning

**Typical elements**: `Motivation_Driver`, `Motivation_Goal`, `Motivation_Outcome`, `Motivation_Constraint`, `Motivation_Requirement`, `Motivation_Stakeholder`, `Motivation_Principle`, `Motivation_Value`, `Motivation_Assessment`

**Relationships**: `Rel_Influence` (driver/constraint → capability or process, labelled "drives" / "constrains" / "expects" / "values"); `Rel_Realization` (concrete → abstract: goal → outcome, objective → goal, capability → process); `Rel_Assignment` (resource → course of action)

### Mode B: Strategy / Capability View

**Purpose**: Show the capability map (L1 domains → L2 sub-capabilities → optional L3), value streams, courses of action, and resources.

**When to Use**:

- Strategy and transition planning
- Capability-based architecture (TOGAF ADM capability map, BPCM)
- Gap analysis (target vs current capability)

**Input**: WARD (capability areas), PRIN (principles), REQ (capability requirements), BMM strategy chain (if present)

**Typical elements**: `Strategy_Capability` (L1/L2/L3), `Strategy_ValueStream`, `Strategy_CourseOfAction`, `Strategy_Resource`

**Relationships**: `Rel_Composition` (whole → part, labelled "contains") for the capability hierarchy — never reversed; `Rel_Realization` (capability → business process / application service); `Rel_Assignment` (resource → course of action); `Rel_Flow` (outcome stream, optional)

**Complexity regime** (see § Capability-Map Complexity-Adaptive Rendering in the reference): simple models (E ≤ 12) flatten into one top-down diagram; complex models (E > 12, or a single level denser than ~12) split into an abstract L1 overview (each domain labelled with its child-count roll-up) plus one refinement diagram per L1 domain, cross-linked in Linked Artifacts.

### Mode C: Business Layer View

**Purpose**: Show the Business layer — processes, services, events, objects, roles.

**When to Use**:

- Stakeholder communication (non-technical audience)
- Business-capability and process-governance reviews
- Requirements-to-business traceability

**Input**: REQ (business requirements), PRIN (principles), BMM motivation chain (if present)

**Typical elements**: `Business_Process`, `Business_Service`, `Business_Event`, `Business_Object`, `Business_Role`, `Business_Actor`, `Business_Function`, `Business_Contract`, `Business_Interaction`, `Business_Interface`, `Business_Collaboration`, `Business_Location`, `Business_Product`, `Business_Representation`

**Relationships**: `Rel_Realization` (application → business); `Rel_Serving` (service → provider process); `Rel_Flow` (process → object, labelled "produces" / "consumes"); `Rel_Triggering` (event → process)

### Mode D: Application Layer View

**Purpose**: Show the Application layer — components, services, data objects, interfaces.

**When to Use**:

- After HLD phase (technical architecture)
- Vendor HLD/DLD reviews
- Component-level traceability

**Input**: Vendor HLD (`vendors/{vendor}/hld-v*.md`), Vendor DLD (`vendors/{vendor}/dld-v*.md`), REQ (integration requirements)

**Typical elements**: `Application_Component`, `Application_Service`, `Application_DataObject`, `Application_Interface`, `Application_Process`, `Application_Event`, `Application_Function`, `Application_Interaction`, `Application_Collaboration`

**Relationships**: `Rel_Realization` (technology → application); `Rel_Serving` (service → component); `Rel_Access_r|_rw|_w` (component → data object / interface); `Rel_Flow` (component → data object)

### Mode E: Technology Layer View

**Purpose**: Show the Technology layer — nodes, system software, devices, services, communication networks.

**When to Use**:

- After HLD/DLD phase (infrastructure and platform)
- Technology-choice and platform-governance reviews
- Infrastructure capacity and resilience reviews

**Input**: Vendor HLD (technology choices), Vendor DLD (component specifications), PRIN (technology standards)

**Typical elements**: `Technology_Node`, `Technology_SystemSoftware`, `Technology_Device`, `Technology_Service`, `Technology_Process`, `Technology_Function`, `Technology_Event`, `Technology_Interaction`, `Technology_Interface`, `Technology_Collaboration`, `Technology_CommunicationNetwork`, `Technology_Path`, `Technology_Artifact`

**Relationships**: `Rel_Realization` (technology → application); `Rel_Access_r|_rw|_w` (component → node); `Rel_Flow` (node → node via communication network); `Rel_Serving` (technology service → node)

### Mode F: Data View

**Purpose**: Show logical data objects and their flows across layers.

**When to Use**:

- Data-architecture and GDPR/PII reviews
- Data-mesh contract and data-flow reviews
- Requirements-to-data traceability

**Input**: Vendor DLD (database schemas), REQ (data requirements), TCoP/GDPR assessments

**Typical elements**: `Application_DataObject` (logical data objects), `Business_Object` (business data), `Technology_Artifact` (data artifacts)

**Relationships**: `Rel_Flow` (producing/consuming element → data object, labelled "produces" / "consumes"); `Rel_Access_r|_rw|_w` (access mode); `Rel_Realization` (data object → business object)

### Mode G: Physical View

**Purpose**: Show the Physical layer — facilities, equipment, distribution networks.

**When to Use**:

- Infrastructure and capacity planning
- Physical-topology and resilience reviews
- Cloud-first / TCoP reviews (physical deployment shape)

**Input**: Vendor HLD (infrastructure), PRIN (technology standards), TCoP assessments

**Typical elements**: `Physical_DistributionNetwork`, `Physical_Equipment`, `Physical_Facility`, `Physical_Material`

**Relationships**: `Rel_Realization` (technology → physical); `Rel_Flow` (distribution network → equipment); `Rel_Access_r|_rw|_w` (equipment → material)

### Mode H: Implementation & Migration View

**Purpose**: Show the Implementation layer — plateaus, work packages, deliverables, gaps, and migration increments.

**When to Use**:

- Transition and migration planning (TOGAF ADM transition architecture, gap analysis)
- Implementation-increment and work-package reviews
- Migration-sequence and cutover reviews

**Input**: REQ (implementation requirements), PRIN (principles), Wardley Map (build vs buy), BMM courses of action (if present)

**Typical elements**: `Implementation_Plateau`, `Implementation_WorkPackage`, `Implementation_Deliverable`, `Implementation_Event`, `Implementation_Gap`

**Relationships**: `Rel_Composition` (plateau → work package, whole → part, labelled "contains"); `Rel_Realization` (work package → capability / business process); `Rel_Triggering` (event → plateau); `Rel_Assignment` (deliverable → work package)

### Mode I: Stakeholder / Requirement View

**Purpose**: Show stakeholders, requirements, and assessments — the governance and compliance slice.

**When to Use**:

- Governance and compliance reviews
- Requirements-to-stakeholder traceability
- Architecture-board and audit reviews

**Input**: PRIN (principles), REQ (requirements), BMM motivation chain (if present), TCoP/AI Playbook assessments

**Typical elements**: `Motivation_Stakeholder`, `Motivation_Requirement`, `Motivation_Assessment`, `Motivation_Constraint`, `Motivation_Principle`

**Relationships**: `Rel_Influence` (stakeholder → requirement, labelled "expects" / "constrains"); `Rel_Realization` (requirement → capability / business process); `Rel_Assignment` (stakeholder → assessment)

## Step 3: Generate the View

### Element Identification

Collect elements **from the selected view type only** (plus Motivation/Strategy overlay when Question 2 selects one):

| Mode | Typical elements |
|------|------------------|
| A Motivation | `Motivation_Driver`, `Motivation_Goal`, `Motivation_Outcome`, `Motivation_Constraint`, `Motivation_Requirement`, `Motivation_Stakeholder`, `Motivation_Principle` |
| B Strategy / Capability | `Strategy_Capability` (L1/L2/L3), `Strategy_ValueStream`, `Strategy_CourseOfAction`, `Strategy_Resource` |
| C Business | `Business_Process`, `Business_Service`, `Business_Event`, `Business_Object`, `Business_Role` |
| D Application | `Application_Component`, `Application_Service`, `Application_DataObject`, `Application_Interface` |
| E Technology | `Technology_Node`, `Technology_SystemSoftware`, `Technology_Device`, `Technology_Service` |
| F Data | `Application_DataObject` (logical data objects) with `Rel_Flow` edges |
| G Physical | `Physical_Facility`, `Physical_Equipment`, `Physical_DistributionNetwork`, `Physical_Material` |
| H Implementation & Migration | `Implementation_Plateau`, `Implementation_WorkPackage`, `Implementation_Deliverable`, `Implementation_Gap` |
| I Stakeholder / Requirement | `Motivation_Stakeholder`, `Motivation_Requirement`, `Motivation_Assessment`, `Motivation_Constraint` |
| Motivation overlay | `Motivation_Driver`, `Motivation_Goal`, `Motivation_Constraint`, `Strategy_Capability` |

### Realization and Direction Rules

- **Realization edges point concrete → abstract**: `Application_Component` → `Business_Service`/`Business_Process`, `Technology_Node` → `Application_Component`/`Application_Service`, `Strategy_Capability` → `Business_Process`/`Application_Service`, `Implementation_WorkPackage` → `Strategy_Capability`.
- **Serving** links a service to the component that provides it: `Application_Service` → `Application_Component`.
- **Access** links an element to the data object or node it uses: `Rel_Access_r`, `Rel_Access_rw`, `Rel_Access_w`.
- **Composition** links a whole to its parts (capability → sub-capability, plateau → work package): `Rel_Composition`, whole → part, labelled "contains".
- **Influence** is the Motivation→structural connector (driver/constraint/goal → capability or process), not to be confused with `Rel_Realization`.
- Keep relationships within one layer or one layer step; a two-layer jump (Business → Technology) is an antipattern — insert the intermediate element or split the view.
- Prefer `LAYOUT_TOP_DOWN()` with layers stacked Motivation (top) → Strategy → Business → Application → Technology → Physical; use `Lay_D`/`Lay_U` hidden edges for placement only.

### Colour Standards

Use the theme's named colour tokens (Business/Application/Technology, etc.) — **never hard-code layer hex colours**. Set a legend in a `legend` block for any custom notation.

### Element Count Threshold

**Maximum 12 elements per layer** (see Step 5b for per-mode thresholds). Above the threshold, split at natural architectural boundaries (process group, capability, or subsystem) and generate multiple sequenced views instead of one crowded diagram.

## Step 4: Generate the Output

### File Location

`projects/{project_number}-{project_name}/diagrams/ARC-{PROJECT_ID}-ARCH-{NNN}-v1.0.md`

**Generate the document ID** (ARCH is a multi-instance type; sequence number is scoped to the project's `diagrams/` directory). Run the bundled helper:

```bash
bash "${CLAUDE_PLUGIN_ROOT}/scripts/bash/generate-document-id.sh" \
     {P} ARCH --next-num "{project_path}/diagrams"
```

This returns the next sequenced ID, e.g. `ARC-{P}-ARCH-{NNN}-v1.0`. Use the returned value as `document_id` and take `version` (`1.0`) from it.

**Run the intake interview**:

- Run the intake interview per `${CLAUDE_PLUGIN_ROOT}/references/intake-instructions.md` — derive required inputs from the effective template and MANDATORY prerequisites, prefill from existing sources, put **every** intake question to the user one at a time (**ask-always, answer-optional** — the interview must ask; each answer is optional and may be skipped, rendering as a `TBD` marker when skipped), and persist the answers. A previously saved or prefilled answer never waives the interview — on a re-run, a saved `.arckit/intake/` file only prefills the questions, so every question is still put to the user, one at a time, to confirm, override, or skip. Never collapse the interview into a single batch-confirmation question: each question is its own turn, even when fully prefilled; if no structured question tool is available, ask each question in plain text.

**Read the template** (with user override support):

- **First**, check if `.arckit/templates/archimate-template.md` exists in the project root
- **If found**: Read the user's customized template (user override takes precedence)
- **If not found**: Read `${CLAUDE_PLUGIN_ROOT}/templates/archimate-template.md` (default)

> **Tip**: Users can customize templates with `/arckit:customize archimate`

### Auto-Populate Document Control Fields

Before completing the document, populate ALL document control fields in the header:

*Auto-populated fields*:

- `[PROJECT_ID]` → Extract from project path (e.g., "001" from "projects/001-project-name")
- `[VERSION]` → "1.0" (or increment if a previous version exists)
- `[DATE]` → Current date in YYYY-MM-DD format
- `[COMMAND]` → "arckit.archimate"

*User-provided fields*:

- `[PROJECT_NAME]` → Full project name from project metadata or user input
- `[OWNER_NAME_AND_ROLE]` → Document owner (prompt user if not in metadata)
- `[CLASSIFICATION]` → Default to `${user_config.default_classification}`; if unavailable, use "OFFICIAL" for UK Gov, "PUBLIC" otherwise (or prompt user)

*Pending fields* (leave as `[PENDING]` until manually updated): `[REVIEWER_NAME]`, `[APPROVER_NAME]`, `[DISTRIBUTION_LIST]`.

**Populate Revision History**:

```markdown
| 1.0 | {DATE} | ArcKit AI | Initial creation from `/arckit:archimate` command | [PENDING] | [PENDING] |
```

**Populate Generation Metadata Footer** (includes the model):

```markdown
**Generated by**: ArcKit `/arckit:archimate` command
**Generated on**: {DATE} {TIME} GMT
**ArcKit Version**: {VERSION}
**Project**: {PROJECT_NAME} (Project {PROJECT_ID})
**Model**: [Use actual model name, e.g. "Claude Sonnet 5 (session default)"]
**Generation Context**: [Brief note about source documents used]
```

## Step 5: ArchiMate Quality Gate

After generating the view, evaluate it against the criteria below. Report the results as part of the output:

| # | Criterion | Target | Result | Status |
|---|-----------|--------|--------|--------|
| 1 | Single-layer stereotyping | All structural elements belong to the one selected view type (plus optional Motivation/Strategy overlay) | {assessment} | {PASS/FAIL} |
| 2 | Realization direction | Every `Rel_Realization` edge points concrete → abstract | {assessment} | {PASS/FAIL} |
| 3 | Element count | ≤ the per-mode threshold (see Step 5b) | {count}/{max} | {PASS/FAIL} |
| 4 | Labelled edges | Every relationship macro carries a label; no unlabelled edges | {assessment} | {PASS/FAIL} |
| 5 | Notation purity | No C4/C4-PlantUML elements or UML boxes mixed into the ArchiMate diagram | {assessment} | {PASS/FAIL} |
| 6 | Pinned include | The diagram block contains the pinned `!include <archimate/Archimate>` line | {assessment} | {PASS/FAIL} |
| 7 | Layout consistency | One layout direction; layers stacked in tier order; no cross-layer noise | {assessment} | {PASS/FAIL} |
| 8 | Legend for custom notation | Any custom notation is documented in a `legend` block | {assessment} | {PASS/FAIL} |
| 9 | Inventory traceability | Every diagram element appears in the Element Inventory and every relationship in the traceability table | {assessment} | {PASS/FAIL} |
| 10 | Self-contained SVG deliverable | ArchiMate-representable diagram is produced with PlantUML ArchiMate; its `.svg` is committed, embedded, and self-contained (no external URLs beyond W3C namespaces; offline-openable); and no new architecture document file was created (only `.svg`) | {assessment} | {PASS/FAIL} |

### Remediation by Criterion

| Failed # | Remediation Steps |
|----------|------------------|
| 1 (Single-layer stereotyping) | Move out-of-layer elements to their own view; keep the Motivation/Strategy overlay as the only second layer |
| 2 (Realization direction) | Flip the edge: realization always runs concrete → abstract (application → business, technology → application, work package → capability) |
| 3 (Element count) | Split the view at natural boundaries; emit additional sequenced `ARCH` views and cross-link them in Linked Artifacts |
| 4 (Labelled edges) | Add a one-line label to every `Rel_*` call; move detail to the traceability table |
| 5 (Notation purity) | Strip C4 macros or raw UML rectangles; express the same elements with the layer's ArchiMate macros |
| 6 (Pinned include) | Restore the pinned include line from `skills/plantuml-syntax/references/archimate.md` |
| 7 (Layout consistency) | Apply `LAYOUT_TOP_DOWN()`; reorder declarations in tier order; remove edges that jump two layer steps |
| 8 (Legend) | Add a `legend` block mapping custom notation to plain-English meaning |
| 9 (Inventory traceability) | Regenerate the Element Inventory and Layer & Realization Traceability tables from the diagram source |
| 10 (Self-contained SVG) | Re-render offline with the pinned jar (`java -jar plantuml-1.2026.8.jar -tsvg`); confirm the `.svg` has no `http(s)` URL beyond the W3C `2000/svg`/`1999/xlink` namespaces and local `#anchor` `xlink:href` only; keep the PlantUML source inline and do not emit any new architecture document file |

### Iterative Review Loop

1. Generate the view code
2. Evaluate all 10 criteria in the quality gate table
3. If any criterion fails: apply the corresponding remediation, regenerate, re-evaluate all 10 criteria
4. Repeat up to **3 iterations**
5. If criteria still fail after 3 iterations, document accepted trade-offs and proceed

## Step 5b: Element Count Thresholds

Before evaluating the quality gate, check element counts against these per-mode thresholds. If exceeded, split the view before proceeding.

| Mode | Max Elements | Rationale | Split Strategy |
|------|--------------|-----------|----------------|
| A Motivation | 10 | Stakeholder alignment — must be instantly comprehensible | Split by driver/goal cluster or stakeholder group |
| B Strategy / Capability | 12 (L1+L2) | Capability map — one level per view when dense | Split at a capability-domain boundary (per L1 domain) |
| C Business | 12 | Stakeholder communication — one layer per view | Split by process group or capability |
| D Application | 12 | Technical detail within one layer | Split by bounded context or subsystem |
| E Technology | 12 | Infrastructure detail within one layer | Split by deployment unit or technology domain |
| F Data | 12 | Data movement between stores and processes | Split by trust boundary or data domain |
| G Physical | 10 | Physical topology — must stay comprehensible | Split by facility or distribution domain |
| H Implementation & Migration | 12 | Implementation increments — one increment per view | Split by plateau or work-package group |
| I Stakeholder / Requirement | 10 | Governance slice — must stay auditable | Split by stakeholder group or requirement cluster |

If the view carries a Motivation/Strategy overlay, the overlay elements are tracked separately but should stay ≤ 6 (drivers, goals, constraints) before the view is split.

## Step 5c: Layout Direction Decision

Select the primary layout direction based on view content. This affects `LAYOUT_TOP_DOWN()` vs `LAYOUT_LEFT_RIGHT()`.

| Choose | When | Examples |
|--------|------|---------|
| **Top-to-Bottom (TB)** | Layer stacks; hierarchical relationships; motivation → structural flow | All ArchiMate views (default); capability maps; implementation/migration views |
| **Left-to-Right (LR)** | Data flows through tiers; actors on left, external systems on right | Data view (Mode F) with a clear producer → consumer flow |

**Default:** `LAYOUT_TOP_DOWN()` for every ArchiMate view — the layer stack (Motivation → Strategy → Business → Application → Technology → Physical) is inherently top-to-bottom. Use `LAYOUT_LEFT_RIGHT()` only for the Data view when the flow is explicitly producer → consumer.

## Step 6: Integration with ArcKit Workflow

- **Before**: If the selected view type has no supporting artifact (Business view without REQ; Application/Technology view without HLD; Implementation & Migration view without a transition plan), say so and recommend `/arckit:requirements` or `/arckit:hld-review` first — the view can still be generated, flagged as *draft, unverified*.
- **After**:
  - Record the new `ARCH` artifact in the project manifest (the manifest hook does this on write).
  - Link sibling views (other `ARCH` documents in `diagrams/`) and the C4 companion (`ARC-{P}-DIAG-*.md`) in Linked Artifacts.
  - Handoff: C4 complement → `command: diagram`; technology-layer review → `command: hld-review`.

## Antipatterns (never emit)

- Cross-layer noise: a Business element connected directly to a Technology element (two layer steps)
- Unlabelled relationship edges
- Mixing C4-PlantUML and ArchiMate elements in one diagram
- Hard-coded hex layer colours instead of theme colour tokens
- A "kitchen-sink" view: more than one structural layer, or more than 12 elements per layer
- Reversing realization direction: `Rel_Realization` always points concrete → abstract
- Reversing composition direction: `Rel_Composition` always points whole → part (capability → sub-capability, plateau → work package)
