# ADR-001: Conversational Intake — Interview as Control Flow

> **Status**: Accepted | **Date**: 2026-11-30 | **Deciders**: Chief Engineer (fork maintainer)

## Context

ArcKit is a fork of `tractorjuice/arc-kit`. We deliberately diverge from upstream along four axes. The first is conversational intake: instead of generating artefacts from a template with no input, every artefact-producing command runs a template-driven intake interview before rendering.

## Decision

Every artefact-producing command runs an intake interview before rendering:

- Questions are derived from the **effective** template (user override in `.arckit/templates-custom/` wins over the shipped default).
- Prefill in precedence order: existing artefacts → saved intake → shared intake → onboarding.
- Ask one question at a time; never batch-confirm; plain-text fallback when no structured question tool exists.
- `ask-always` / `answer-optional`: the interview always runs, but answers are optional — skipped answers render as TBD, not as a hard failure.
- Provenance is persisted (`answers`, `prefill_provenance`, `mandatory_inputs`, `unresolved_if_all_skipped`) and every artefact must trace to an answers/provenance entry.
- Not run in bulk `arckit-build` targets (one artefact at a time).

## Consequences

- **Positive**: artefacts are grounded in real stakeholder input; provenance is auditable; the interview is the control flow, not a decoration.
- **Negative**: every command is slower and more interactive; bulk generation is deliberately excluded.
- **Mitigation**: provenance is persisted so skipped answers degrade gracefully (TBD) rather than failing the command.

## Evidence

- `plugins/arckit-claude/references/intake-instructions.md` (7 byte-identical copies)
- `tests/plugin/test_intake_ask_always.py`, `tests/plugin/test_intake_interview.py`
