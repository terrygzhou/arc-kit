# ADR-002: Open-Group Standards Command Sets (TOGAF ADM / OAA / IT4IT)

> **Status**: Accepted | **Date**: 2026-11-30 | **Deciders**: Chief Engineer (fork maintainer)

## Context

ArcKit is a fork of `tractorjuice/arc-kit`. We deliberately diverge from upstream along four axes. The second is open-group standards command sets: TOGAF ADM, Open Architecture Alliance (OAA), and IT4IT ship as dedicated plugins, not as prose in the README.

## Decision

Ship three standalone plugins, each with commands, recipes, schemas, templates, and a CI gate:

- **TOGAF ADM** (`plugins/arckit-togaf-adm/`): 12 commands covering Preliminary + A–H + Repository; 2 recipes (`togaf-adm-full`, `togaf-agent-full`); ArchiMate base views wired into 17 artefacts + 4 companion views.
- **OAA** (`plugins/arckit-oaa/`): 5 commands (oaa-adm-lite, product-architecture, agile-strategy, agile-security, agile-governance); 9 JSON/YAML schemas; `validate-architecture.py` CI gate; `oaa-full` recipe; axiom checker (`scripts/check_oaa_axioms.py`).
- **IT4IT** (`plugins/arckit-it4it/`): 6 commands (one per functional group); 2 JSON schemas; `validate-architecture.py` CI gate; `it4it-full` recipe; S261 snapshot framing (honest: no conformance claim).

All three ship as standalone plugins plus byte-identical nested copies under `plugins/arckit-claude/plugins/`, with MCP evidence manifests.

## Consequences

- **Positive**: standards are first-class, testable, and shippable; the fork's differentiator is concrete.
- **Negative**: three plugins to maintain; nested copies must stay in sync (guarded by parity tests).

## Evidence

- `plugins/arckit-togaf-adm/`, `plugins/arckit-oaa/`, `plugins/arckit-it4it/`
- `scripts/check_oaa_axioms.py`, `plugins/arckit-oaa/validate-architecture.py`, `plugins/arckit-it4it/validate-architecture.py`
