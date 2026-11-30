## Context

See `proposal.md` for motivation. Key constraints that shape this design:

- **Doc-type registration is a hard prerequisite.** `validate-arc-filename.mjs` blocks any write of an `ARC-NNN-SYSDES-*.md` file unless `SYSDES` is in the `KNOWN_TYPES` registry (`doc-types.mjs`). The TNDR/CMPT and GRNT incidents (#712, 2026-07) show this is a silent, blocking failure with no fallback name.
- **Three-way `MULTI_INSTANCE_TYPES` parity.** `SYSDES` must appear in `doc-types.mjs`, `scripts/bash/generate-document-id.sh`, and `plugins/arckit-claude/scripts/bash/generate-document-id.sh`. `check-multi-instance-parity.py` enforces this in CI.
- **Dual-tree template rule.** The template must exist in both `plugins/arckit-claude/templates/` and `.arckit/templates/`; `rewrite_paths` in `converter.py` handles the path rewrite for Codex targets.
- **Codex is a first-class target.** The generated Codex skill must be invocable as `$arckit-system-design`; the converter's `copy_reference_skills` automatically picks up new `plantuml-syntax/references/` files without manifest changes.
- **PlantUML is the source of truth, Mermaid is the fallback.** Unlike the SOLN change (PlantUML-only), the SYSDES change explicitly allows Mermaid as a fallback notation for the diagram set, because the structured spec is the primary machine-readable output and Mermaid is acceptable for human-readable fallback rendering. PlantUML remains the canonical source.
- **Structured spec is the deterministic input Loop Factory consumes.** The exact field set is fixed by sub-issue C (Loop Factory intake contract). This design proposes a shape aligned with that contract; the schema is **pending sub-issue C sign-off** and must not be treated as final until the squad agrees in-thread.
- **Conformance validator aligns with sub-issue B.** The lint/validate step must fail on non-conformant or ambiguous output, not just syntactically wrong PlantUML. The exact rule set is fixed by sub-issue B (validator design note); this design specifies the integration point and the fail-on-ambiguous semantics.

## Goals / Non-Goals

**Goals:**
- A single governed SYSDES artefact with a class diagram (multiplicity/visibility) as the backbone, plus use-case, sequence, component, deployment, and state-machine/activity sections (where warranted)
- Full doc-type registration so the artefact is unblocked by `validate-arc-filename.mjs`
- A machine-readable structured spec (JSON/YAML: elements, relationships, invariants, NFRs) that Loop Factory consumes as deterministic build input
- A conformance validator that fails on non-conformant or ambiguous UML output, wired into `scripts/ci-local.sh` gates
- Codex CLI skill that is self-contained (no orchestrator, no agent delegation)
- CI gates (`check-doc-type-registry.py`, `check-multi-instance-parity.py`, the new validator) pass before merge

**Non-Goals:**
- Re-implementing the SOLN change (the `/arckit:solution-design` command and `ARC-NNN-SOLN` artefact are retained and untouched)
- Automatic HLD/DLD generation (HLD/DLD remain external documents)
- A standalone `arckit-uml` plugin (the command extends the core plugin — see Decision 2)
- Multi-SYSDES versioning in a single project run (subsequent runs overwrite `v1.0`; version bumping is a separate workflow)
- The Loop Factory side of the contract (fixed by sub-issue C; this change only emits the spec)

## Decisions

### Decision 1: New `SYSDES` doc-type, not a reuse of `SOLN`

**Chosen:** `SYSDES` (display name "System Design", category `Architecture`, multi-instance). The `SOLN` artefact is retained unchanged.

**Rationale:**
- A SYSDES artefact is a **detailed-level** design package (class diagram with multiplicity/visibility as the backbone, plus the structured spec). A SOLN artefact is a **solution-design** document (six embedded PlantUML sections, narrative rationale, traceability). They are different granularity and different consumers: SOLN is a human-readable design document; SYSDES is the deterministic input Loop Factory consumes.
- Reusing `SOLN` would force the structured spec into a human-readable artefact whose filename and registry semantics are designed for a different consumer.
- `SOLN` is explicitly retained per the issue's sequencing rule; the two artefacts coexist.

**Alternatives considered:**
- *Reuse `SOLN`*: Rejected — conflates two granularities and two consumers; the structured spec would have no clean home.
- *New `SDS` code*: Rejected — `SYSDES` is unambiguous in the ARC namespace (`SDS` is too short and collides with nothing but is less self-describing).

### Decision 2: Extension of core `arckit` plugin, not a standalone `arckit-system-design` plugin

**Chosen:** `plugins/arckit-claude/commands/system-design.md`.

**Rationale:**
- The detailed-level design package is the natural next step after `/arckit:solution-design`; a separate plugin duplicates the 78+ command core and adds marketplace clutter.
- All shared infrastructure (doc-type registry, template dual-tree rule, converter pipeline, `plantuml-syntax` skill) is in the core plugin.

### Decision 3: Structured spec is a companion file, not an inline section

**Chosen:** The structured spec is emitted as a companion `ARC-NNN-SYSDES-vN.N.spec.yaml` (or `.json`) file alongside the human-readable `ARC-NNN-SYSDES-vN.N.md`, not as an inline section of the markdown.

**Rationale:**
- Loop Factory needs a deterministic, machine-readable input; an inline YAML block inside markdown is fragile to parse and easy to corrupt.
- A companion file with a stable filename is trivially discoverable by the factory's DISCOVER stage (same pattern as `arckit_data_model`, `arckit_nfr_constraints`).
- The markdown artefact remains the human-readable, governed document; the companion is the machine-readable contract.

**Alternatives considered:**
- *Inline YAML section in the markdown*: Rejected — fragile parsing, no stable filename.
- *Separate `ARC-NNN-SPEC` doc-type*: Rejected — adds a new registry entry for a file that is a companion to SYSDES, not a standalone artefact.

### Decision 4: PlantUML source of truth, Mermaid fallback

**Chosen:** PlantUML is the canonical notation for all diagram sections; Mermaid is allowed as a fallback for human-readable rendering only. The structured spec is notation-independent.

**Rationale:**
- PlantUML has the full UML 2.x grammar (use-case, class with multiplicity/visibility, sequence, component, deployment, state-machine) that the detailed-level package requires.
- Mermaid is acceptable for human-readable fallback rendering (e.g. a quick preview) but is not the source of truth and is not used for the structured spec.
- The SOLN change is PlantUML-only; the SYSDES change explicitly permits Mermaid as fallback because the structured spec is the primary machine-readable output and the human-readable fallback is a convenience.

### Decision 5: Command frontmatter mirrors `data-model.md`, not `diagram.md`

**Chosen:** Frontmatter pattern: `description`, `argument-hint`, `effort: high`, `doc-type: SYSDES`, `handoffs:`.

**Rationale:**
- `diagram.md` has no `handoffs:` key and no `doc-type:` key — it's a different command shape.
- `data-model.md` is the closest analogue: it declares `doc-type: DATA`, `effort: high`, and a `handoffs:` list. The `system-design` command is the same shape.

## Structured-spec schema (PROPOSED — pending sub-issue C sign-off)

The exact field set is fixed by sub-issue C (Loop Factory intake contract). The proposed shape, aligned with the factory's `artifacts` contract keys (e.g. `arckit_data_model`, `arckit_nfr_constraints`), is:

```yaml
spec_version: "1.0"
project:
  id: "NNN"
  name: "<project name>"
  slug: "<project slug>"
generated_by: "/arckit:system-design"
generated_at: "<ISO-8601>"
source_artefacts:
  - "ARC-NNN-REQ-v1.0.md"
  - "ARC-NNN-ADR-*.md"
elements:
  - id: "<element-id>"
    kind: "class | component | deployment | use-case | state | actor"
    name: "<name>"
    stereotype: "<stereotype or null>"
    visibility: "public | private | protected | package"
    multiplicity: "<e.g. 1..*>"
    attributes:
      - name: "<attr>"
        type: "<type>"
        visibility: "public | private | protected | package"
    methods:
      - name: "<method>"
        visibility: "public | private | protected | package"
        parameters: [{name: "<p>", type: "<t>"}]
        returns: "<type>"
relationships:
  - id: "<rel-id>"
    source: "<element-id>"
    target: "<element-id>"
    kind: "association | aggregation | composition | inheritance | dependency | realization | generalization"
    multiplicity_source: "<e.g. 1>"
    multiplicity_target: "<e.g. 1..*>"
    label: "<label or null>"
invariants:
  - id: "<inv-id>"
    description: "<invariant>"
    applies_to: ["<element-id>"]
nfrs:
  - id: "<nfr-id>"
    category: "performance | availability | security | scalability | maintainability"
    metric: "<metric name>"
    threshold: "<threshold>"
    applies_to: ["<element-id>"]
```

**Open question (pending sub-issue C):** the exact field names, the required vs optional split, and the file extension (`.yaml` vs `.json`) are **not final** until the Loop Factory intake contract is agreed in-thread. Sub-issue C owns the contract; this proposal is the alignment target, not the authority.

## Risks / Trade-offs

| Risk | Mitigation |
|---|---|
| `SYSDES` not registered before the command is written | Registration is a hard prerequisite in the task checklist — the command is not merged until `check-doc-type-registry.py` and `check-multi-instance-parity.py` both pass. |
| Structured spec shape drifts from sub-issue C's intake contract | The schema is explicitly marked PROPOSED in this design and in the in-thread comment; sub-issue C is the authority. The validator must fail on a spec that does not conform to the agreed contract. |
| PlantUML state-machine/activity syntax is poorly documented | The new `state-machine-diagrams.md` reference (if needed) must be written with a worked example and tested with the PlantUML CLI before the template is committed. |
| 32K token truncation on the SYSDES document | The command body explicitly instructs the Write tool (not streaming output); the diagram blocks are generated one at a time. |
| GitHub does not render PlantUML inline | The guide and template both state the viewing workflow (ArcKit Pages, PlantUML server, VS Code, CLI) — same as `/arckit:solution-design`'s PlantUML output. |
| Drift between `docs/guides/` and `plugins/arckit-claude/docs/guides/` | `check-guide-parity.py --sync` is run as part of the task checklist; CI gate catches future drift. |
| `tests/codex/test_codex_extension.py` `PLUGIN_SOURCES` not updated to include the new command and template | The Codex test mirrors the plugin source list; without the new entries, the generated Codex structure is not validated. Mitigation: the final-verification task explicitly adds both entries; the test is run as a gate before merge. |
| Conformance validator too strict (false positives) or too lenient (false negatives) | The validator is aligned with sub-issue B's rule set; negative-test cases (deliberately ambiguous/non-conformant UML) are listed for QA in sub-issue F. |

## Migration Plan

No migration required. This is a purely additive change:
- New command file, template, guide, and structured-spec companion are all new files.
- The `SYSDES` doc-type registration is additive (new key in existing maps).
- All seven non-Claude extensions are regenerated via `converter.py` — no manual editing of generated files.
- Rollback: delete the new files and revert the `doc-types.mjs`, `pages.md`, and bash script changes; regenerate extensions.

## Open Questions

- **Q1**: Should the structured spec be a companion `.spec.yaml` file or an inline YAML section in the markdown? *Proposed: companion file (Decision 3); pending sub-issue C sign-off.*
- **Q2**: Should the command accept a `--mermaid` flag that explicitly rejects and explains why, or silently coerce to PlantUML? *Deferrable — the spec says "note the limitation and proceed with PlantUML"; the exact UX copy can be refined during implementation.*
- **Q3**: Should the state-machine/activity section be generated only when the project has a state-machine-relevant behaviour, or always as a placeholder? *Proposed: placeholder when not warranted (same pattern as SOLN's unselected diagram sections).*
- **Q4**: Should the validator be a Python script (`scripts/validate-system-design.py`) or a Node script (`scripts/validate-system-design.mjs`)? *Proposed: Python, consistent with the other `check-*.py` gates; pending sub-issue B's validator design note.*
