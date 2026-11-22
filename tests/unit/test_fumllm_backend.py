"""AI_PROVIDER=fumllm: the FUM LLM gateway (`/llm/query_unified`).

httpx's MockTransport stands in for the server, so nothing here touches the
network. `_sleep` is replaced to record waits instead of taking them.
"""

from __future__ import annotations

import json

import httpx
import pytest

from personabot.errors import ConfigError, LLMError, LLMResponseError, LLMTransientError
from personabot.infrastructure.llm.factory import build_llm_client
from personabot.infrastructure.llm.fumllm import FumLLMClient
from personabot.settings import Settings

OK = {
    "response": '{"q1": "زیاد"}',
    "usage": {"prompt_tokens": 39, "total_tokens": 56, "completion_tokens": 17},
    "log_id": 0,
    "model": "gemma4",
}
PLEASE_WAIT = {"detail": "Please wait 5 seconds before sending another request."}
BAD_KEY = {"detail": "Invalid API Key"}


def settings(**overrides) -> Settings:
    values = {
        "_env_file": None,
        "ai_provider": "fumllm",
        "fumllm_api_key": "secret-key",
        "fumllm_min_interval_seconds": 0.0,
        "llm_max_retries": 2,
    }
    values.update(overrides)
    return Settings(**values)


class Server:
    """Replays canned (status, body) pairs and records every request."""

    def __init__(self, *replies: tuple[int, dict | str]) -> None:
        self.replies = list(replies)
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        status, body = self.replies.pop(0) if len(self.replies) > 1 else self.replies[0]
        if isinstance(body, str):
            return httpx.Response(status, text=body)
        return httpx.Response(status, json=body)


def client(server: Server, **overrides) -> tuple[FumLLMClient, list[float]]:
    sleeps: list[float] = []

    async def fake_sleep(seconds: float) -> None:
        sleeps.append(seconds)

    fum = FumLLMClient(settings(**overrides), transport=httpx.MockTransport(server))
    fum._sleep = fake_sleep
    return fum, sleeps


class TestRequest:
    async def test_returns_the_model_text(self):
        fum, _ = client(Server((200, OK)))
        assert await fum.generate("sys", "user", 0.7) == '{"q1": "زیاد"}'

    async def test_sends_key_header_and_the_three_fields(self):
        server = Server((200, OK))
        fum, _ = client(server, fumllm_server_id=3)
        await fum.generate("SYSTEM", "USER", 0.7)

        (request,) = server.requests
        assert request.method == "POST"
        assert request.url == "https://fumllm.um.ac.ir/llm/query_unified"
        assert request.headers["X-API-Key"] == "secret-key"
        assert json.loads(request.content) == {
            "query": "USER", "system_prompt": "SYSTEM", "server_id": 3,
        }

    async def test_counts_calls_and_tokens(self):
        fum, _ = client(Server((200, OK)))
        await fum.generate("s", "u", 0.7)
        await fum.generate("s", "u", 0.7)
        assert fum.calls == 2
        assert fum.prompt_tokens == 78
        assert fum.completion_tokens == 34


class TestErrors:
    async def test_please_wait_is_a_rate_limit_and_is_retried(self):
        server = Server((401, PLEASE_WAIT), (200, OK))
        fum, sleeps = client(server)
        assert await fum.generate("s", "u", 0.7) == '{"q1": "زیاد"}'
        assert len(server.requests) == 2
        # The server's own number is honoured before the next start.
        assert sleeps and sleeps[-1] >= 5

    async def test_please_wait_does_not_spend_the_transient_retry_budget(self):
        server = Server(*[(401, PLEASE_WAIT)] * 4, (200, OK))
        fum, _ = client(server, llm_max_retries=1)
        assert await fum.generate("s", "u", 0.7)
        assert len(server.requests) == 5

    async def test_a_wrong_key_is_fatal_at_once(self):
        server = Server((401, BAD_KEY))
        fum, _ = client(server)
        with pytest.raises(LLMError) as raised:
            await fum.generate("s", "u", 0.7)
        assert not getattr(raised.value, "retryable", False)
        assert "Invalid API Key" in str(raised.value)
        assert len(server.requests) == 1

    async def test_server_errors_are_retried_then_surface(self):
        server = Server((500, "Internal Server Error"))
        fum, _ = client(server, llm_max_retries=2)
        with pytest.raises(LLMTransientError):
            await fum.generate("s", "u", 0.7)
        assert len(server.requests) == 3

    async def test_a_server_error_that_recovers(self):
        server = Server((500, "Internal Server Error"), (200, OK))
        fum, _ = client(server)
        assert await fum.generate("s", "u", 0.7)

    async def test_an_empty_response_is_unusable(self):
        server = Server((200, {**OK, "response": "  "}))
        fum, _ = client(server, llm_max_retries=0)
        with pytest.raises(LLMResponseError):
            await fum.generate("s", "u", 0.7)

    async def test_a_body_without_response_is_unusable(self):
        server = Server((200, {"detail": "something else"}))
        fum, _ = client(server, llm_max_retries=0)
        with pytest.raises(LLMResponseError):
            await fum.generate("s", "u", 0.7)


class TestPacing:
    async def test_request_starts_are_spaced_by_the_interval(self):
        """The limit counts starts, so the third start waits two intervals."""
        fum, sleeps = client(Server((200, OK)), fumllm_min_interval_seconds=6.0)
        for _ in range(3):
            await fum.generate("s", "u", 0.7)
        # The clock does not move under the fake sleep, so waits accumulate.
        assert sleeps == pytest.approx([6.0, 12.0], abs=0.05)

    async def test_no_interval_no_waiting(self):
        fum, sleeps = client(Server((200, OK)))
        for _ in range(3):
            await fum.generate("s", "u", 0.7)
        assert sleeps == []


class TestWiring:
    def test_factory_builds_it(self):
        assert isinstance(build_llm_client(settings()), FumLLMClient)

    def test_a_missing_key_is_refused_before_the_phase(self):
        with pytest.raises(ConfigError, match="FUMLLM_API_KEY"):
            settings(fumllm_api_key="").require_llm_ready()

    def test_the_environment_proxy_is_never_used(self, monkeypatch):
        monkeypatch.setenv("HTTPS_PROXY", "http://127.0.0.1:1")
        fum = FumLLMClient(settings())
        assert fum._http._trust_env is False
