---
description: Generate a principles compliance report for a project — checks every architecture decision and requirement against the organisation's endorsed principles, flags violations, and produces a per-principle scorecard with remediation actions.
effort: max
keep-coding-instructions: true
handoffs:
  - command: diagram
    description: Visualise remediation flows or decision paths
  - command: risk
    description: Register any unaddressed principle violations as project risks
---

# `/arckit:principles-compliance`

Generates a **Principles Compliance Report** for a project. The report answers: for every endorsed principle that applies to this project, is the solution compliant, at risk, or in violation — and what must change to close the gap?

---

## Inputs

- `create-project.sh --json` output (for project path and code)
- `docs/guides/principles-compliance.md` (workflow reference)
- `projects/<id>/ARC-<id>-PRIN-v1.0.md` — project-level principles or the 000-global register
- `projects/000-global/ARC-000-PRIN-v1.0.md` — the global enterprise principles register (if present)
- `projects/<id>/ARC-<id>-REQ-v1.0.md` — requirements artefact (BR/FR/NFR/INT/DR requirements to check)
- `projects/<id>/decisions/ARC-<id>-ADR-*-v1.0.md` — architecture decision records
- `projects/<id>/ARC-<id>-RISK-v1.0.md` — existing risk register (to cross-reference violations)
- `.arckit/templates/principles-compliance-template.md`

## Process

### Step 1 — Check prerequisites

- Run `bash .arckit/scripts/bash/check-prerequisites.sh <id>`. If it fails, stop and report.
- Run `bash .arckit/scripts/bash/create-project.sh <id> --json` to get the project directory and project code.

### Step 2 — Load the principle set

1. If `projects/000-global/ARC-000-PRIN-v1.0.md` exists, read it. The **global register** is the source of truth for endorsed EPs. Parse every `### EPnn – Title` heading into an EP set (id + title + first-line description).
2. Read `projects/<id>/ARC-<id>-PRIN-v1.0.md` (the project principles artefact). Project-specific principles (SPP-n) are checked in addition to global EPs.
3. If neither exists, stop and report: no principle set found — run `/arckit:principles` first or use the global register.

### Step 3 — Load the artefacts to check

Read, in order (skip any that do not exist):

- `projects/<id>/ARC-<id>-REQ-v1.0.md` — each BR/FR/NFR/INT/DR requirement is a check candidate
- `projects/<id>/decisions/ARC-<id>-ADR-*-v1.0.md` — each ADR's decision + consequences are check candidates
- `projects/<id>/ARC-<id>-RISK-v1.0.md` — existing risks that already cite an EP are cross-referenced

### Step 4 — Compliance assessment

For each principle in the loaded set:

1. **Identify applicable artefacts** — which requirements or ADRs reference this principle (directly by EP id, or by description).
2. **Assess** each applicable artefact against the principle's stated criteria:
   - **Compliant** — the artefact's content is consistent with the principle.
   - **At risk** — the artefact is consistent but the compliance is fragile (e.g. relies on an assumption not yet validated, or a constraint has no owner).
   - **Violation** — the artefact's content contradicts the principle.
   - **Not applicable** — the principle does not apply to this project's scope; note why.
3. For each **violation**, write a remediation action: what must change, which artefact to update, and the target state.

### Step 5 — Scorecard summary

Produce a scorecard table:

| Principle | Status | Artefacts Checked | Violations | At Risk |
|-----------|--------|-------------------|------------|---------|
| EP01 – Title | ✅ / ⚠️ / ❌ / N/A | 5 | 0 | 1 |

Overall compliance score: `compliant / (compliant + at-risk + violated)` × 100%.

### Step 6 — Write the artefact

Use the Write tool to save the report to `projects/<id>/ARC-<id>-PRIN-COMP-v1.0.md`.

---

## Output Format

- **Document Control** table (Document ID: `ARC-<id>-PRIN-COMP-v1.0`)
- **Principles Checked** — list of EP ids and titles from the register
- **Compliance Scorecard** — per-principle status table
- **Violation Detail** — for each violation: principle, artefact, evidence, remediation action
- **At-Risk Detail** — for each at-risk item: principle, artefact, risk factor, mitigation
- **Not-Applicable Detail** — brief justification for each N/A principle
- **Remediation Plan** — ordered list of actions to close violations and reduce at-risk items
- **External References** (if any external documents were consulted)

---

## Handoffs

- `/arckit:diagram` — visualise remediation flows
- `/arckit:risk` — register unaddressed violations as project risks
- `/arckit:review` — present the report to the architecture board
