# [ORGANIZATION_NAME] Principles Compliance Report

> **Template Origin**: Official | **ArcKit Version**: [VERSION] | **Command**: `/arckit:principles-compliance`

## Document Control

| Field | Value |
|-------|-------|
| Document ID | [ARC-ID-PRIN-COMP-v1.0] |
| Document Type | PRIN-COMP |
| Project | [PROJECT_NAME] |
| Classification | [CLASSIFICATION] |
| Status | DRAFT |
| Version | 1.0 |
| Created Date | [DATE] |
| Last Modified | [DATE] |
| Review Cycle | Quarterly |
| Next Review Date | [DATE + 90 days] |
| Owner | [OWNER] |
| Reviewed By | PENDING |
| Approved By | PENDING |
| Distribution | [DISTRIBUTION] |

## Revision History

| Version | Date | Author | Changes | Approved By | Approval Date |
|---------|------|--------|---------|-------------|---------------|
| 1.0 | [DATE] | ArcKit AI | Initial compliance assessment | PENDING | PENDING |

---

## Principles Checked

The following endorsed principles were evaluated against the project's artefacts:

| EP ID | Principle Title | Source |
|-------|----------------|--------|
| EP01 | [Title] | 000-global register |
| EP02 | [Title] | 000-global register |
| ... | ... | ... |

*If project-specific SPP-n principles exist in `ARC-<id>-PRIN-v1.0.md`, include them here as well.*

---

## Compliance Scorecard

| Principle | Status | Artefacts Checked | Violations | At Risk |
|-----------|--------|-------------------|------------|---------|
| EP01 – [Title] | ✅ / ⚠️ / ❌ / N/A | [n] | [n] | [n] |
| EP02 – [Title] | ✅ / ⚠️ / ❌ / N/A | [n] | [n] | [n] |
| ... | ... | ... | ... | ... |

**Overall compliance score**: [X]% (`compliant / (compliant + at-risk + violated) × 100%`)

---

## Violation Detail

*For each principle violation, record:*

### EP[nn] – [Title]

**Artefact**: `[file-path or ADR id]`
**Evidence**: [quote or paraphrase of the conflicting content]
**Conflict**: [why this violates the principle]
**Remediation**: [what must change, which artefact to update, target state]
**Priority**: [Critical / High / Medium / Low]

---

## At-Risk Detail

*For each at-risk item, record:*

### EP[nn] – [Title]

**Artefact**: `[file-path or ADR id]`
**Risk factor**: [what makes compliance fragile — unvalidated assumption, missing owner, pending validation]
**Mitigation**: [action to reduce risk]

---

## Not-Applicable Detail

*For each principle marked N/A, record:*

### EP[nn] – [Title]

**Reason**: [why this principle does not apply to this project's scope]

---

## Remediation Plan

*Ordered list of actions to close violations and reduce at-risk items, from highest priority to lowest:*

1. [Action 1]
2. [Action 2]
3. [Action 3]

---

## External References

*If any external documents (regulations, standards, standards bodies) were consulted during assessment, list them here with citation markers.*

| Citation | Document | Relevance |
|----------|----------|-----------|
| [REF-01] | [Document name / URL] | [Which principle or violation it informs] |

---

## Handoffs

- `/arckit:diagram` — visualise remediation flows or decision paths
- `/arckit:risk` — register unaddressed violations as project risks
- `/arckit:review` — present the report to the architecture review board
