# Strategy Roadmap Playbook

> **Guide Origin**: Official | **ArcKit Version**: [VERSION]

`/arckit:strategy-roadmap` synthesises the Architecture Strategy (STRAT) and the Architecture Roadmap (ROAD) into a single executive artifact: `projects/<id>/ARC-<id>-SROAD-v1.0.md`. It answers **what is the strategic direction, what will we build, when will we build it, and how will we know it is working?**

> **New to the strategy chain?** Run `/arckit:strategy-umbrella` first — it guides you through intake interview → strategy → roadmap → backlog → traceability, with traceability across every step.

---

## Purpose

Most enterprise architecture initiatives produce multiple strategic artifacts: principles, stakeholder analysis, Wardley maps, roadmaps, and business cases. Executives and senior stakeholders shouldn't need to read 5 separate documents to understand the strategy.

The `/arckit:strategy-roadmap` command **synthesises** the strategy and roadmap into one coherent narrative that:

- Articulates the strategic vision
- Links stakeholder drivers to strategic themes
- Shows the timeline, phases, and governance gates
- Summarises the investment and expected returns
- Highlights strategic risks and mitigations
- Provides full driver → goal → outcome → theme → KPI traceability

---

## Inputs

| Artifact | Requirement | What It Provides |
|----------|-------------|------------------|
| Architecture Principles | **MANDATORY** | Decision framework, technology standards |
| Stakeholder Analysis | **MANDATORY** | Business drivers, goals, measurable outcomes |
| Architecture Strategy | **RECOMMENDED** | Vision, themes, key decisions, investment envelope |
| Architecture Roadmap | **RECOMMENDED** | Timeline, phases, milestones, capability evolution |
| Business Motivation Model | Optional | Strategic themes, outcomes → goals → objectives → measures ladder |
| Strategic Business Case (SOBC) | Optional | Investment figures, ROI, benefits |
| Wardley Maps | Optional | Build vs buy decisions, technology evolution |
| Risk Register | Optional | Strategic risks, mitigations |

> **Note**: The command will STOP if principles or stakeholders are missing. The strategy and roadmap are recommended — if either is missing, the command points the user at `/arckit:strategy` or `/arckit:roadmap` first.

---

## Command

```bash
/arckit:strategy-roadmap Create strategy roadmap for <initiative-name>
```

Outputs: `projects/<id>/ARC-<id>-SROAD-v1.0.md`

---

## Strategy Roadmap Structure

| Section | Contents |
|---------|----------|
| **Executive Summary** | Vision, investment summary, expected outcomes, timeline at a glance |
| **Strategic Themes** | 3-5 themes with objective, investment, initiatives, success criteria, principles alignment |
| **Capability Evolution** | Baseline → interim → target maturity by year (L1-L5) |
| **Timeline** | Mermaid Gantt with phases and governance gates |
| **Dependencies** | Mermaid flowchart showing initiative sequencing |
| **Investment & Resources** | CAPEX/OPEX by year, resource requirements, investment by theme |
| **Governance** | ARB, Programme Board, Steering Committee, decision gates |
| **Success Metrics** | Strategic KPIs, capability maturity metrics, technical metrics, business outcome metrics |
| **Risks & Constraints** | Top risks, critical assumptions, constraints |
| **Traceability** | Links to STRAT / ROAD / PRIN / STKE / BMM / SOBC / WARD / RISK + external references |
| **Next Steps** | Immediate actions (30 days), short-term actions (90 days), follow-on artifacts |

---

## Workflow Position

The strategy-roadmap command sits at a synthesis point in the ArcKit workflow:

```text
                           ┌─────────────┐
                           │  Principles │
                           └──────┬──────┘
                                  │
┌──────────────┐    ┌─────────────▼──────────────┐    ┌────────────────┐
│ Stakeholders │───▶│       /arckit:strategy      │◀───│  Wardley Maps  │
└──────────────┘    └─────────────┬──────────────┘    └────────────────┘
                                  │
┌──────────────┐    ┌─────────────▼──────────────┐
│   Roadmap    │───▶│   /arckit:strategy-roadmap  │
└──────────────┘    └─────────────┬──────────────┘
                                  │
                                  ▼
                          ┌────────────────┐
                          │  Requirements  │
                          └────────────────┘
```

**Best Practice**: Create the strategy and roadmap first, then synthesise them into a strategy-roadmap. The strategy-roadmap is the executive-facing artifact; the strategy and roadmap remain the detailed sources.

---

## Example Usage

```bash
# Ensure prerequisites exist
/arckit:principles Create principles for NHS Appointment Booking
/arckit:stakeholders Analyze stakeholders for NHS Appointment Booking
/arckit:strategy Create architecture strategy for NHS Appointment Booking
/arckit:roadmap Create roadmap for NHS Appointment Booking

# Synthesise into strategy-roadmap
/arckit:strategy-roadmap Create strategy roadmap for NHS Appointment Booking
```

---

## Key Differentiators

| Aspect | /arckit:strategy | /arckit:roadmap | /arckit:strategy-roadmap |
|--------|------------------|-----------------|--------------------------|
| **Focus** | Executive narrative | Timeline and delivery | Both — vision + timeline |
| **Audience** | CTO, Strategy Board | Programme managers | CTO, Strategy Board, Programme Board |
| **Detail Level** | High-level themes | Detailed milestones | High-level themes + timeline |
| **Prerequisites** | Principles, stakeholders | Principles, requirements | Principles, stakeholders, strategy, roadmap |
| **Output** | Vision, SWOT, themes | Gantt charts, phases | Vision + timeline + themes + KPIs |

> **Use strategy** when you need to communicate the strategic vision. **Use roadmap** when you need to plan delivery. **Use strategy-roadmap** when you need both in one executive artifact.

---

## Tips

- **Run after strategy and roadmap are stable**: The strategy-roadmap synthesises existing decisions. Run it after your strategy and roadmap are agreed.
- **Executive language**: The strategy-roadmap is for senior stakeholders. Avoid technical jargon; focus on business outcomes, investment, and risk.
- **Traceability is key**: Every element should trace back to source documents. This builds confidence that the artifact is grounded in agreed artifacts.
- **Update quarterly**: Strategy-roadmaps should be reviewed and refreshed quarterly. Use versioning (v1.0, v2.0) to track evolution.
- **Gaps are OK**: If some artifacts are missing, the strategy-roadmap will note them as gaps. This is valuable information for the reader.

---

## Follow-On Commands

After creating the strategy-roadmap, typical next steps include:

| Command | Purpose |
|---------|---------|
| `/arckit:requirements` | Capture detailed requirements (BR/FR/NFR) |
| `/arckit:plan` | Create detailed project plan for Phase 1 |
| `/arckit:backlog` | Generate product backlog from the strategy-roadmap |
| `/arckit:traceability` | Build full traceability matrix |

---

## UK Government Context

For UK Government projects, the strategy-roadmap will include:

- **Financial year notation**: FY 2024/25, FY 2025/26
- **GDS Service Standard**: Discovery/Alpha/Beta/Live phases
- **TCoP alignment**: Technology Code of Practice references
- **Spending Review**: SR period alignment
- **G-Cloud/DOS**: Procurement route references

---

## Output Example

```text
## Strategy Roadmap Created

**Document**: `projects/007-digital-courts/ARC-007-SROAD-v1.0.md`
**Document ID**: ARC-007-SROAD-v1.0

### Strategy Roadmap Overview
- **Timeline**: FY 2024/25 - FY 2027/28 (4 years)
- **Total Investment**: £12.5M (65% CAPEX / 35% OPEX)
- **Major Phases**: 4 phases
- **Strategic Themes**: 4 themes

### Key Milestones
- **FY 2025/26 Q2**: Foundation complete
- **FY 2026/27 Q2**: Migration complete
- **FY 2027/28 Q2**: Transformation complete

### Capability Evolution
- **Cloud Platform**: L2 → L4 by FY 2026/27
- **API Management**: L1 → L3 by FY 2027/28

### Synthesised From
- ✅ Architecture Strategy: ARC-007-STRAT-v1.0.md
- ✅ Architecture Roadmap: ARC-007-ROAD-v1.0.md
- ✅ Business Motivation Model: ARC-007-BMM-v1.0.md
- ⚠️ Strategic Business Case: Not available (recommended)

**File location**: `projects/007-digital-courts/ARC-007-SROAD-v1.0.md`
```
