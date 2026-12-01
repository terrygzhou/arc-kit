"""Tests for BYO LLM — local endpoint wiring, retry logic, and build command flags."""

import os
import sys
from pathlib import Path
from unittest.mock import patch, MagicMock, AsyncMock
from dataclasses import asdict

import httpx
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

from arckit_cli.llm import (
    LLMConfig,
    resolve_config,
    call_llm,
    _RETRY_DELAYS,
    _fit_max_tokens,
    _estimate_prompt_tokens,
)
from arckit_cli.local import _load_config, _save_config, _ping_endpoint
from arckit_cli import build  # CLI command


# ---------------------------------------------------------------------------
# LLMConfig — dataclass
# ---------------------------------------------------------------------------

def test_llm_config_defaults():
    cfg = LLMConfig(
        provider="openai-compatible",
        base_url="http://127.0.0.1:8080",
        model="Qwen3.6-27B",
        api_key="",
    )
    assert cfg.max_tokens == 128000
    assert cfg.temperature == 0.0
    assert cfg.base_url == "http://127.0.0.1:8080"


def test_llm_config_serializable():
    cfg = LLMConfig(
        provider="ollama",
        base_url="http://127.0.0.1:11434",
        model="llama3",
        api_key="",
        max_tokens=4096,
        temperature=0.7,
    )
    d = asdict(cfg)
    assert d["provider"] == "ollama"
    assert d["max_tokens"] == 4096


# ---------------------------------------------------------------------------
# resolve_config — precedence chain
# ---------------------------------------------------------------------------

def test_resolve_requires_base_url():
    """Missing base URL raises RuntimeError."""
    env = {k: v for k, v in os.environ.items() if k not in ("LLM_BASE_URL", "LLM_MODEL", "OPENAI_API_KEY")}
    with patch.dict(os.environ, env, clear=True):
        with patch("arckit_cli.llm._load_config", return_value={}):
            with pytest.raises(RuntimeError, match="No LLM base URL"):
                resolve_config()


def test_resolve_requires_model():
    """Missing model raises RuntimeError."""
    env = {k: v for k, v in os.environ.items() if k not in ("LLM_BASE_URL", "LLM_MODEL", "OPENAI_API_KEY")}
    with patch.dict(os.environ, env, clear=True):
        with patch("arckit_cli.llm._load_config", return_value={"llm": {"base_url": "http://localhost:8080"}}):
            with pytest.raises(RuntimeError, match="No LLM model"):
                resolve_config()


def test_resolve_cli_overrides_config():
    """CLI flags win over config file."""
    with patch("arckit_cli.llm._load_config", return_value={"llm": {
        "base_url": "http://old:8000",
        "model": "old-model",
    }}):
        cfg = resolve_config(cli_base_url="http://cli:9000", cli_model="new-model")
    assert cfg.base_url == "http://cli:9000"
    assert cfg.model == "new-model"


def test_resolve_env_fills_gap():
    """Env vars fill in when CLI flags are absent."""
    env = {k: v for k, v in os.environ.items() if k not in ("LLM_BASE_URL", "LLM_MODEL", "OPENAI_API_KEY")}
    env["LLM_BASE_URL"] = "http://env:7000"
    env["LLM_MODEL"] = "env-model"
    with patch.dict(os.environ, env, clear=True):
        with patch("arckit_cli.llm._load_config", return_value={}):
            cfg = resolve_config()
    assert cfg.base_url == "http://env:7000"
    assert cfg.model == "env-model"


def test_resolve_precedence_chain():
    """CLI > env > config file for every field."""
    env = {k: v for k, v in os.environ.items() if k not in ("LLM_BASE_URL", "LLM_MODEL", "OPENAI_API_KEY")}
    env["LLM_BASE_URL"] = "http://env:7000"
    env["LLM_MODEL"] = "env-model"
    with patch.dict(os.environ, env, clear=True):
        with patch("arckit_cli.llm._load_config", return_value={"llm": {
            "base_url": "http://config:6000",
            "model": "config-model",
        }}):
            cfg = resolve_config(cli_base_url="http://cli:5000", cli_model="cli-model")
    assert cfg.base_url == "http://cli:5000"
    assert cfg.model == "cli-model"


# ---------------------------------------------------------------------------
# call_llm — retry logic
# ---------------------------------------------------------------------------

def _mock_client(post_fn):
    """Return a mock httpx.AsyncClient that calls post_fn."""
    client = MagicMock()
    client.post = AsyncMock(side_effect=post_fn)
    client.__aenter__ = AsyncMock(return_value=client)
    client.__aexit__ = AsyncMock(return_value=None)
    return client


CONFIG = LLMConfig(
    provider="openai-compatible",
    base_url="http://localhost:8080",
    model="test",
    api_key="",
)


@pytest.mark.asyncio
async def test_call_retries_on_connect_error():
    """ConnectError triggers retry with backoff."""
    calls = []

    async def post(*a, **kw):
        calls.append(True)
        if len(calls) < 3:
            raise httpx.ConnectError("refused")
        resp = MagicMock()
        resp.status_code = 200
        resp.json.return_value = {"choices": [{"message": {"content": "OK"}}]}
        return resp

    with patch("arckit_cli.llm.httpx.AsyncClient", return_value=_mock_client(post)):
        with patch("arckit_cli.llm.asyncio.sleep", new_callable=AsyncMock):
            result = await call_llm(messages=[{"role": "user", "content": "hi"}], tools=[], config=CONFIG)

    assert len(calls) == 3  # 1 initial + 2 retries
    assert result["choices"][0]["message"]["content"] == "OK"


@pytest.mark.asyncio
async def test_call_exhausts_retries():
    """After 4 attempts (3 retries), raises RuntimeError."""
    async def post(*a, **kw):
        raise httpx.ConnectError("refused")

    with patch("arckit_cli.llm.httpx.AsyncClient", return_value=_mock_client(post)):
        with patch("arckit_cli.llm.asyncio.sleep", new_callable=AsyncMock):
            with pytest.raises(RuntimeError, match="after 4 attempts"):
                await call_llm(messages=[{"role": "user", "content": "hi"}], tools=[], config=CONFIG)


@pytest.mark.asyncio
async def test_call_retries_on_429():
    """HTTP 429 rate limit triggers retry."""
    calls = []

    async def post(*a, **kw):
        calls.append(True)
        if len(calls) == 1:
            resp = MagicMock()
            resp.status_code = 429
            resp.text = "rate limited"
            resp.request = MagicMock()
            return resp
        resp = MagicMock()
        resp.status_code = 200
        resp.json.return_value = {"choices": [{"message": {"content": "OK"}}]}
        return resp

    with patch("arckit_cli.llm.httpx.AsyncClient", return_value=_mock_client(post)):
        with patch("arckit_cli.llm.asyncio.sleep", new_callable=AsyncMock):
            result = await call_llm(messages=[{"role": "user", "content": "hi"}], tools=[], config=CONFIG)

    assert len(calls) == 2
    assert result["choices"][0]["message"]["content"] == "OK"


@pytest.mark.asyncio
async def test_call_no_retry_on_500():
    """HTTP 500 is NOT retried — raised immediately."""
    async def post(*a, **kw):
        resp = MagicMock()
        resp.status_code = 500
        resp.text = "Internal Server Error"
        resp.request = MagicMock()
        return resp

    with patch("arckit_cli.llm.httpx.AsyncClient", return_value=_mock_client(post)):
        with pytest.raises(httpx.HTTPStatusError):
            await call_llm(messages=[{"role": "user", "content": "hi"}], tools=[], config=CONFIG)


@pytest.mark.asyncio
async def test_call_retries_on_timeout():
    """Timeout triggers retry."""
    calls = []

    async def post(*a, **kw):
        calls.append(True)
        if len(calls) < 2:
            raise httpx.TimeoutException("timed out")
        resp = MagicMock()
        resp.status_code = 200
        resp.json.return_value = {"choices": [{"message": {"content": "OK"}}]}
        return resp

    with patch("arckit_cli.llm.httpx.AsyncClient", return_value=_mock_client(post)):
        with patch("arckit_cli.llm.asyncio.sleep", new_callable=AsyncMock):
            result = await call_llm(messages=[{"role": "user", "content": "hi"}], tools=[], config=CONFIG)

    assert len(calls) == 2
    assert result["choices"][0]["message"]["content"] == "OK"


# ---------------------------------------------------------------------------
# local.py — ping & config
# ---------------------------------------------------------------------------

def test_ping_endpoint_success():
    """Ping returns connected=True for 200 response."""
    mock_resp = MagicMock()
    mock_resp.status_code = 200
    mock_resp.json.return_value = {
        "usage": {"prompt_tokens": 5, "completion_tokens": 1},
        "choices": [{"message": {"content": "OK"}}],
    }
    with patch("arckit_cli.local.httpx.post", return_value=mock_resp):
        result = _ping_endpoint("http://localhost:8080", "test-model")
    assert result["connected"] is True
    assert result["status"] == 200


def test_ping_endpoint_failure():
    """Ping returns connected=False for non-200 response."""
    mock_resp = MagicMock()
    mock_resp.status_code = 401
    with patch("arckit_cli.local.httpx.post", return_value=mock_resp):
        result = _ping_endpoint("http://localhost:8080", "test-model")
    assert result["connected"] is False
    assert result["status"] == 401


def test_ping_endpoint_connect_error():
    """Ping raises ConnectError for unreachable endpoints."""
    with patch("arckit_cli.local.httpx.post", side_effect=httpx.ConnectError("refused")):
        with pytest.raises(httpx.ConnectError):
            _ping_endpoint("http://localhost:9999", "test-model")


def test_config_save_load(tmp_path, monkeypatch):
    """Config save/load round-trips LLM values."""
    from arckit_cli import local

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(
        "arckit_cli.config.DEFAULT_GLOBAL_CONFIG_DIR",
        tmp_path / "config",
    )

    cfg = {"llm": {"base_url": "http://127.0.0.1:8080", "model": "Qwen3.6-27B"}}
    local._save_config(cfg)

    loaded = local._load_config()
    assert loaded["llm"]["base_url"] == "http://127.0.0.1:8080"
    assert loaded["llm"]["model"] == "Qwen3.6-27B"


def test_resolve_config_reads_real_config_file(tmp_path, monkeypatch):
    """P0 regression (unmocked): persisted llm block must flow through resolve_config."""
    from arckit_cli import llm

    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr("arckit_cli.config.DEFAULT_GLOBAL_CONFIG_DIR", tmp_path / "global")
    for var in ("LLM_BASE_URL", "LLM_MODEL", "OPENAI_API_KEY"):
        monkeypatch.delenv(var, raising=False)

    proj = tmp_path / ".arckit" / "config.yaml"
    proj.parent.mkdir(parents=True)
    proj.write_text("llm:\n  base_url: http://file:9\n  model: file-model\n")

    cfg = llm.resolve_config()
    assert cfg.base_url == "http://file:9"
    assert cfg.model == "file-model"

    # CLI flags still win over the file
    cfg2 = llm.resolve_config(cli_base_url="http://cli:1", cli_model="cli-model")
    assert cfg2.base_url == "http://cli:1"
    assert cfg2.model == "cli-model"


# ---------------------------------------------------------------------------
# __init__.py — build command flags
# ---------------------------------------------------------------------------

def test_build_command_has_byo_llm_flags():
    """arckit build exposes --base-url, --model, --config, --parallel, --resume."""
    import inspect
    sig = inspect.signature(build)
    params = list(sig.parameters.keys())
    for flag in ("base_url", "model", "config", "parallel", "resume"):
        assert flag in params, f"Missing flag: {flag}"


# ---------------------------------------------------------------------------
# Retry delay schedule
# ---------------------------------------------------------------------------

def test_retry_delays_exist():
    """Retry schedule has 3 delays (max 4 attempts)."""
    assert len(_RETRY_DELAYS) == 3
    assert _RETRY_DELAYS == [2.0, 4.0, 8.0]


# ---------------------------------------------------------------------------
# Context-window fitting (regression: prompt + max_tokens exceeded context)
# ---------------------------------------------------------------------------

def test_llm_config_defaults_context_window():
    """context_window defaults to the same 128000 as max_tokens."""
    cfg = LLMConfig(
        provider="openai-compatible",
        base_url="http://127.0.0.1:8080",
        model="Qwen3.8-27B-NVFP4",
        api_key="",
    )
    assert cfg.context_window == 128000


def test_fit_max_tokens_caps_to_context_window():
    """When prompt + max_tokens would exceed the window, max_tokens is capped."""
    cfg = LLMConfig(
        provider="openai-compatible",
        base_url="http://x",
        model="m",
        api_key="",
        max_tokens=128000,
        context_window=128000,
    )
    # ~8000-char prompt + tool schemas -> estimate well above 0
    messages = [{"role": "user", "content": "x" * 8000}]
    fitted = _fit_max_tokens(messages, [], cfg)
    assert fitted < 128000
    # prompt + fitted must stay under the context window (reserve included)
    prompt_tokens = _estimate_prompt_tokens(messages, [])
    assert prompt_tokens + fitted + 1024 <= 128000
    assert fitted >= 256


def test_fit_max_tokens_unchanged_when_fits():
    """A small max_tokens is passed through untouched when it already fits."""
    cfg = LLMConfig(
        provider="openai-compatible",
        base_url="http://x",
        model="m",
        api_key="",
        max_tokens=1024,
        context_window=128000,
    )
    messages = [{"role": "user", "content": "hi"}]
    assert _fit_max_tokens(messages, [], cfg) == 1024


def test_fit_max_tokens_floor():
    """Huge prompt never drives the completion budget below the floor."""
    cfg = LLMConfig(
        provider="openai-compatible",
        base_url="http://x",
        model="m",
        api_key="",
        max_tokens=128000,
        context_window=4096,
    )
    messages = [{"role": "user", "content": "x" * 100000}]
    assert _fit_max_tokens(messages, [], cfg) == 256


@pytest.mark.asyncio
async def test_call_llm_sends_fitted_max_tokens():
    """The wire request uses the fitted completion budget, not the raw default."""
    cfg = LLMConfig(
        provider="openai-compatible",
        base_url="http://localhost:8080",
        model="test",
        api_key="",
        max_tokens=128000,
        context_window=128000,
    )
    captured = {}

    async def post(url, json=None, headers=None):
        captured["body"] = json
        resp = MagicMock()
        resp.status_code = 200
        resp.json.return_value = {"choices": [{"message": {"content": "OK"}}]}
        return resp

    messages = [{"role": "user", "content": "x" * 8000}]
    with patch("arckit_cli.llm.httpx.AsyncClient", return_value=_mock_client(post)):
        await call_llm(messages=messages, tools=[], config=cfg)

    sent = captured["body"]["max_tokens"]
    assert sent < 128000
    prompt_tokens = _estimate_prompt_tokens(messages, [])
    assert prompt_tokens + sent + 1024 <= 128000


# ---------------------------------------------------------------------------
# Real-socket smoke test — full request path against a local HTTP server
# ---------------------------------------------------------------------------

def test_call_llm_against_real_local_server():
    """End-to-end smoke test: call_llm against a real local HTTP server.

    Proves the full request path (URL construction, headers, JSON body,
    response parsing) works over a real socket — not just against a mock.
    Uses a stdlib http.server on an ephemeral port; no external endpoint.
    """
    import threading
    import json as _json
    from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

    received = {}

    class Handler(BaseHTTPRequestHandler):
        def do_POST(self):
            length = int(self.headers.get("Content-Length", 0))
            body = self.rfile.read(length)
            received["path"] = self.path
            received["headers"] = dict(self.headers)
            received["body"] = _json.loads(body)
            payload = {
                "id": "chatcmpl-smoke",
                "object": "chat.completion",
                "created": 0,
                "model": received["body"].get("model", "smoke-model"),
                "choices": [{
                    "index": 0,
                    "message": {"role": "assistant", "content": "smoke-ok"},
                    "finish_reason": "stop",
                }],
                "usage": {"prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2},
            }
            data = _json.dumps(payload).encode()
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def log_message(self, *args):
            pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        cfg = LLMConfig(
            provider="openai-compatible",
            base_url=f"http://127.0.0.1:{port}",
            model="smoke-model",
            api_key="",
        )
        import asyncio

        async def _run():
            return await call_llm(
                messages=[{"role": "user", "content": "ping"}],
                tools=[],
                config=cfg,
            )

        result = asyncio.run(_run())
        assert result["choices"][0]["message"]["content"] == "smoke-ok"
        assert received["path"].endswith("/chat/completions")
        assert received["body"]["model"] == "smoke-model"
        assert received["body"]["messages"][0]["content"] == "ping"
    finally:
        server.shutdown()
        thread.join(timeout=5)
