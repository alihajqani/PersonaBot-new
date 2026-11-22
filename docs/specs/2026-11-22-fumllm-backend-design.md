# FUM LLM backend and per-respondent day states

- **Date:** 2026-11-22
- **Target version:** 3.3.0

## Problem

Ferdowsi University of Mashhad runs Gemma (`gemma4`) behind
`https://fumllm.um.ac.ir`. It has no per-day quota of the kind that blocked
Gemini on 2026-11-21, so it is meant to become the main answering backend.
Its API is not OpenAI-compatible, and it was probed on 2026-11-22:

| Probe | Result |
|---|---|
| `POST /llm/query_unified`, header `X-API-Key`, body `{query, system_prompt, server_id}` | `200 {"response": str, "usage": {...}, "model": "gemma4"}` |
| wrong key | `401 {"detail": "Invalid API Key"}` in 0.1 s |
| a second request < 5 s after the previous one **started** | `401 {"detail": "Please wait 5 seconds before sending another request."}` |
| a request 6.5 s after a still-running 13 s one | 200 — the limit counts request starts, not completions |
| 100 Likert items (2.2k input tokens) | 200 in 17.7 s, valid JSON |
| the same prompt twice | byte-identical answers: no temperature, effectively greedy |
| JSON | sometimes raw, sometimes inside a ```` ```json ```` fence |

The host resolves only on the university's internal DNS (172.20.8.152); its
AAAA lookup hangs ~15 s behind the operator's sing-box tunnel, and
`HTTPS_PROXY` in the operator's shell points at a proxy that must not be used
for it.

## Design

### `AI_PROVIDER=fumllm`

`FumLLMClient` posts to `{FUMLLM_BASE_URL}/llm/query_unified` with httpx.

- **Pacing:** request *starts* are spaced at least `FUMLLM_MIN_INTERVAL_SECONDS`
  apart (default 6) by one lock shared by every task in the phase; requests may
  overlap in flight. `CONCURRENT_LLM_TASKS` of 3-4 keeps the pipe full.
- **"Please wait" 401** is a rate-limit signal, not an auth failure: raised as
  `LLMQuotaError(scope="minute", retry_after=<seconds in the message>)` and
  retried after that delay. Any other 401/403 is fatal (bad key). 5xx and
  transport errors are transient, with the usual backoff.
- **Network:** `trust_env=False` (no proxy from the environment) and, with
  `FUMLLM_FORCE_IPV4=True` (default), the socket binds `0.0.0.0` so only A
  records are used.
- **Temperature** is not part of the API; it is ignored and logged once.
- JSON fences are already handled by `parse_json_response`.
- Calls and tokens are counted and logged when the phase ends.

Settings: `FUMLLM_BASE_URL` (default `https://fumllm.um.ac.ir`),
`FUMLLM_API_KEY` (required), `FUMLLM_SERVER_ID` (default 1),
`FUMLLM_MIN_INTERVAL_SECONDS` (default 6), `FUMLLM_FORCE_IPV4` (default true).

### `answering.day_states` (any backend)

A greedy model gives one persona the same answers every time, so variation has
to come from the prompt. Measured on 2026-11-22 (8 items, one persona): item
shuffling alone changed 0-2 answers; adding one sentence about the respondent's
day («امروز با یک همکار بحث‌ت شد») moved the related items by 1-2 points in the
plausible direction.

`answering.day_states: [str, ...]` in `survey.yaml` (default empty = off). Each
persona draws one state, seeded by its id so every construct of that persona —
and every re-run — sees the same day. It is shown in the answer system prompt
(`{% block day %}`) and recorded in the answer file as `_day_state`
(metadata; submitters drop `_` keys).

The three variance sources, all in code: sampled traits and response style
(existing), day state (new), `item_noise` (existing).

## Not changed

Chunking, completeness, careless respondents, persona generation. Surveys whose
`answers.system.j2` overrides do not extend the base pack do not show the day
state until they add the block.
