"""Claude through the local Claude Code CLI in headless mode (``claude -p``).

For a workstation where Claude Code is logged in but there is no API key. See
docs/specs/2026-10-20-claude-code-backend-design.md.
"""

from __future__ import annotations

import asyncio
import json
import os
import tempfile

from personabot.errors import LLMError, LLMResponseError, LLMTransientError
from personabot.infrastructure.llm.client import LLMClient, backoff_delay, classify_error
from personabot.logging_setup import get_logger
from personabot.settings import Settings

log = get_logger(__name__)


class ClaudeCodeClient(LLMClient):
    """One ``claude -p`` process per generation.

    The survey's system prompt replaces Claude Code's own, and tools, settings,
    hooks, plugins and MCP servers are all switched off, so the model sees the
    prompts the other backends send plus ~800 tokens of CLI overhead.
    """

    def __init__(self, settings: Settings) -> None:
        self._settings = settings
        self.calls = 0
        self.cost_usd = 0.0
        self._warned_temperature = False

    async def generate(
        self, system_prompt: str, user_prompt: str, temperature: float
    ) -> str:
        if not self._warned_temperature:
            log.info("Claude Code cannot set a temperature; the model's default is used.")
            self._warned_temperature = True

        attempts = 0
        while True:
            try:
                return await self._call(system_prompt, user_prompt)
            except LLMError as error:
                if not getattr(error, "retryable", False):
                    raise
                attempts += 1
                if attempts > self._settings.llm_max_retries:
                    raise
                delay = backoff_delay(attempts)
                log.warning(
                    "Claude Code call failed (%s). Retry %d/%d in %.1fs.",
                    error, attempts, self._settings.llm_max_retries, delay,
                )
                await asyncio.sleep(delay)

    async def _call(self, system_prompt: str, user_prompt: str) -> str:
        settings = self._settings
        args = [
            settings.claude_cli_path, "-p", "--output-format", "json",
            "--model", settings.claude_cli_model,
            "--system-prompt", system_prompt,
            "--tools", "", "--setting-sources", "",
            "--strict-mcp-config", "--no-session-persistence",
        ]
        if settings.claude_cli_effort:
            args += ["--effort", settings.claude_cli_effort]
        # Launched from a Claude Code session, the shell carries that session's
        # CLAUDE_EFFORT, which the child would silently adopt.
        env = {k: v for k, v in os.environ.items() if k != "CLAUDE_EFFORT"}
        env["CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC"] = "1"

        process = await asyncio.create_subprocess_exec(
            *args,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            # Outside every project, so no CLAUDE.md is discovered and loaded.
            cwd=tempfile.gettempdir(),
            env=env,
        )
        try:
            stdout, stderr = await asyncio.wait_for(
                process.communicate(user_prompt.encode("utf-8")),
                timeout=settings.llm_timeout_seconds,
            )
        except asyncio.TimeoutError:
            process.kill()
            await process.wait()
            raise LLMTransientError(
                f"claude -p took longer than {settings.llm_timeout_seconds}s"
            ) from None

        try:
            envelope = json.loads(stdout)
        except json.JSONDecodeError:
            detail = (stdout or stderr).decode("utf-8", "replace").strip()[-300:]
            raise classify_error(
                RuntimeError(f"claude -p exit {process.returncode}: {detail}")
            ) from None

        self.calls += 1
        self.cost_usd += float(envelope.get("total_cost_usd") or 0.0)

        text = envelope.get("result") or ""
        if envelope.get("is_error"):
            raise classify_error(RuntimeError(f"claude -p: {text or envelope.get('subtype')}"))
        if not text.strip():
            raise LLMResponseError("claude -p returned an empty result")
        return text

    async def aclose(self) -> None:
        if self.calls:
            log.info(
                "Claude Code: %d call(s), $%.4f (%s, $%.4f per call).",
                self.calls, self.cost_usd, self._settings.claude_cli_model,
                self.cost_usd / self.calls,
            )
