# Changelog

## [Unreleased]

- **New `arckit-zachman` overlay plugin.** Seven commands for the Zachman
  Framework (6 × 6 interrogative × perspective taxonomy), each interrogative
  rendered as a PlantUML-ArchiMate view (pinned `!include
  <archimate/Archimate>`, PlantUML 1.2026.8, self-contained `.svg` delivery):

  | Command | Doc Type | Interrogative |
  |---|---|---|
  | `zachman` | `ZACH` | All six — 6 × 6 coverage matrix + interrogative→ArchiMate layer map |
  | `zachman-what` | `ZWHA` | What (Data) |
  | `zachman-how` | `ZHOW` | How (Function) |
  | `zachman-where` | `ZWHR` | Where (Network) |
  | `zachman-who` | `ZWHO` | Who (People) |
  | `zachman-when` | `ZWHEN` | When (Time) |
  | `zachman-why` | `ZWHY` | Why (Motivation) |

- All seven doc-types registered (single-instance) in `doc-types.mjs` and the
  `/arckit:pages` allow-list.
- `references/zachman-reference.md` carries the full 6 × 6 cell catalogue,
  the interrogative → ArchiMate mapping, and quality gates Z1–Z6.
- Recipe: `zachman-full.yaml` (overview, then the six interrogatives).
