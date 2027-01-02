# EYWA-410 — Security Review Baseline (QA, todo step)

Baseline established by QA Engineer before handoff to Discover
(Security & Compliance Architect). Scope: the ArcKit repo itself at
`cdcfdd48` — Python CLI (`src/arckit_cli/`), install scripts, and the
Claude plugin hooks — not a user project's architecture. Findings use
the REVIEW PROTOCOL v1.1 tags: `[BLOCKING]` gates a transition,
`[NON-BLOCKING]` rides along as comments/follow-ups.

## What was checked

- `grep` for `shell=True`, `os.system`, `eval(`, `exec(`, `yaml.load(`,
  `pickle` in `src/`, `scripts/`, `install.sh`: none found. All
  `subprocess.run` calls use argument lists, no `shell=True`.
- Tracked-file scan for `sk-ant-…`, `ghp_…`, `AKIA…`, `xox…` token
  shapes: no committed literals.
- LLM config resolution (`src/arckit_cli/llm.py` `resolve_config`):
  precedence CLI > config file > env; trailing `/v1` normalised.
  API key falls back to `OPENAI_API_KEY`; empty key is allowed for
  local endpoints. No TLS verification setting is exposed — `httpx`
  defaults apply.
- Secret hooks: `secret-detection.mjs` / `secret-file-scanner.mjs`
  pattern blocks kept in sync by `tests/plugin/scanner-reference-guard.test.mjs`
  (36 pass). Reference guard correctly allows `var.x`, `os.environ[...]`
  etc. while blocking literal values.
- `install.sh`: installs from `git+https://github.com/terrygzhou/arc-kit.git`
  via uv/pipx/pip; `set -euo pipefail`; no checksum pinning.

## Findings

| # | Severity | Finding | Evidence / status |
|---|----------|---------|-------------------|
| 1 | [BLOCKING] | LLM `Read`/`Write`/`Glob` tools accepted absolute paths and `../`, so a model (nudged by artifact content) could read/write outside the project root, e.g. `~/.ssh`, `~/.config/arckit`. | Fixed in this run: `_confine_to_project()` in `src/arckit_cli/llm.py` resolves (symlink-aware) and requires the result inside the project root; absolute paths *inside* the root still work. Tests: `tests/plugin/test_llm_tool_confinement.py` (10 pass, incl. symlink escape and no-file-created-on-escape). |
| 2 | [NON-BLOCKING] | `install.sh` / `install.ps1` fetch `main` unpinned, no checksum — `curl \| bash` trust is implicit. | Left as a design decision for Discover/Build: pin a release tag or verify a SHA-256. Recorded, not changed. |
| 3 | [NON-BLOCKING] | `llm.api_key` may be stored in plaintext in the config file when set via CLI (`arckit config set`). | Env-var fallback already exists (`OPENAI_API_KEY`); preferring env for cloud endpoints is a Discover recommendation. |
| 4 | [NON-BLOCKING] | Pre-existing test-env gaps (not code defects): `tests/plugin/test_byo_llm.py` 6 async tests need `pytest-asyncio` (absent here, same 6 fail on the base commit); `tests/plugin/test_commands_structure.py` 2 failures on `principles-compliance.md` missing `$ARGUMENTS` handoff placeholder (718 passed). | Verified identical before/after this change via `git stash`. Worth a small fix in Build; does not gate security. |

## Test evidence (this run)

- `pytest tests/plugin/test_llm_tool_confinement.py tests/plugin/test_build_resilience.py` — 25 passed.
- `node tests/plugin/scanner-reference-guard.test.mjs` — 36 pass, 0 fail.
- `node tests/plugin/test_hook_utils.mjs` — pass.
- `pytest tests/plugin/test_config.py tests/plugin/test_commands_structure.py` — 718 passed, 2 failed (pre-existing, finding 4).

## Handoff to Discover

Discover should: confirm the confinement fix covers the generated
extensions that reuse `llm.py` logic (Codex/OpenCode/Copilot share the
Python CLI, so no per-extension change expected), decide findings 2–3
(pinning / key storage), and scope the risk register from here. QA
verifies against findings 1 and 4 at the Verify step.
