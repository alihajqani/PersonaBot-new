"""AI_PROVIDER=claude_code: generation through the local `claude -p`.

The CLI is replaced by a small script that records its arguments and stdin and
prints a canned JSON envelope, so nothing here touches the network.
"""

from __future__ import annotations

import json
import stat
import sys
from pathlib import Path

import pytest

from personabot.errors import LLMError, LLMQuotaError, LLMResponseError
from personabot.infrastructure.llm.claude_code import ClaudeCodeClient
from personabot.infrastructure.llm.factory import build_llm_client
from personabot.settings import Settings


def fake_cli(tmp_path: Path, envelope: dict | str, *, exit_code: int = 0) -> Path:
    """A stand-in for `claude` that logs each call to calls.jsonl."""
    body = envelope if isinstance(envelope, str) else json.dumps(envelope)
    script = tmp_path / "claude"
    script.write_text(
        f"#!{sys.executable}\n"
        "import json, os, sys\n"
        f"log = open({str(tmp_path / 'calls.jsonl')!r}, 'a')\n"
        "log.write(json.dumps({'argv': sys.argv[1:], 'stdin': sys.stdin.read(),\n"
        "    'cwd': os.getcwd(),\n"
        "    'quiet': os.environ.get('CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC'),\n"
        "    'effort_env': os.environ.get('CLAUDE_EFFORT')}) + '\\n')\n"
        f"print({body!r})\n"
        f"sys.exit({exit_code})\n"
    )
    script.chmod(script.stat().st_mode | stat.S_IEXEC)
    return script


def calls(tmp_path: Path) -> list[dict]:
    return [json.loads(line) for line in (tmp_path / "calls.jsonl").read_text().splitlines()]


def client(tmp_path: Path, envelope: dict | str, **overrides) -> ClaudeCodeClient:
    settings = Settings(
        _env_file=None, ai_provider="claude_code",
        claude_cli_path=str(fake_cli(tmp_path, envelope, exit_code=overrides.pop("exit_code", 0))),
        llm_max_retries=0, **overrides,
    )
    return ClaudeCodeClient(settings)


OK = {"type": "result", "is_error": False, "result": '{"q1": "زیاد"}', "total_cost_usd": 0.0125}


class TestCall:
    @pytest.mark.asyncio
    async def test_returns_the_model_text(self, tmp_path):
        assert await client(tmp_path, OK).generate("sys", "user", 0.7) == '{"q1": "زیاد"}'

    @pytest.mark.asyncio
    async def test_the_survey_prompt_replaces_claude_codes_and_nothing_else_loads(self, tmp_path):
        await client(tmp_path, OK, claude_cli_model="claude-sonnet-5-5", claude_cli_effort="low").generate(
            "SYSTEM PROMPT", "USER PROMPT", 0.7
        )

        (call,) = calls(tmp_path)
        argv = call["argv"]
        assert argv[argv.index("--system-prompt") + 1] == "SYSTEM PROMPT"
        assert argv[argv.index("--model") + 1] == "claude-sonnet-5-5"
        assert argv[argv.index("--effort") + 1] == "low"
        assert argv[argv.index("--tools") + 1] == ""
        assert argv[argv.index("--setting-sources") + 1] == ""
        assert {"-p", "--strict-mcp-config", "--no-session-persistence"} <= set(argv)
        assert argv[argv.index("--output-format") + 1] == "json"
        assert call["stdin"] == "USER PROMPT"
        assert call["quiet"] == "1"

    @pytest.mark.asyncio
    async def test_runs_outside_any_project_so_no_claude_md_is_read(self, tmp_path):
        await client(tmp_path, OK).generate("s", "u", 0.7)
        assert not (Path(calls(tmp_path)[0]["cwd"]) / "CLAUDE.md").exists()

    @pytest.mark.asyncio
    async def test_cost_is_summed_across_calls(self, tmp_path):
        backend = client(tmp_path, OK)
        await backend.generate("s", "u", 0.7)
        await backend.generate("s", "u", 0.7)
        assert backend.calls == 2
        assert backend.cost_usd == pytest.approx(0.025)


class TestClaudeCodesOwnEnvironment:
    """Run from inside a Claude Code session, the shell carries CLAUDE_EFFORT=xhigh.

    A pilot read it as this backend's setting and its children inherited it, so
    every call ran at the most expensive effort without anyone asking for it.
    """

    @pytest.mark.asyncio
    async def test_the_sessions_effort_is_not_read_or_passed_on(self, tmp_path, monkeypatch):
        monkeypatch.setenv("CLAUDE_EFFORT", "xhigh")
        backend = client(tmp_path, OK)

        await backend.generate("s", "u", 0.7)

        (call,) = calls(tmp_path)
        assert "--effort" not in call["argv"]
        assert call["effort_env"] is None


class TestErrors:
    @pytest.mark.asyncio
    async def test_a_usage_limit_is_a_quota_error(self, tmp_path):
        envelope = {"is_error": True, "result": "Claude usage limit reached. Your limit will reset at 5pm."}
        with pytest.raises(LLMQuotaError):
            await client(tmp_path, envelope).generate("s", "u", 0.7)

    @pytest.mark.asyncio
    async def test_an_empty_result_is_a_response_error(self, tmp_path):
        with pytest.raises(LLMResponseError):
            await client(tmp_path, {"is_error": False, "result": "  "}).generate("s", "u", 0.7)

    @pytest.mark.asyncio
    async def test_output_that_is_not_an_envelope_is_reported_with_the_exit_code(self, tmp_path):
        with pytest.raises(LLMError, match="exit 1"):
            await client(tmp_path, "Not logged in", exit_code=1).generate("s", "u", 0.7)


def test_the_factory_builds_it(tmp_path):
    settings = Settings(_env_file=None, ai_provider="claude_code", claude_cli_path=str(fake_cli(tmp_path, OK)))
    assert isinstance(build_llm_client(settings), ClaudeCodeClient)
