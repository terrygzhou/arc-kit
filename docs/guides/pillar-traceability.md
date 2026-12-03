# Pillar Traceability Guide

> **Guide Origin**: Official | **ArcKit Version**: [VERSION]

This guide documents the traceability chain from **strategy pillars** (the Strategy Plan, SPLN) through **requirements** (REQ) to **architecture/delivery artifacts** (HLD/DLD, backlog, tests, ops). It is the missing link between the strategy layer and the requirements traceability matrix.

---

## The Chain

```mermaid
flowchart TD
    SPLN[Strategy Plan<br/>ARC-<id>-SPLN-vX.Y.md] --> P[Strategic Pillars<br/>P-1, P-2, ...]
    P --> BR[Business Requirements<br/>BR-###]
    P --> FR[Functional Requirements<br/>FR-###]
    P --> NFR[Non-Functional Requirements<br/>NFR-###]
    P --> INT[Integration Requirements<br/>INT-###]
    P --> DR[Data Requirements<br/>DR-###]
    BR --> FR
    FR --> HLD[HLD / Design Components]
    NFR --> HLD
    HLD --> IMPL[Implementation]
    IMPL --> TEST[Test Cases]
    TEST --> OPS[Ops / Runbook]

    style SPLN fill:#FCE4EC
    style P fill:#F8BBD0
    style BR fill:#E3F2FD
    style FR fill:#FFF3E0
    style NFR fill:#E8F5E9
    style INT fill:#EDE7F6
    style DR fill:#F3E5F5
    style HLD fill:#E8F5E9
    style IMPL fill:#FFF9C4
    style TEST fill:#F3E5F5
    style OPS fill:#E0F7FA
```

## Pillar ID Convention

- Each pillar in the Strategy Plan carries a stable ID: `P-1`, `P-2`, `P-3`, ...
- Pillar IDs are assigned at SPLN creation and never reused or renumbered.
- Every requirement (BR, FR, NFR, INT, DR) declares the pillar(s) it serves via a `**Pillar**: P-x` line.
- Every pillar must trace to at least one requirement; every requirement must trace to at least one pillar.

## How to Use

### 1. Strategy Plan (SPLN)

The SPLN's **Strategic Pillars** table is the source of truth for pillar IDs. It also carries a **Requirements Traceability** section mapping each pillar to its requirement IDs.

### 2. Requirements (REQ)

Each requirement declares its pillar:

- BR: `**Pillar**: [P-1]` under the Stakeholder line
- FR: `**Pillar**: [P-1]` under the Relates To line
- NFR: `**Pillar**: [P-1]` under the Priority field

The pillar of an FR must match the pillar of its parent BR.

### 3. Traceability Matrix (TRAC)

`/arckit:traceability` reads the SPLN and REQ files and produces the matrix with a **Pillar ID** column. Coverage is reported per pillar (see §3.1a of the template).

### 4. Gap Rules

- **Orphan pillar**: a pillar with zero requirements → flag in SPLN review.
- **Orphan requirement**: a requirement with no pillar → flag in REQ review.
- **Pillar mismatch**: an FR whose pillar differs from its parent BR → flag in TRAC review.
- **Coverage gap**: a pillar below target coverage (100% BR/FR, 95%+ NFR) → flag in governance pack.

## Workflow

```text
/arckit:strategy-plan  →  SPLN (pillar IDs + requirements traceability)
        ↓
/arckit:requirements   →  REQ (each requirement declares its pillar)
        ↓
/arckit:traceability   →  TRAC (pillar-column matrix + per-pillar coverage)
        ↓
/arckit:health         →  gap detection (orphan pillars/requirements)
```

## Tips

- Run `/arckit:traceability` after every REQ change and after every SPLN revision.
- Keep pillar IDs stable across versions; never renumber.
- Use the pillar column in the TRAC as the primary governance view: it shows which strategic pillars are actually delivered.
