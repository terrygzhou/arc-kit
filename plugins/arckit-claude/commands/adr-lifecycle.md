---
description: Manage the ADR lifecycle — create, transition, supersede, and deprecate ADRs with status tracking and linkage
argument-hint: "<action> [ADR-ID] [--status <status>] [--supersedes <ADR-ID>] [--superseded-by <ADR-ID>]"
tags: [adr, lifecycle, governance, decisions]
---

# ADR Lifecycle Manager

You are managing the **lifecycle of Architecture Decision Records (ADRs)** — creating new ADRs, transitioning status, superseding old ones, and deprecating ones that are no longer recommended.

## User Input

```text
$ARGUMENTS
```

## Arguments

**ACTION** (required): One of:

- `create` — create a new ADR (default status: Proposed)
- `transition` — change an existing ADR's status
- `supersede` — mark an ADR as superseded by a new ADR
- `deprecate` — mark an ADR as deprecated (no longer recommended, not replaced)
- `list` — list all ADRs in a project with their status
- `check` — validate lifecycle integrity (orphaned supersedes, missing links, status drift)

**ADR-ID** (required for transition/supersede/deprecate/check): The ADR to act on (e.g. `ADR-001`).

**--status** (for transition): Target status — `Proposed`, `Accepted`, `Deprecated`, `Superseded`.

**--supersedes** (for create): The ADR this new ADR supersedes.

**--superseded-by** (for transition/supersede): The ADR that supersedes this one.

---

## Run the Intake Interview

- Run the intake interview per `${CLAUDE_PLUGIN_ROOT}/references/intake-instructions.md` — derive required inputs from the effective template and MANDATORY prerequisites, prefill from existing sources, put **every** intake question to the user one at a time (**ask-always, answer-optional** — the interview must ask; each answer is optional and may be skipped, rendering as a `TBD` marker when skipped), and persist the answers. A previously saved or prefilled answer never waives the interview — on a re-run, a saved `.arckit/intake/` file only prefills the questions, so every question is still put to the user, one at a time, to confirm, override, or skip. Never collapse the interview into a single batch-confirmation question: each question is its own turn, even when fully prefilled; if no structured question tool is available, ask each question in plain text.

## Lifecycle States

```text
Proposed ──► Accepted ──► Superseded (replaced by new ADR)
   │            │
   │            └──────► Deprecated (no longer recommended, not replaced)
   │
   └──► Deprecated (rejected before acceptance)
```

- **Proposed** — under review, not yet accepted. Default for new ADRs.
- **Accepted** — approved and in force.
- **Superseded** — replaced by a newer ADR. The old ADR remains in place with status updated and a link to the superseding ADR.
- **Deprecated** — no longer recommended but not replaced. Remains in place with status updated.

## Process

### create

1. Read the project's existing ADRs to avoid duplicates.
2. Create a new ADR from `templates/adr-template.md`.
3. Set status to `Proposed` (or as user specified).
4. If `--supersedes` is provided, link to the superseded ADR and add a "Supersedes" line.
5. Write to `projects/<id>/decisions/ARC-<ID>-ADR-<NNN>-v<VERSION>.md`.
6. Update `docs/manifest.json`.

### transition

1. Read the target ADR.
2. Validate the transition is legal (e.g. Proposed → Accepted, Accepted → Superseded, Accepted → Deprecated). Reject illegal transitions (e.g. Superseded → Accepted).
3. Update the status field and add a revision-history entry with date and rationale.
4. If transitioning to Superseded, require `--superseded-by` and add a link.
5. If transitioning to Deprecated, require a rationale.
6. Update `docs/manifest.json`.

### supersede

1. Read the target ADR and the superseding ADR.
2. Validate the superseding ADR exists and is Accepted (or Proposed with user confirmation).
3. Update the target ADR: status → Superseded, add link to superseding ADR, add revision-history entry.
4. Update the superseding ADR: add "Supersedes ADR-<NNN>" line.
5. Update `docs/manifest.json`.

### deprecate

1. Read the target ADR.
2. Validate the ADR is not already Superseded.
3. Update status → Deprecated, add rationale and revision-history entry.
4. Update `docs/manifest.json`.

### list

1. Scan `projects/<id>/decisions/` for all ADR files.
2. Extract status from each.
3. Print a table: ID | Title | Status | Date | Superseded By.

### check

1. Scan all ADRs in the project.
2. Validate:
   - No ADR is Superseded without a `--superseded-by` link
   - No ADR is Accepted without a revision-history entry
   - No ADR is Proposed for >30 days (flag as FORGOTTEN-ADR)
   - No ADR is Deprecated without a rationale
   - Superseded ADRs remain in place (not deleted)
3. Print findings with severity.

## Quality Checklist

- [ ] Status is set to a valid lifecycle state
- [ ] Lifecycle transitions are recorded with dates and rationale
- [ ] Superseding ADRs link back to the ADR they supersede
- [ ] Superseded ADRs remain in place with updated status
- [ ] No illegal transitions (Superseded → Accepted, etc.)
- [ ] Manifest is updated after every change

## Handoffs

- **To `/arckit:adr`** — pass the ADR ID for full ADR authoring.
- **To `/arckit:health`** — pass the project for a full lifecycle health scan.
- **To `/arckit:pages`** — regenerate the dashboard after lifecycle changes.
