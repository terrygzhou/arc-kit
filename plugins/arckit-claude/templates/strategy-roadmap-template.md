# Strategy Roadmap: [INITIATIVE_NAME]

> **Template Origin**: Official | **ArcKit Version**: [VERSION] | **Command**: `/arckit:strategy-roadmap`

## Document Control

<!-- DOC-CONTROL-HEADER -->
<!-- Resolved at command-execution time to _partials/document-control-uk.md or _partials/document-control-uae.md based on plugin userConfig classification_scheme + governance_framework. See _partials/RENDERING.md (when present). -->

## Revision History

| Version | Date | Author | Changes | Approved By | Approval Date |
|---------|------|--------|---------|-------------|---------------|
| [VERSION] | [DATE] | ArcKit AI | Initial creation from `/arckit:strategy-roadmap` command | [PENDING] | [PENDING] |

---

## Executive Summary

### Strategic Vision

[1-2 paragraphs articulating the strategic vision for this initiative. What transformation are we enabling? What will success look like? How does this align with organisational strategy?]

### Investment Summary

- **Total Investment**: £[AMOUNT] over [N] years
- **Capital Expenditure**: £[CAPEX]
- **Operational Expenditure**: £[OPEX]
- **Expected ROI**: [ROI_PERCENTAGE]% by FY [YEAR]
- **Payback Period**: [N] years

### Expected Outcomes

1. **[Outcome 1]**: [Measurable outcome]
2. **[Outcome 2]**: [Measurable outcome]
3. **[Outcome 3]**: [Measurable outcome]

### Timeline at a Glance

- **Duration**: [START_DATE] to [END_DATE]
- **Major Phases**: [N] phases
- **Key Milestones**: [N] strategic milestones
- **Governance Gates**: [N] decision gates

---

## Strategic Themes & Investment Areas

> *Synthesised from: ARC-[PROJECT_ID]-STRAT-v*.md and ARC-[PROJECT_ID]-ROAD-v*.md*

| Theme | Objective | Investment | Initiatives | Success Criteria | Principles Alignment |
|-------|-----------|------------|-------------|------------------|---------------------|
| [Theme 1] | [Objective] | £[AMOUNT] | [Initiatives] | [Criteria] | [Principles] |
| [Theme 2] | [Objective] | £[AMOUNT] | [Initiatives] | [Criteria] | [Principles] |
| [Theme 3] | [Objective] | £[AMOUNT] | [Initiatives] | [Criteria] | [Principles] |

---

## Capability Evolution

| Capability | Baseline (L1-L5) | Target by FY [YEAR] | Final Target | KPI |
|------------|------------------|----------------------|--------------|-----|
| [Capability 1] | L[N] | L[N] | L[N] | [KPI] |
| [Capability 2] | L[N] | L[N] | L[N] | [KPI] |
| [Capability 3] | L[N] | L[N] | L[N] | [KPI] |

---

## Timeline

```mermaid
gantt
    title Strategy Roadmap Timeline FY [START_YEAR] - FY [END_YEAR]
    dateFormat YYYY-MM-DD

    section Foundation
    Assessment and Strategy           :done, foundation1, 2024-04-01, 90d
    Architecture Baseline            :done, foundation2, after foundation1, 60d
    Security Framework               :active, foundation3, after foundation2, 120d

    section Migration Phase
    Legacy System Analysis           :migration1, after foundation3, 90d
    Data Migration Wave 1            :migration2, after migration1, 180d
    Application Modernization Wave 1 :migration3, after migration2, 240d

    section Transformation Phase
    Cloud-Native Platform            :transform1, after migration3, 180d
    API Platform Launch              :transform2, after transform1, 120d
    DevOps Maturity                  :transform3, after transform2, 150d

    section Optimization Phase
    Performance Optimization         :optimize1, after transform3, 120d
    Scale and Resilience             :optimize2, after optimize1, 90d
    Continuous Improvement           :optimize3, after optimize2, 180d

    section Governance Gates
    Alpha Assessment                 :milestone, gate1, after foundation3, 0d
    Beta Assessment                  :milestone, gate2, after migration3, 0d
    Live Assessment                  :milestone, gate3, after transform3, 0d
```

### Roadmap Phases

#### Phase 1: Foundation

- **Objective**: [Objective]
- **Key Deliverables**: [Deliverables]
- **Investment**: £[AMOUNT]
- **Governance Gate**: [Gate]

#### Phase 2: Migration

- **Objective**: [Objective]
- **Key Deliverables**: [Deliverables]
- **Investment**: £[AMOUNT]
- **Governance Gate**: [Gate]

#### Phase 3: Transformation

- **Objective**: [Objective]
- **Key Deliverables**: [Deliverables]
- **Investment**: £[AMOUNT]
- **Governance Gate**: [Gate]

#### Phase 4: Optimization

- **Objective**: [Objective]
- **Key Deliverables**: [Deliverables]
- **Investment**: £[AMOUNT]
- **Governance Gate**: [Gate]

---

## Dependencies & Sequencing

```mermaid
flowchart TD
    A[Strategy Roadmap] --> B[Foundation]
    A --> C[Security Baseline]
    B --> D[Migration]
    C --> D
    D --> E[Transformation]
    E --> F[Optimization]
```

---

## Investment & Resource Planning

### Investment Summary by Financial Year

| Year | CAPEX | OPEX | Total |
|------|-------|------|-------|
| FY [YEAR] | £[CAPEX] | £[OPEX] | £[TOTAL] |
| FY [YEAR] | £[CAPEX] | £[OPEX] | £[TOTAL] |
| FY [YEAR] | £[CAPEX] | £[OPEX] | £[TOTAL] |

### Resource Requirements

- **FTE**: [N]
- **Key Roles**: [Roles]
- **Recruitment Timeline**: [Timeline]
- **Training Budget**: £[AMOUNT]

### Investment by Theme

| Theme | Budget | % of Total |
|-------|--------|-----------|
| [Theme 1] | £[AMOUNT] | [%]% |
| [Theme 2] | £[AMOUNT] | [%]% |
| [Theme 3] | £[AMOUNT] | [%]% |

### Cost Savings & Benefits Realization

- **Operational Savings**: £[AMOUNT] per year
- **Efficiency Gains**: [%]%
- **Revenue Enablement**: £[AMOUNT]

---

## Governance & Decision Gates

### Governance Structure

- **ARB** (Architecture Review Board): Monthly
- **Programme Board**: Monthly
- **Steering Committee**: Quarterly

### Review Cycles

- Weekly progress
- Monthly ARB
- Quarterly business review
- Annual strategic review

### Decision Gates

| Gate | Timing | Criteria |
|------|--------|----------|
| Alpha Assessment | FY [YEAR] Q[N] | [Criteria] |
| Beta Assessment | FY [YEAR] Q[N] | [Criteria] |
| Live Assessment | FY [YEAR] Q[N] | [Criteria] |

### Stage Gates & Backlog Traceability

Each roadmap phase maps to a stage gate and to the backlog items that deliver it. This is the chain: **strategy pillar → roadmap phase → stage gate → backlog item → traceability**.

| Phase | Stage Gate | Backlog Items (BKLG) | Traceability (REQ → design → impl → tests) |
|-------|------------|---------------------|--------------------------------------------|
| Foundation | Alpha Assessment | [BKLG-NNN] | [REQ-NNN → HLD → code → tests] |
| Migration | Beta Assessment | [BKLG-NNN] | [REQ-NNN → HLD → code → tests] |
| Transformation | Live Assessment | [BKLG-NNN] | [REQ-NNN → HLD → code → tests] |
| Optimization | [Gate] | [BKLG-NNN] | [REQ-NNN → HLD → code → tests] |

**Stage gate criteria** (Alpha / Beta / Live):

- **Alpha**: Foundation complete — architecture baseline, security framework, and first capability delivered. Criteria: [criteria].
- **Beta**: Migration complete — legacy systems analysed and first wave migrated. Criteria: [criteria].
- **Live**: Transformation complete — cloud-native platform launched, API platform live. Criteria: [criteria].

**Backlog traceability**: each backlog item (BKLG) must link to the roadmap phase it delivers and to the requirements (REQ) it satisfies. Use `/arckit:backlog` to generate the backlog from this Strategy Roadmap, then `/arckit:traceability` to build the full traceability matrix.

---

## Success Metrics & KPIs

### Strategic KPIs

| KPI | Baseline | Target by FY [YEAR] | Target by FY [YEAR] |
|-----|----------|----------------------|----------------------|
| [KPI 1] | [Baseline] | [Target] | [Target] |
| [KPI 2] | [Baseline] | [Target] | [Target] |
| [KPI 3] | [Baseline] | [Target] | [Target] |

### Capability Maturity Metrics

| Capability | Baseline | Target by FY [YEAR] | Final Target |
|------------|----------|----------------------|--------------|
| [Capability 1] | L[N] | L[N] | L[N] |
| [Capability 2] | L[N] | L[N] | L[N] |

### Technical Metrics

| Metric | Baseline | Target |
|--------|----------|--------|
| API availability | [%]% | [%]% |
| Deployment frequency | [N] | [N] |
| Time to market | [N] | [N] |

### Business Outcome Metrics

| Metric | Baseline | Target |
|--------|----------|--------|
| [Metric 1] | [Baseline] | [Target] |
| [Metric 2] | [Baseline] | [Target] |

---

## Risks, Assumptions & Constraints

### Key Risks

| Risk | Likelihood | Impact | Mitigation | Owner |
|------|------------|--------|------------|-------|
| [Risk 1] | [L] | [I] | [Mitigation] | [Owner] |
| [Risk 2] | [L] | [I] | [Mitigation] | [Owner] |
| [Risk 3] | [L] | [I] | [Mitigation] | [Owner] |

### Critical Assumptions

- [Assumption 1]
- [Assumption 2]
- [Assumption 3]

### Constraints

- [Constraint 1]
- [Constraint 2]
- [Constraint 3]

---

## Traceability

### Source Artifacts

| Artifact | Document ID | Status |
|----------|-------------|--------|
| Architecture Strategy | ARC-[PROJECT_ID]-STRAT-v[N].md | [✅/⚠️] |
| Architecture Roadmap | ARC-[PROJECT_ID]-ROAD-v[N].md | [✅/⚠️] |
| Business Motivation Model | ARC-[PROJECT_ID]-BMM-v[N].md | [✅/⚠️] |
| Strategic Business Case | ARC-[PROJECT_ID]-SOBC-v[N].md | [✅/⚠️] |
| Wardley Maps | ARC-[PROJECT_ID]-WARD-[N]-v[N].md | [✅/⚠️] |
| Risk Register | ARC-[PROJECT_ID]-RISK-v[N].md | [✅/⚠️] |
| Architecture Principles | ARC-000-PRIN-v[N].md | [✅/⚠️] |
| Stakeholder Analysis | ARC-[PROJECT_ID]-STKE-v[N].md | [✅/⚠️] |

### Driver → Goal → Outcome → Theme → KPI Chain

| Driver | Goal | Outcome | Theme | KPI |
|--------|------|---------|-------|-----|
| [Driver] | [Goal] | [Outcome] | [Theme] | [KPI] |
| [Driver] | [Goal] | [Outcome] | [Theme] | [KPI] |

### External References

| Source | Type | Reference |
|--------|------|-----------|
| [Source 1] | [Type] | [Reference] |

---

## Next Steps & Recommendations

### Immediate Actions (30 days)

1. [Action 1]
2. [Action 2]
3. [Action 3]

### Short-term Actions (90 days)

1. [Action 1]
2. [Action 2]
3. [Action 3]

### Recommended Follow-on Artifacts

- `/arckit:requirements` — Capture detailed requirements (BR/FR/NFR)
- `/arckit:plan` — Create detailed project plan for Phase 1
- `/arckit:backlog` — Generate product backlog from the Strategy Roadmap
- `/arckit:traceability` — Build full traceability matrix

---

**Generated by**: ArcKit `/arckit:strategy-roadmap` command
**Generated on**: [DATE] [TIME] GMT
**ArcKit Version**: [VERSION]
**Project**: [PROJECT_NAME] (Project [PROJECT_ID])
**AI Model**: [MODEL_NAME]
**Generation Context**: [Brief note about source documents used]
