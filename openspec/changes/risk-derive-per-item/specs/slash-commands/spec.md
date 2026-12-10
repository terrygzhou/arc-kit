# slash-commands Delta — risk-derive-per-item

## MODIFIED Requirements

### Requirement: Command Execution Contract
The system SHALL make every artefact-producing command follow the same execution contract: check prerequisites (MANDATORY inputs are collected via the Template-Driven Intake Interview before generation — an unanswered MANDATORY input renders as an explicit `TBD` marker quoting its interview question and is flagged in the summary, never merely warned; RECOMMENDED inputs are noted when missing; OPTIONAL inputs are skipped silently), resolve the target project via the ArcKit Project Context hook or `scripts/bash/create-project.sh --json` (creating `projects/{NNN}-{slug}/` when no project matches), read the template from `.arckit/templates-custom/` first then fall back to `${CLAUDE_PLUGIN_ROOT}/templates/`, write large output with the `Write` tool to stay under the 32K output-token limit, show the user only a summary (not the full document), delegate heavy research (>10 WebSearch/WebFetch/MCP calls) to agents so that context is isolated, and declare `handoffs:` for the logical next steps.

A command whose output is a **derived per-item view** of an existing structured assessment register (e.g. `risk derive` over `vendors/scores.json`) SHALL apply its rule table **deterministically** — the same register and the same rule table produce the same derived view on every run — and SHALL record, for every derived item, the rule that fired and its evidence basis. Such a command SHALL NOT write or persist any artefact or doc-type code itself; its output is guidance handed off to the existing generation flow (for `risk derive`: the register-generation flow that produces the next RISK revision). The rule table lives in project config (`.arckit/risk-rules.yaml`, hand-editable, never rendered into artefacts), so project-specific triggers, thresholds, and appetite caps are configuration entries, never hardcoded command logic.

#### Scenario: prerequisite gating
- **WHEN** `/arckit:sobc` runs and no `ARC-*-STKE-*.md` exists in the target project
- **THEN** the command stops and tells the user to run `/arckit:stakeholders` first, because every SOBC benefit MUST trace to a stakeholder goal

#### Scenario: project resolution
- **WHEN** a command is invoked for a project that does not exist yet
- **THEN** the command creates `projects/{NNN}-{slug}/README.md` and `projects/{NNN}-{slug}/external/README.md` with the Write tool and sets `PROJECT_ID`/`PROJECT_PATH`, or (in commands that list it) invokes `create-project.sh --json --force --name "<name>"` to obtain the path

#### Scenario: template override precedence
- **WHEN** `.arckit/templates-custom/<name>-template.md` exists in the project root
- **THEN** the command reads the user's customized template; otherwise it reads `${CLAUDE_PLUGIN_ROOT}/templates/<name>-template.md`

#### Scenario: MANDATORY inputs are collected, not just warned
- **WHEN** a command's effective template contains sections requiring inputs that are unavailable from project artefacts, saved intake, or `user_config`
- **THEN** the command asks the user for them (one at a time, each skippable) before generation, persists the answers, and renders any skipped input as a quoted `TBD` marker listed in the summary

#### Scenario: Write-tool isolation for large output
- **WHEN** a command generates a document longer than the model's 32K output-token budget
- **THEN** the command writes the document with the `Write` tool and shows the user only a summary (artefact path, key stats, next steps)

#### Scenario: heavy research is delegated
- **WHEN** `/arckit:research`, `/arckit:datascout`, `/arckit:tenders`, `/arckit:competitors`, `/arckit:grants`, or a `gov-*` command needs to gather evidence from the web or an MCP server
- **THEN** the slash command (orchestrator tier) dispatches a reader subagent via the `Agent` tool, validates the reader's JSON against the schema, scores deterministically, and dispatches a writer subagent to render the artefact — the main thread never calls `WebSearch`/`WebFetch` directly

#### Scenario: derived per-item view is deterministic and rule-attributed
- **WHEN** `/arckit:risk derive --project=NNN` runs against a project whose rule table (`.arckit/risk-rules.yaml`) and structured assessment register (e.g. `vendors/scores.json`) exist
- **THEN** the command emits a per-item derived risk table in which every row records the rule that fired and its evidence basis, and re-running the command on unchanged inputs produces a byte-identical table

#### Scenario: derive never persists an artefact
- **WHEN** `/arckit:risk derive` produces its derived table and roll-up
- **THEN** no RISK artefact (or any doc-type artefact) is written by the command; the output is guidance handed off to the register-generation flow, which produces the next RISK revision with derived entries marked in the revision history

#### Scenario: missing rule table is a clear error, not a silent skip
- **WHEN** `/arckit:risk derive` runs and the project has no `.arckit/risk-rules.yaml`
- **THEN** the command stops and tells the user the rule table is required, pointing at the documented schema, rather than emitting an empty or guessed derived view

#### Scenario: project-specific logic stays in configuration
- **WHEN** a project needs assessment-specific triggers (e.g. gate failures, evidence-coverage thresholds, zone-weighted impact)
- **THEN** those are expressed as rule-table entries in `.arckit/risk-rules.yaml`; the command body contains no project-specific logic