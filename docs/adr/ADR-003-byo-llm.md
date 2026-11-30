# ADR-003: BYO-LLM — Any OpenAI-Compatible Endpoint

> **Status**: Accepted | **Date**: 2026-11-30 | **Deciders**: Chief Engineer (fork maintainer)

## Context

ArcKit is a fork of `tractorjuice/arc-kit`. We deliberately diverge from upstream along four axes. The third is BYO-LLM: the CLI must work against any OpenAI-compatible endpoint, not just a single vendor.

## Decision

`src/arckit_cli/` is a real CLI (`arckit init`, `build`, `local`, `config`, `check`, `version`, `migrate-classification`):

- `arckit build` parses recipe YAML → DAG → waves → parallel LLM execution with a tool-use loop (Read/Write/Glob), per-wave git commits, state persistence, `--resume`, `--plan`, `--target`, `--refresh`, graceful SIGTERM/SIGINT, and post-build ArchiMate diagram consolidation.
- Config precedence is explicit: CLI flags > env > project `.arckit/config.yaml` > global (platformdirs).
- `arckit local setup/status/test` wizard + health ping for local endpoints.
- Providers: openai-compatible / openai / anthropic / ollama.

## Consequences

- **Positive**: zero lock-in; any OpenAI-compatible endpoint (vLLM, SGLang, Ollama, OpenAI, Anthropic-compatible proxies) works.
- **Negative**: retry/timeout/health-check behaviour must be robust across heterogeneous endpoints; the CLI is a larger surface to maintain.
- **Mitigation**: 30+ BYO-LLM tests in `tests/plugin/test_byo_llm.py`; explicit precedence chain documented in the README.

## Evidence

- `src/arckit_cli/llm.py`, `src/arckit_cli/__init__.py`, `src/arckit_cli/recipe.py`, `src/arckit_cli/config.py`, `src/arckit_cli/state.py`
- `tests/plugin/test_byo_llm.py`
