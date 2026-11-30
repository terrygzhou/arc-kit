## Purpose

Defines the `/arckit:system-design` command: a governed **detailed-level** system design document generator that produces a single `ARC-NNN-SYSDES-vN.N.md` artefact with a class diagram (multiplicity/visibility) as the backbone, plus use-case, sequence, component, deployment, and state-machine/activity sections (where warranted), PlantUML as source of truth with Mermaid as fallback, rendered SVG/PNG, and a machine-readable structured spec (JSON/YAML: elements, relationships, invariants, NFRs) that Loop Factory consumes as deterministic build input.

## ADDED Requirements

### Requirement: System Design Command Generates a SYSDES Artefact
When the user invokes `/arckit:system-design <project ID>`, the command SHALL produce a governed system design document at `projects/{NNN}/ARC-{NNN}-SYSDES-v1.0.md` containing narrative design rationale and a class diagram with multiplicity/visibility as the backbone. The document SHALL be written using the Write tool (not streaming output) to avoid 32K token truncation.

#### Scenario: Command runs on a valid project
- **WHEN** the user runs `/arckit:system-design 001` and the project `001` exists with at least one `ARC-001-REQ-v*.md` artefact
- **THEN** the command writes `projects/001*/ARC-001-SYSDES-v1.0.md` containing the class diagram section and a narrative design rationale section

#### Scenario: Requirements artefact is missing
- **WHEN** the user runs `/arckit:system-design 001` and no `ARC-001-REQ-v*.md` artefact exists
- **THEN** the command warns the user that a requirements artefact is required and suggests running `/arckit:requirements` first, and does NOT write the SYSDES document

### Requirement: SYSDES Artefact Contains the Detailed Diagram Set
The generated SYSDES document SHALL contain six distinct sections, one per UML 2.x diagram type: (1) Use Case, (2) Class (backbone, with multiplicity/visibility), (3) Sequence, (4) Component, (5) Deployment, (6) State Machine / Activity (where warranted). Each section SHALL be populated from the relevant source artefacts and SHALL include a "View this diagram" callout listing at least: ArcKit Pages, VS Code PlantUML extension, and the PlantUML CLI command.

#### Scenario: All six sections are present
- **WHEN** the SYSDES document is opened
- **THEN** it contains six `plantuml`-fenced code blocks, one for each of: use case, class, sequence, component, deployment, and state-machine/activity diagram types

#### Scenario: Each diagram section has a view callout
- **WHEN** a diagram section is rendered
- **THEN** the text "View this diagram" appears immediately below the plantuml block, with at least three viewing methods listed

#### Scenario: State machine/activity is a placeholder when not warranted
- **WHEN** the project has no state-machine-relevant behaviour
- **THEN** the state-machine/activity section contains placeholder text indicating it was not generated for this run, and the structured spec omits state elements

### Requirement: Class Diagram Is the Backbone
The class diagram section SHALL be the backbone of the SYSDES artefact: every other section SHALL reference class elements (by id) from the class diagram. The class diagram SHALL declare attributes and methods with visibility (`+`/`-`/`#`/`~`) and relationships with multiplicity (`1`, `1..*`, `0..*`, `*`).

#### Scenario: Class diagram carries multiplicity and visibility
- **WHEN** the class diagram section is generated
- **THEN** every class element declares attributes and methods with visibility, and every relationship declares multiplicity on both ends

#### Scenario: Other sections reference class elements
- **WHEN** the use-case, sequence, component, or deployment sections are generated
- **THEN** they reference class elements by id (not by free-text name) so the structured spec can resolve them

### Requirement: PlantUML Is the Source of Truth, Mermaid Is the Fallback
All diagram blocks in the SYSDES document SHALL use the `plantuml` fenced code block notation as the canonical source. Mermaid MAY be used as a human-readable fallback rendering, but the structured spec SHALL be notation-independent and SHALL NOT depend on either notation.

#### Scenario: Mermaid is requested
- **WHEN** the user explicitly requests Mermaid output
- **THEN** the command notes that Mermaid is a fallback-only notation and generates all diagram blocks in PlantUML

#### Scenario: Default notation
- **WHEN** the user does not specify a notation
- **THEN** all diagram blocks are generated in PlantUML

### Requirement: SYSDES Doc Type Is Registered
The `SYSDES` code SHALL be registered in `doc-types.mjs` under `DOC_TYPES` (with a display name and `Architecture` category) and in `MULTI_INSTANCE_TYPES` (in both `doc-types.mjs` and both bash `generate-document-id.sh` copies). A corresponding row SHALL be added to the known-artifact-types table in `pages.md`. The `system-design` command frontmatter SHALL declare `doc-type: SYSDES`.

#### Scenario: SYSDES is in the doc-type registry
- **WHEN** `plugins/arckit-claude/config/doc-types.mjs` is inspected
- **THEN** `SYSDES` appears in the `DOC_TYPES` map with a display name and `Architecture` category, and in the `MULTI_INSTANCE_TYPES` set

#### Scenario: SYSDES is in both bash script copies
- **WHEN** `scripts/bash/generate-document-id.sh` and `plugins/arckit-claude/scripts/bash/generate-document-id.sh` are inspected
- **THEN** both contain `SYSDES` in their `MULTI_INSTANCE_TYPES` string

#### Scenario: SYSDES is in the pages dashboard table
- **WHEN** `plugins/arckit-claude/commands/pages.md` known-artifact-types table is inspected
- **THEN** a row for `SYSDES` appears under the Architecture category

#### Scenario: CI gates pass
- **WHEN** `python3 scripts/check-doc-type-registry.py` and `python3 scripts/check-multi-instance-parity.py` are run
- **THEN** both pass without error

### Requirement: Command Reads From Existing Artefacts and External Documents
The command SHALL read `ARC-NNN-REQ` (mandatory), external HLD/DLD documents (`vendors/{vendor}/hld-v*.md` / `vendors/{vendor}/dld-v*.md`, recommended), `ARC-NNN-ADR-*` (recommended), and `ARC-NNN-DATA-*` (recommended) to populate the diagram sections and narrative content. The command SHALL NOT require HLD/DLD to be ArcKit-generated artefacts — they are external documents.

#### Scenario: Requirements drive use case and sequence sections
- **WHEN** the SYSDES document is generated from a project with `ARC-001-REQ-v1.0.md`
- **THEN** the use case diagram section is populated with actors and use cases derived from functional requirements, and the sequence diagram section is populated with lifelines derived from integration requirements

#### Scenario: HLD drives component and deployment sections
- **WHEN** an external HLD document (`vendors/{vendor}/hld-v*.md`) exists for the project
- **THEN** the component diagram section is populated with container/component boundaries from the HLD, and the deployment diagram section is populated with infrastructure zones and cloud resources

#### Scenario: Data model drives class section
- **WHEN** an `ARC-001-DATA-v*.md` artefact exists for the project
- **THEN** the class diagram section is populated with domain classes, attributes, and relationships derived from the data model

### Requirement: Structured Spec Is Emitted as a Companion File
The command SHALL emit a machine-readable structured spec as a companion file `ARC-NNN-SYSDES-vN.N.spec.yaml` (or `.json`) alongside the human-readable markdown artefact. The structured spec SHALL contain: elements (id, kind, name, stereotype, visibility, multiplicity, attributes, methods), relationships (id, source, target, kind, multiplicity_source, multiplicity_target, label), invariants (id, description, applies_to), and NFRs (id, category, metric, threshold, applies_to). The structured spec SHALL be notation-independent and SHALL be the deterministic input Loop Factory consumes.

#### Scenario: Structured spec is emitted alongside the markdown
- **WHEN** the SYSDES document is generated
- **THEN** a companion `ARC-NNN-SYSDES-v1.0.spec.yaml` (or `.json`) file exists in the same directory as the markdown artefact

#### Scenario: Structured spec is notation-independent
- **WHEN** the structured spec is inspected
- **THEN** it contains no PlantUML or Mermaid syntax — only elements, relationships, invariants, and NFRs

#### Scenario: Structured spec is consumable by Loop Factory
- **WHEN** the Loop Factory DISCOVER stage reads the structured spec
- **THEN** it can resolve every element by id and every relationship by id, with no open questions

### Requirement: Conformance Validator Fails on Non-Conformant or Ambiguous Output
The command SHALL run a conformance validator (`scripts/validate-system-design.py` or equivalent) that fails on non-conformant or ambiguous UML output — not just syntactically wrong PlantUML. The validator SHALL be wired into `scripts/ci-local.sh` gates. The exact rule set is fixed by sub-issue B (validator design note); this requirement specifies the fail-on-ambiguous semantics and the integration point.

#### Scenario: Validator fails on ambiguous multiplicity
- **WHEN** the class diagram declares a relationship with no multiplicity on either end
- **THEN** the validator fails with a named error identifying the relationship and the missing multiplicity

#### Scenario: Validator fails on undeclared element
- **WHEN** a relationship references an element id that is not declared in the class diagram
- **THEN** the validator fails with a named error identifying the undeclared element

#### Scenario: Validator fails on non-conformant visibility
- **WHEN** an attribute or method is declared with a visibility symbol outside `+`/`-`/`#`/`~`
- **THEN** the validator fails with a named error identifying the element and the invalid visibility

#### Scenario: Validator passes on conformant output
- **WHEN** the SYSDES artefact and structured spec are conformant
- **THEN** the validator exits 0 and the artefact is ready for hand-off to Loop Factory

### Requirement: Template Carries Document Control and Traceability Sections
The SYSDES template SHALL include: Document Control header, Revision History table, Overview section, six diagram sections (Use Case, Class, Sequence, Component, Deployment, State Machine/Activity), Design Rationale section, Requirements Traceability section, and External References section. The Requirements Traceability section SHALL map BR/FR/NFR/INT/DR requirement IDs to specific design elements.

#### Scenario: Template has all required sections
- **WHEN** the SYSDES document skeleton is generated
- **THEN** it contains the Document Control header, Revision History table, Overview, six named diagram sections, Design Rationale, Requirements Traceability (with a BR/FR/NFR/INT/DR → design element mapping table), and External References sections

### Requirement: Handoffs Are Declared in Frontmatter
The `system-design` command frontmatter SHALL declare `handoffs` for at least: `traceability` (map design decisions back to requirements), `diagram` (generate companion standalone C4/DIAG artefacts), and `hld-review` (validate the system design against the HLD). The handoffs SHALL render as a "Suggested Next Steps" section in all non-Claude targets.

#### Scenario: Handoffs render in Codex skill
- **WHEN** the Codex target (`extensions/arckit-codex/skills/arckit-system-design/SKILL.md`) is generated by `scripts/converter.py`
- **THEN** a "Suggested Next Steps" section appears in the skill body listing `traceability`, `diagram`, and `hld-review` with their descriptions
