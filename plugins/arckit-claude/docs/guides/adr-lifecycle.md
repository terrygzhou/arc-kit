# ADR Lifecycle Guide

The ADR Lifecycle Manager (`/arckit:adr-lifecycle`) manages the full lifecycle of Architecture Decision Records — creation, status transitions, supersession, deprecation, listing, and integrity checks.

## Lifecycle States

```text
Proposed ──► Accepted ──► Superseded (replaced by new ADR)
   │            │
   │            └──────► Deprecated (no longer recommended, not replaced)
   │
   └──► Deprecated (rejected before acceptance)
```text

- **Proposed** — under review, not yet accepted. Default for new ADRs.
- **Accepted** — approved and in force.
- **Superseded** — replaced by a newer ADR. The old ADR remains in place with status updated and a link to the superseding ADR.
- **Deprecated** — no longer recommended but not replaced. Remains in place with status updated.

## Actions

| Action | Description |
|--------|-------------|
| `create` | Create a new ADR (default status: Proposed) |
| `transition` | Change an existing ADR's status |
| `supersede` | Mark an ADR as superseded by a new ADR |
| `deprecate` | Mark an ADR as deprecated |
| `list` | List all ADRs in a project with their status |
| `check` | Validate lifecycle integrity |

## Usage

```bash
/arckit:adr-lifecycle create --supersedes ADR-001
/arckit:adr-lifecycle transition ADR-001 --status Accepted
/arckit:adr-lifecycle supersede ADR-001 --superseded-by ADR-002
/arckit:adr-lifecycle deprecate ADR-001 --rationale "No longer applicable"
/arckit:adr-lifecycle list
/arckit:adr-lifecycle check
```text

## Rules

- Proposed → Accepted: after approval
- Accepted → Superseded: when replaced by a new ADR (requires `--superseded-by`)
- Accepted → Deprecated: when no longer recommended but not replaced (requires rationale)
- Superseded → (terminal): no further transitions
- Deprecated → (terminal): no further transitions
- Superseded ADRs remain in place with updated status — never deleted

## Quality Checklist

- [ ] Status is set to a valid lifecycle state
- [ ] Lifecycle transitions are recorded with dates and rationale
- [ ] Superseding ADRs link back to the ADR they supersede
- [ ] Superseded ADRs remain in place with updated status
- [ ] No illegal transitions (Superseded → Accepted, etc.)
- [ ] Manifest is updated after every change
