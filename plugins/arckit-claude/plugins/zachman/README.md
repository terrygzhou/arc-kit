# ArcKit — Zachman Framework

7 slash commands for the **Zachman Framework** (John A. Zachman, 1987/1992):
the 6 × 6 taxonomy that classifies architecture descriptions by six
interrogatives crossed with six perspectives. Each interrogative artefact
covers **all six perspectives** for that interrogative and renders **one
PlantUML-ArchiMate cell diagram per cell** — six per artefact, 36 in total
(pinned `!include <archimate/Archimate>`, PlantUML 1.2026.8, each Populated
cell diagram delivered as its own self-contained `.svg`).

Zachman is a taxonomy, not a method: there is no prescribed order. The
framework's value is making the undescribed visible — every artefact carries
a Perspective Coverage table (Populated / Deferred / TBD, never silent), and
the umbrella command reports all 36 cells.

| Command | Doc Type | Interrogative | ArchiMate family |
|---------|----------|---------------|------------------|
| `/arckit-zachman:zachman` | `ZACH` | — (all six) | Layer map: one element per interrogative |
| `/arckit-zachman:zachman-what` | `ZWHA` | What (Data) | Application / Business data |
| `/arckit-zachman:zachman-how` | `ZHOW` | How (Function) | Business / Application behaviour |
| `/arckit-zachman:zachman-where` | `ZWHR` | Where (Network) | Technology / Physical |
| `/arckit-zachman:zachman-who` | `ZWHO` | Who (People) | Business organisation / Motivation |
| `/arckit-zachman:zachman-when` | `ZWHEN` | When (Time) | Implementation / events |
| `/arckit-zachman:zachman-why` | `ZWHY` | Why (Motivation) | Motivation / Strategy |

All seven are single-instance artefacts (`ARC-{P}-{CODE}-v1.0.md` at the
project root); re-running a command bumps the version instead of sequencing.
Quality gates Z1–Z6 (all six perspectives, single interrogative focus,
perspective traceability, realization discipline, column cross-check,
self-contained SVG) are defined in
`references/zachman-reference.md`.

**Official sources:** Zachman, J. A. (1987). *A Framework for Information
Systems Architecture*. IBM Systems Journal 26(3). · Sowa, J. F. & Zachman,
J. A. (1992). *Extending and Formalizing the Framework for Information
Systems Architecture*. IBM Systems Journal 31(3). · Zachman, J. A. (2008).
*The Zachman Framework: The Official Concise Definition*
(ZACHMAN-01-2008-001). The 6 × 6 form is the current (v3.0) form: 1987
published 5 rows × 3 interrogatives, 1992 extended it to 5 × 6, and the
sixth row (Functioning Enterprise / Instantiation) was added later.

## Requires arckit core plugin

```bash
claude plugin install arckit
claude plugin install arckit-zachman
claude plugin enable arckit-zachman   # if it shows as disabled (community plugins install disabled by default)
```

Without `arckit` (core), `validate-arc-filename` will not recognise the
Zachman doc-type codes (`ZACH`, `ZWHA`, `ZHOW`, `ZWHR`, `ZWHO`, `ZWHEN`,
`ZWHY`).

## Configuration (userConfig)

- `default_classification` — default Document Control classification
  (PUBLIC by default).
- `organisation_name` — substituted into rendered artefacts.

## Recipe

`recipes/zachman-full.yaml` — overview first, then the six interrogatives
in a suggested (not mandatory) order: What, How, Where, Who, When, Why.
