# Claude Code as an LLM backend

- **Date:** 2026-10-20
- **Target version:** 3.3.0

## Problem

On 2026-10-20 Gemma (both `gemma-4-31b-it` and `gemma-4-26b-a4b-it`) answered
most calls with 500/429, and the Paris server reaches Gemini only through Tor
exits Google keeps rejecting (400 "location not supported", 403). Phases 2-3
stalled. The operator has a Claude account logged into Claude Code on the
workstation, but no Anthropic API key.

## Design

`AI_PROVIDER=claude_code` runs each generation through the local Claude Code
CLI in headless mode:

    claude -p --output-format json --model <CLAUDE_CLI_MODEL> [--effort <CLAUDE_CLI_EFFORT>]
           --system-prompt <system prompt> --tools "" --setting-sources ""
           --strict-mcp-config --no-session-persistence      (user prompt on stdin)

- The survey's own system prompt replaces Claude Code's; no tools, no settings,
  hooks, plugins or MCP servers are loaded, and the process runs in the temp
  directory so no `CLAUDE.md` is discovered. Measured overhead: ~800 tokens.
- `CLAUDE_CODE_DISABLE_NONESSENTIAL_TRAFFIC=1` is set for the child, which drops
  a side call to a small model on every invocation.
- Authentication is whatever Claude Code is logged in with; nothing is read or
  copied by PersonaBot.
- The JSON envelope's `result` is returned; `total_cost_usd` is summed per
  process and logged when the phase ends, so a pilot run prints its cost.
- Temperature cannot be set through the CLI and is ignored (logged once).
- Errors: `is_error` envelopes and non-JSON output are classified with the
  existing word lists (usage/rate limit → quota, overloaded/timeout →
  transient); a process that exceeds `LLM_TIMEOUT_SECONDS` is killed and the
  call is retried as transient, with the same backoff as the other backends.

Settings: `CLAUDE_CLI_PATH` (default `claude`), `CLAUDE_CLI_MODEL` (default
`claude-opus-5-5`), `CLAUDE_CLI_EFFORT` (default unset = the model's own
default). Not `CLAUDE_*`: Claude Code exports `CLAUDE_EFFORT` into its own
shells, and a pilot launched from a session picked it up; it is also removed
from the child's environment.

## Not changed

Prompts, chunking, completeness checks, careless respondents — the pipeline is
backend-agnostic. Runs only where Claude Code is installed and logged in (the
workstation, not Paris); answers are then copied to the submitting machine.
