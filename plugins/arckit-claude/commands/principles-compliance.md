---
description: "Assess compliance of project artefacts against the global EP register (EPNN). Produces a scorecard, violation/at-risk detail, and a remediation plan. Use after any ADR or architecture document change to detect principles violations early."
argument-hint: "<project ID or feature, e.g. '001'>"
doc-type: PRIN-COMP
effort: max
keep-coding-instructions: true
handoffs:
  - command: diagram
    description: Visualise the remediation plan as a diagram
    condition: If the remediation plan involves architectural changes that would benefit from a visual
  - command: risk
    description: Register unaddressed violations as project risks
    condition: If any Critical or High violations have no owner or target date
  - command: review
    description: Present the compliance report to the architecture review board
    condition: If overall compliance score is below 80%
---

# /arckit:principles-compliance

Assess how well the project's architecture artefacts comply with the organisation's endorsed Enterprise Architecture Principles (EPs).

This command is a **compliance check, not a design exercise**. It does not change artefacts — it reports violations, at-risk items, and a remediation plan. All remediation is actioned by the owner of each failing artefact, not by this command.

## When to Run

- After any ADR that touches architecture (a new ADR, or a revision to an existing one)
- After `/arckit:adr` has produced a draft ADR, before it is approved
- Periodically (at most quarterly) as part of governance review
- Before `/arckit:review` to surface issues in advance of the review board

## Input Parameters

- **Project name or ID**: project name or ARC id (prompt if not supplied)
- **Principles scope**: EPs from the global register only, or global + project SPPs (prompt if not specified; default: global only)
- **Strict mode** (optional): treat ⚠️ at-risk items as ❌ violated. Pass explicitly; do not default to strict.

## 1 — Discover the Global EP Register

- Read the endorsed EP register: `projects/000-global/ARC-000-PRIN-v1.0.md`
- **If the file is missing, stop and tell the user** that no global EP register exists in this workspace. Suggest running `/arckit:principles` to produce the enterprise architecture principles register, or confirming this workspace is not meant to have one. Do not proceed without a register.
- Parse the register into a structured list: for each EP, extract **id**, **title**, **statement**, and **compliance-check** (the `## EP## –` heading sections; the summary table is optional secondary data and may lag the headings).
- If the register is present but has zero parseable `### EP## –` headings, stop and report that the register is structurally broken.

## 2 — Load Project Artefacts

- Read all `.md` files under `projects/<id>/`
- Extract, for each file, the **architecture decisions** (ADRs, design documents, requirements documents that contain architecture choices)
- If a project-level principles register exists (`ARC-<id>-PRIN-v1.0.md` in the project directory), include its SPPs in scope only if the user selected "global + project SPPs". Note that project SPP registers keep their own numbering (e.g., SPP P9, P10); they are *not* global EPs and must not be cited as EPNN in other artefacts.

## 3 — Cross-Reference Principles to Artefacts

For each EP, check whether the project's artefacts:

1. **Comply** (✅): no violation of the principle found
2. **Violate** (❌): a specific artefact directly conflicts with the principle
3. **At Risk** (⚠️): the artefact does not clearly address the principle (missing justification, unvalidated assumption, no owner assigned)
4. **Not Applicable** (N/A): the principle is out of scope for this project's domain (note the reason)

For each **violation**, record:

- **EP id and title**
- **Artefact** (file path + section or ADR id)
- **Evidence** (quote or paraphrase of the conflicting content)
- **Conflict** (why this violates the principle — which part of the principle statement is contradicted)
- **Remediation** (what must change, in which artefact, to which target state)

For each **at-risk** item, record:

- **EP id and title**
- **Artefact** (file path or ADR id)
- **Risk factor** (what makes compliance fragile — e.g. "the design doc assumes X but X is unvalidated", "no owner assigned for this decision")
- **Mitigation** (the specific action that reduces the risk)

For each **N/A** item, record:

- **EP id and title**
- **Reason** (why this principle does not apply to this project)

## 4 — Produce the Compliance Report

Use the Write tool to write `ARC-<id>-PRIN-COMP-v1.0.md` into `projects/<id>/` using the template at `${CLAUDE_PLUGIN_ROOT}/templates/principles-compliance-template.md`.

### Report Structure (from template)

1. **Document Control** (standard fields + Document Type = `PRIN-COMP`)
2. **Revision History** (initial entry)
3. **Principles Checked** — table listing all EPs evaluated (id, title, source: global or project SPP)
4. **Compliance Scorecard** — for each EP: status (✅ / ⚠️ / ❌ / N/A), artefacts checked (count), violations (count), at-risk (count). Below the table: **Overall compliance score** = `compliant / (compliant + at-risk + violated) × 100%`. N/A entries do not count toward the denominator.
5. **Violation Detail** — one subsection per violated EP: artefact, evidence, conflict, remediation, priority (Critical / High / Medium / Low)
6. **At-Risk Detail** — one subsection per at-risk EP: artefact, risk factor, mitigation
7. **Not-Applicable Detail** — one subsection per N/A EP: reason
8. **Remediation Plan** — ordered list from highest to lowest priority; each action references the EP and artefact it closes
9. **External References** — any regulations, standards, or standards-body documents consulted, with citation markers
10. **Handoffs** — `/arckit:diagram`, `/arckit:risk`, `/arckit:review` (as declared in the command frontmatter)

### Priority Assignment

- **Critical**: violation in a security, data-integrity, or availability principle (EPs whose statement references security, data protection, or availability/SLO); or a violation in an ADR that is already approved and in implementation
- **High**: violation in a scalability or performance principle; or an at-risk item in a security principle
- **Medium**: violation in a maintainability or cost principle; or an at-risk item in a scalability/performance principle
- **Low**: all other violations and at-risk items

## 5 — Summary

Print a short summary to the conversation:

- **Compliance score**: X%
- **Violations**: N (list EPs at ❌ by id + title)
- **At-risk**: N (list EPs at ⚠️ by id + title)
- **Remediation actions**: N, highest-priority action: [first item]
- **Report saved to**: `ARC-<id>-PRIN-COMP-v1.0.md`

If overall score is 100% (no violations, no at-risk), print: "All project artefacts are compliant with the global EP register. No remediation required."
