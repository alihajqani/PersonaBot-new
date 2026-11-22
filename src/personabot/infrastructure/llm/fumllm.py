"""Ferdowsi University's LLM gateway (``AI_PROVIDER=fumllm``).

``POST /llm/query_unified`` with an ``X-API-Key`` header and a body of
``{query, system_prompt, server_id}``; the answer is ``{"response": str, ...}``.
See docs/specs/2026-11-22-fumllm-backend-design.md for the probes behind each
choice here. In short:

* The gateway lets one request per key *start* every ~5 s and answers anything
  earlier with **401** «Please wait N seconds…». That 401 is a rate limit, not
  a bad key, so it is retried after the server's N; any other 401 is fatal.
* Request starts are spaced by one lock shared by every task of the phase;
  requests may overlap in flight, so a few concurrent tasks keep it busy.
* There is no temperature: the model answers greedily. Variation has to come
  from the prompt (traits, response style, ``answering.day_states``).
"""

from __future__ import annotations

import asyncio
import re
import time

import httpx

from personabot.errors import LLMError, LLMQuotaError, LLMResponseError, LLMTransientError
from personabot.infrastructure.llm.client import LLMClient, backoff_delay, classify_error
from personabot.logging_setup import get_logger
from personabot.settings import Settings

log = get_logger(__name__)

_ENDPOINT = "/llm/query_unified"
_PLEASE_WAIT = re.compile(r"please\s+wait\s+(\d+(?:\.\d+)?)\s*s", re.IGNORECASE)
# Rate-limit waits are expected under load and do not spend LLM_MAX_RETRIES,
# but a key that is being hammered from elsewhere must not stall us forever.
_MAX_RATE_LIMIT_WAITS = 20
# Added to the server's own figure so the retry does not land a hair early.
_WAIT_MARGIN_SECONDS = 0.5


class FumLLMClient(LLMClient):
    def __init__(
        self, settings: Settings, *, transport: httpx.AsyncBaseTransport | None = None
    ) -> None:
        self._settings = settings
        self._interval = settings.fumllm_min_interval_seconds
        self._lock = asyncio.Lock()
        self._next_start = 0.0
        self._sleep = asyncio.sleep
        self._warned_temperature = False
        self.calls = 0
        self.prompt_tokens = 0
        self.completion_tokens = 0

        if transport is None:
            transport = httpx.AsyncHTTPTransport(
                local_address="0.0.0.0" if settings.fumllm_force_ipv4 else None,
            )
        # trust_env=False: HTTPS_PROXY in the operator's shell points at a
        # tunnel that cannot reach a campus-internal host.
        self._http = httpx.AsyncClient(
            base_url=settings.fumllm_base_url.rstrip("/"),
            timeout=float(settings.llm_timeout_seconds),
            trust_env=False,
            transport=transport,
        )

    async def generate(
        self, system_prompt: str, user_prompt: str, temperature: float
    ) -> str:
        if not self._warned_temperature:
            log.info("FUM LLM has no temperature setting; the model answers greedily.")
            self._warned_temperature = True

        failures = 0
        waits = 0
        while True:
            await self._wait_turn()
            try:
                return await self._call(system_prompt, user_prompt)
            except LLMQuotaError as error:
                waits += 1
                if waits > _MAX_RATE_LIMIT_WAITS:
                    raise
                delay = (error.retry_after or self._interval or 5.0) + _WAIT_MARGIN_SECONDS
                self._push_back(delay)
                log.info("FUM LLM asked us to wait; next request in %.1fs.", delay)
            except LLMError as error:
                if not getattr(error, "retryable", False):
                    raise
                failures += 1
                if failures > self._settings.llm_max_retries:
                    raise
                delay = backoff_delay(failures)
                log.warning(
                    "FUM LLM call failed (%s). Retry %d/%d in %.1fs.",
                    error, failures, self._settings.llm_max_retries, delay,
                )
                await self._sleep(delay)

    async def _wait_turn(self) -> None:
        """Block until this request may start, then book the next slot."""
        async with self._lock:
            now = time.monotonic()
            start = max(now, self._next_start)
            if start > now:
                await self._sleep(start - now)
            self._next_start = start + self._interval

    def _push_back(self, delay: float) -> None:
        self._next_start = max(self._next_start, time.monotonic() + delay)

    async def _call(self, system_prompt: str, user_prompt: str) -> str:
        body = {
            "query": user_prompt,
            "system_prompt": system_prompt,
            "server_id": self._settings.fumllm_server_id,
        }
        headers = {"X-API-Key": self._settings.fumllm_api_key.get_secret_value()}
        try:
            response = await self._http.post(_ENDPOINT, json=body, headers=headers)
        except httpx.HTTPError as exc:
            raise classify_error(exc) from exc

        status = response.status_code
        if status != 200:
            raise _status_error(status, _detail(response))

        try:
            payload = response.json()
        except ValueError as exc:
            raise LLMResponseError(f"FUM LLM returned non-JSON: {response.text[:200]!r}") from exc
        text = payload.get("response") if isinstance(payload, dict) else None
        if not isinstance(text, str) or not text.strip():
            raise LLMResponseError(f"FUM LLM returned no text: {str(payload)[:200]!r}")

        usage = payload.get("usage") or {}
        self.calls += 1
        self.prompt_tokens += int(usage.get("prompt_tokens") or 0)
        self.completion_tokens += int(usage.get("completion_tokens") or 0)
        return text

    async def aclose(self) -> None:
        if self.calls:
            log.info(
                "FUM LLM: %d call(s), %d prompt + %d completion tokens.",
                self.calls, self.prompt_tokens, self.completion_tokens,
            )
        await self._http.aclose()


def _detail(response: httpx.Response) -> str:
    try:
        payload = response.json()
    except ValueError:
        return response.text.strip()[:300]
    if isinstance(payload, dict) and "detail" in payload:
        return str(payload["detail"])
    return str(payload)[:300]


def _status_error(status: int, detail: str) -> LLMError:
    wait = _PLEASE_WAIT.search(detail)
    if wait and status in (401, 429):
        return LLMQuotaError(
            f"HTTP {status}: {detail}", retry_after=float(wait.group(1)), scope="minute"
        )
    if status == 429:
        return LLMQuotaError(f"HTTP 429: {detail}", scope="minute")
    if status in (401, 403):
        return LLMError(f"HTTP {status}: {detail} (check FUMLLM_API_KEY)")
    if status >= 500 or status == 408:
        return LLMTransientError(f"HTTP {status}: {detail}")
    return LLMError(f"HTTP {status}: {detail}")
