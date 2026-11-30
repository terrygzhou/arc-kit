## MODIFIED Requirements

### Requirement: plantuml-syntax Skill Ships Progressive-Disclosure Material
The `plantuml-syntax` skill SHALL ship reference files under `references/` covering all diagram types used by shipped ArcKit commands. The SKILL.md body SHALL contain a table mapping diagram types to reference files and the ArcKit commands that use them.

#### Scenario: system-design is listed for UML diagram types
- **WHEN** the `plantuml-syntax/SKILL.md` "Supported Diagram Types" table is read
- **THEN** the Use Case, Class, Sequence, Component, Deployment, and State Diagram rows each list `/arckit:system-design` in the "ArcKit Commands Using It" column, in addition to any existing commands

#### Scenario: system-design is listed for activity diagrams
- **WHEN** the `plantuml-syntax/SKILL.md` "Supported Diagram Types" table is read
- **THEN** the Activity Diagram row lists `/arckit:system-design` in the "ArcKit Commands Using It" column

#### Scenario: converter picks up new reference file
- **WHEN** `python scripts/converter.py` is run
- **THEN** any new `plantuml-syntax/references/` file is copied to `extensions/arckit-codex/skills/plantuml-syntax/references/` and all other non-Claude extension variants, with no manifest changes required
