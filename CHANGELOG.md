# Changelog

All notable changes to this project are documented here. The format follows
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and the project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

Design: `docs/specs/2026-10-20-human-pacing-design.md`.

### Added

- **`scripts/submit_window.py`**: submit queued answer sets between two clock
  times, at random gaps, a few at a time, for one form or several; usable under
  `systemd-run --on-calendar` for daily runs. README: «Operating it by hand»
  and «Submitting inside a time window». Design:
  `docs/specs/2026-12-20-submit-window-design.md`.
- **`form.provider: formafzar`** for «classic» forms on formafzar.com: the
  schema is read from the form's own definition (nothing is typed to extract
  it) and submission fills the rendered page, confirming from the server's
  reply. Design: `docs/specs/2026-12-14-formafzar-provider-design.md`.
- **Porsline classic: multiple-choice questions.** Checkbox choices
  (`role="checkbox"`) are extracted as `CHECKBOX` questions instead of being
  dropped as statement pages; phase 4 ticks every choice of an answer joined
  with `" | "` (normally a `static_answers` value) and then clicks «بعدی».
  Design: `docs/specs/2026-11-29-porsline-checkbox-design.md`.
- **`AI_PROVIDER=fumllm`**: Ferdowsi University's Gemma gateway
  (`/llm/query_unified`, `X-API-Key`). Request starts are spaced
  `FUMLLM_MIN_INTERVAL_SECONDS` (default 6) apart across all tasks, the
  gateway's «Please wait» 401 is retried after the delay it names (not counted
  against `LLM_MAX_RETRIES`), other 401s fail at once; `HTTPS_PROXY` is ignored
  and IPv4 forced for the campus-internal host. Logs calls and tokens when a
  phase ends. `FUMLLM_API_KEY`, `FUMLLM_BASE_URL`, `FUMLLM_SERVER_ID`,
  `FUMLLM_FORCE_IPV4`. Design: `docs/specs/2026-11-22-fumllm-backend-design.md`.
- **`answering.day_states`**: a list of one-sentence days; each persona draws
  one (seeded by its id), every construct's prompt shows it (`{% block day %}`
  in both base packs) and the answer file records it as `_day_state`. Gives a
  greedy backend the variation temperature used to. Off when empty.
- **Human pacing** (`form.pacing` in `survey.yaml`). `duration_minutes:
  [low, high]` makes each submission last a random time in that range, with a
  random pause after every page (its share of the time left × 0.4–1.6; the last
  page waits out the rest). `start_gap_seconds: [low, high]` opens sessions one
  at a time, a fresh random gap after the previous one, so concurrent slots no
  longer open the form in the same second.
- **`AI_PROVIDER=claude_code`**: phases 1-3 through the local Claude Code CLI
  in headless mode (`claude -p`), with the survey's system prompt replacing
  Claude Code's and no tools, settings, hooks or MCP servers loaded. Uses the
  account Claude Code is logged in with; logs calls and total cost when a phase
  ends. `CLAUDE_CLI_PATH`, `CLAUDE_CLI_MODEL`, `CLAUDE_CLI_EFFORT`. Design:
  `docs/specs/2026-10-20-claude-code-backend-design.md`.
- **`output/<survey>/submissions.csv`**: one row per submission the platform
  confirmed, with the time the form was opened and submitted, the minutes it
  took, the answer file and the persona, in `SUBMISSION_LOG_TIMEZONE` (default
  `Asia/Tehran`) whatever the machine's time zone.
- **`answering.item_noise: {p: …}`**: response error added in code after the
  model answers — each psychometric item moves one step along its scale with
  probability `p` (honouring `order`; static answers untouched; off by
  default). A model answering a construct in one request keeps its items on one
  option, giving alphas of 0.95+ that no prompt wording brought down.
- **`latent_model.dimensions.<name>.mean`** (-2 to 2, default 0): shifts one
  trait by that many SDs of the reference population, so one construct can
  draw more agreement than another while variances and correlations stay as
  designed. `validate` prints the means under the correlation matrix.
- Scales take `order: [low, …, high]` for forms that list options out of order
  («هرگز» last); it overrides `coding`, and `validate` names any option of the
  scale's questions it does not list.

### Fixed

- **`porsline_v2`: forms logged as submitted were never sent.** Success was a
  text match («سپاسگزاریم», …) checked before the send click; a statement page
  above the send button that thanks the respondent made every run «succeed»
  without clicking. Now nothing counts as sent until the send button was
  clicked and has left the page, with a 2xx write after the click or a thanks
  text to back it; a write with no answer raises `SubmissionUncertainError`.
- **`porsline_v2`: multiple-choice questions were sent blank.** A type-3
  question with `allow_multiple_select` is now extracted as `CHECKBOX`, the
  page reader sees `role="checkbox"` choices, and phase 4 ticks every part of
  an `"A | B"` answer that is not ticked yet. Porsline accepted the form with
  the required item empty, so nothing in the run reported it.
- **`porsline_v2`: matrix rows lost their question.** Each flattened row now
  reads «stem — row» instead of the bare row title, so rows like «فراوانی» /
  «شدت ناراحتی» repeated under 18 situations stay distinguishable to the
  model. Schemas extracted before this keep their old row texts.
- **Persona replies in JSON-object mode.** A reply holding its personas under
  any single key, or a lone persona object (a batch of one), is no longer
  dropped as «no prose»; seen with DeepSeek through TokenRouter (`vllm`
  provider).
- **Porsline: sessions that started before the form had rendered** failed at
  once with «Clicked «شروع» but no question ever rendered» — the SPA can sit on
  its loader after navigation goes idle (11 of 22 sessions on a busy server).
  The start now waits up to 45 s for the welcome page or a question.
- **Porsline: a welcome button that does not read «شروع»** was never found,
  so extraction and every submission gave up after 45 s. Its label is the
  author's own text («بزن بریم» on N9IuRpjz); both Porsline providers now find
  it by its `welcome_button_wrapper`, with «شروع» kept as a fallback.
- **Porsline: a submission nobody confirmed was retried.** Every same-origin
  write is now tracked; after «ارسال» a request that left the browser and was
  never answered within 240 s makes the outcome *uncertain*
  (`SubmissionUncertainError`), and the answer file is set aside in
  `answers/uncertain/` instead of going back to the queue, so it cannot be
  submitted twice. Nothing sent, or a refused request, is still retried; any
  2xx write after «ارسال» now counts as confirmation.
- `make deliver CLIENT=… SURVEY=…` failed its test step: make exports
  command-line variables, so SURVEY reached the test run and selected the
  client's survey in tests asserting that nothing is selected. Tests now clear
  every Settings variable from the environment, as they already ignored `.env`.
- **Phase 3: a `CHECKBOX` answer was judged as one option.** «A | B» matched
  no single option, was discarded, and the persona failed the completeness
  gate — so a construct holding a multiple-choice question produced no answer
  file at all. Each part is now matched on its own and stored joined with
  ` | `, as the submitters expect.
- **`google_forms`: checkbox questions were never extracted or filled.**
  Extraction read radios only, so a checkbox item became `UNKNOWN` with no
  options (no answer generated, nothing warned); the submitter likewise
  handled only radios and text. Checkbox options are now read (from
  `data-value`, `aria-label`, or the control's text) and each part of an
  `"A | B"` answer is ticked once; a control of any other kind is warned
  about instead of falling through silently.
- **`porsa`: `multipleChoice` / matrix-multiple questions were sent blank.**
  Extraction typed them `CHECKBOX`, but the submitter matched the whole
  `"A | B"` answer against single options. It now ticks every named part
  (never re-clicking a box the probe shows ticked — a second click clears
  it), and the probe reports per-option checked state.
- **`digisurvey`: checkbox answers matched no label and radio misses were
  silent.** The joined `"A | B"` string was filtered as one exact label, and
  a radio answer matching nothing was passed over without a word. Parts are
  now ticked individually and every unmatched part is warned about.
- **`porsline` (classic) & `porsline_v2`: a dropped radio click submitted
  the question blank.** `fill_page` counted the click as filled without
  checking `aria-checked`; when the SPA dropped it, `advance` clicked
  «بعدی» past the still-blank required question. The click is now verified
  against the probe and retried once (v2 matrix rows likewise get a second
  click for clicked-but-unanswered rows), and a choice that still did not
  register is warned about and not counted as filled.
- **`porsline_v2`: unsupported definition types vanished from the schema.**
  A type outside 1/2/3/8/12/14 was logged and skipped, so no answer was
  generated and validation (which sees only the schema) stayed green. Such
  questions are now recorded as `UNKNOWN`, forcing the spec to bind or
  `skip:` them; a dropdown (combobox) text field is flagged in the tagger
  and warned about rather than typed into (typing only filters the menu
  and records nothing).
- **Silent blank paths now warn.** Avalform choice fields with no answer in
  the file, a Porsline-classic question whose answer matches no fillable
  control (matrix/unsupported layout), and v2 choice/text questions with no
  answer all log a warning naming the question instead of passing silently.
- **`porsline_v2`: the fill probe now waits for the page to settle, and the
  end-of-form check names what is still blank.** Probing mid-turn (ours or
  the renderer's auto-advance) tagged a transient mix of two pages; a click
  dispatched against it could be lost while still reading as registered,
  surfacing only at the review screen («۹۸٪ را پاسخ داده‌اید» on
  `digital_empathy_marital_fa`, first empathy item flagged). `fill_page`
  probes until two consecutive signatures agree, per-page turns and
  per-question registrations are logged at DEBUG, and a failed send now
  warns with the ids still unanswered on the final page.
- **`porsline_v2`: auto-advancing forms had every other question skipped.**
  On forms where selecting an answer turns the page unaided
  (`digital_empathy_marital_fa`), the walk still clicked «بعدی» after
  filling — landing on the question the form had just shown and paging
  straight past it. Age, employment and number-of-children were among the
  blanks. `fill_page` now records the page signature it filled and
  `advance` clicks nothing when the showing page has already moved on;
  the navigation retry likewise re-checks the signature before clicking
  again after a late page turn.
- **`porsline_v2`: numeric and band options were stripped to nothing.**
  The page tagger removed every leading digit from a choice label, so a
  purely numeric option («۵» on a 1–7 rating) became `''` and could never be
  matched, and a band label («۱۸ تا ۲۳») lost its first number and fell
  below the fuzzy bar. On `digital_empathy_marital_fa` (imported from the
  `alireza_farahani` branch) that left all 18 PRQC rating items and the age
  demographic blank on every submission. The tagger now strips a leading
  number only when it is really numbering (separator punctuation, or the
  choice's own 1-based position, with text remaining), and the matcher
  gained a strip-numbering-on-both-sides tier ahead of fuzzy matching.

## [3.2.0] — 2026-10-20

Safer Avalform extraction and one exit IP per submission behind Tor.

### Added

- **Unique exit IPs per survey** (`UNIQUE_EXIT_IPS`, on by default with Tor).
  Every successful submission records its exit IP in
  `output/<survey>/exit_ips.jsonl`; a circuit whose IP is already there — from
  this run, an earlier run, or a concurrent session — is burned before the form
  is loaded and the submission retried on another circuit. Port rotation alone
  restarted with every process, and two runs a minute apart left from the same
  address.
- `EXIT_IP_MIN_GAP`: with `N > 0` an exit IP may be reused once N other
  submissions of the survey followed its last use (`1` = never twice in a
  row). At 150 submissions on six SocksPorts strict uniqueness was already
  rejecting more circuits than it accepted. Default `0` keeps the strict rule.
- Avalform logs the confirmation text after each submission.

### Fixed

- A key parked after a transient error (500/503, dropped connection) was
  logged as "parked … after a quota error", which sent you looking at quotas
  during a provider outage. The log now names the real reason.
- **Avalform extraction submitted the form.** The extractor clicked the last
  page's «ارسال» before checking whether it was the last page, posting a
  placeholder response into the survey owner's data. The page position is now
  read first (hidden `page_number`, «صفحه N از M» in the title) and the last
  page is never submitted during extraction.
- **Avalform options were numeric codes.** Selects and radios were recorded by
  their `value` ("1", "2", …), so the model saw codes instead of choices and the
  submitter selected by a label that did not exist. Options are now the visible
  labels, mapped back to their values when submitting.
- **Avalform matrices and checkbox groups** are now parsed: each matrix row is a
  question with the header's columns as options; a checkbox group is one
  `CHECKBOX` question answered as `"option A | option B"`. A page the server
  refuses reports MachForm's own error messages.

## [3.1.0] — 2026-10-08

Several clients at once, each isolated. Design:
`docs/specs/2026-10-08-client-worktrees-design.md`.

### Added

- **Client worktrees.** `personabot client new|list|sync|deliver` and
  `make client`, `make clients`, `make sync`, `make deliver`. Each client
  questionnaire gets a git worktree under `clients/<client>/<survey>/` on branch
  `survey/<survey>`, with its own `output/`, `.venv` and `.env` (survey preset,
  form URLs dropped, optional key subset via `KEYS=1-7`).
- `deliver` auto-commits survey files, refuses other uncommitted changes,
  rebases onto `main`, runs `validate-config` and the tests in the worktree's
  venv, archives `output/<survey>/` to `clients/_archive/`, tags
  `delivered/<client>/<survey>/<date>`, fast-forwards and pushes `main`, and
  removes the worktree and branch.
- `client list` reports drift from `main`, uncommitted files, keys, queue
  counts, a missing venv, and API keys shared between clients.
- `CLIENTS_DIR` setting.
- README section 8, "Working on several clients at once".

### Changed

- The migrated-surveys test checks that the 14 original surveys are present
  rather than an exact count, so delivered client surveys can join `main`.

- The README is now the complete usage guide: installation, every `.env`
  setting, survey selection, running the pipeline, the command and make-target
  reference, the new-questionnaire workflow, a full `survey.yaml` reference,
  prompt customisation, providers, key pools and quotas, Tor, output formats,
  quality checks, troubleshooting and development.

### Fixed

- A dropped connection (`httpx.ConnectError` and other transport errors) was
  classified as a permanent error: `check-keys` reported working keys as
  "invalid", and generation gave up instead of retrying. Transient errors are
  now recognised anywhere in the exception's class hierarchy.

### Removed

- `docs/HOWTO_NEW_SURVEY.md` — merged into the README (section 7). The survey
  template now points there.

## [3.0.0] — 2026-09-25

The fifteen per-questionnaire copies of PersonaBot 2.x (`PersonaBot-new`,
`-150`, `-Raoufnadi`, `-Soheyli`, `-azaduni`, `-behnaz`, `-fatemehf`, `-haana`,
`-hadi`, `-nyayesh`, `-sazmani`, `-yasamin`, `-zahra` and their copies) merged
into one codebase. Design: `docs/specs/2026-09-25-unified-personabot-design.md`.

### Added

- **Survey folders.** A questionnaire is `surveys/<id>/` — `survey.yaml`, a
  `form_schema.json` snapshot, optional `prompts/` overrides. Select it with
  `--survey <id>`, `SURVEY=<id>` (make / `.env`) or `--config <file>`.
- **`Workspace`** binds one survey to the deployment: output goes to
  `output/<id>/`, so surveys never share a queue.
- **`form:` block** in `survey.yaml` (`provider`, `url`, `max_pages`). The
  survey's URL wins over `BASE_FORM_URL`, which is now only a fallback; a
  disagreement is logged.
- **`prompt:` block** in `survey.yaml` (`role`, `study_context`,
  `persona_sections`, `persona_rules`, `answer_rules`, `scenario_preamble`,
  `vars`) consumed by the new base prompt packs.
- **Base prompt packs** `prompts/base/fa` and `prompts/base/en`, with
  overridable Jinja blocks. The Persian pack carries the answering and persona
  rules the 14 surveys converged on.
- **Layered prompt loader**: `surveys/<id>/prompts/` → legacy
  `prompts/<prompt_preset>/` → `prompts/base/<lang>/`, with `base/…` available
  to `{% extends %}`.
- **Schema snapshot diff**: phase 1 writes into the survey folder, keeps the
  replaced schema as `form_schema.previous.json` and logs added / removed /
  changed question ids.
- **Commands**: `surveys`, `new-survey <id> [--from <id>]`, `--version`,
  `run --url`; `make surveys`, `make new-survey NAME=… [FROM=…]`.
- **Respondent numbering continues automatically** across batches when
  `--start-index` is not given.
- **`_persona`** metadata key in answer files (stripped before submission).
- Settings `BROWSER_LOCALE`, `BROWSER_TIMEZONE`.
- Optional extra `socks` (`pip install -e ".[socks]"`) for a SOCKS `GEMINI_PROXY`.
- The 14 questionnaires from the forks, migrated with their schemas and
  prompts, each covered by the test suite (load, full coverage, prompts render).
- `docs/HOWTO_NEW_SURVEY.md`, `docs/KNOWLEDGE.md`.

### Merged from the 2.x forks

- Porsline end-of-form detection, network-confirmed success, and diagnostic
  "no confirmation" messages (Soheyli, azaduni, zahra, nyayesh, behnaz, 150).
- Porsline dropdown (combobox) support and scenario detection (behnaz).
- Porsline «single page display» groups, group «شروع» exclusion, id-less input
  guard, no auto-advance wait on grouped pages (150).
- Porsline grouped-renderer guard and the `porsline_v2` provider; `VOICE`
  questions; `transcripts` and `export-transcripts`; `index` in expressions and
  `--start-index` (sazmani).
- Between-subjects `scenarios`: balanced assignment, scenario text in the
  answer prompt, scenario-routed submission (behnaz).
- `porsa` provider with matrix rows, already-answered and closed-survey
  diagnosis (haana, hadi).
- Tor isolation per SocksPort, circuit burn/cooldown, preflight health check,
  `CircuitError` retry, `NAV_TIMEOUT_SECONDS` / `READY_TIMEOUT_SECONDS` /
  `BROWSER_MAX_ATTEMPTS`, incognito, `inspect-schema --full` (haana, hadi).
- Google Forms hydration, rejection detection and scripted-click fallback;
  heavy-asset blocking; a receipt for every failed submission (fatemehf).
- Token-budget key pacing (`GEMINI_INPUT_TOKENS_PER_MINUTE`), least-recently
  released key order, server `retryDelay` and quota scope, transient-retry key
  parking, one SDK client per key (sazmani).
- `GEMINI_PROXY` applied to the Gemini client with a pinned httpx transport
  (150, Raoufnadi).
- `check-keys` with proxy awareness, geo-block diagnosis and notes vs warnings
  (150, Raoufnadi, Soheyli, …).
- `status` counts claimed personas and receipts per failure (150).
- `make check-venv` and `python -m pip` in the Makefile (several forks).

### Changed

- **Breaking:** providers are constructed with a `Workspace` instead of
  `Settings`; application phases take `workspace=`.
- **Breaking:** `Settings` no longer carries output paths or
  `require_form_url()`; `OUTPUT_DIR` is the root, per-survey folders beneath it.
- **Breaking:** survey configs moved from `configs/surveys/<id>.yaml` to
  `surveys/<id>/survey.yaml`; prompt presets from `prompts/<id>/` to
  `surveys/<id>/prompts/`. `prompt_preset` is optional (legacy).
- Porsline question scoping merges the behnaz and 150 rules: exclusive wrapper
  → narrowest single-label box with controls → document-order ownership.
- The Porsline grouped-renderer guard fires only when every question reports
  *all* of the page's radios (2.x fired on any identical option lists,
  blocking every Likert group).
- Route retries: the full `BROWSER_MAX_ATTEMPTS` with Tor, at most 2 without.
- Circuit errors raised after filling starts become `SubmissionError`, so a
  possibly-posted form is never replayed.
- `survey.yaml` `version` is `2`; version `1` files still load.

### Fixed

- A second seeded batch reproduced the first batch's draws under new
  respondent numbers; the batch seed now mixes in the start index (the first
  batch still reproduces 2.x output).
- Careless-respondent straight lines differed between processes (`hash()` is
  salted); now seeded from a CRC of the persona id.
- The Gemini client from sazmani ignored `GEMINI_PROXY`.

## [2.0.0] — 2026-08-08

The configuration-driven refactor (`PersonaBot-new`) from which every fork
started: survey YAML, matcher DSL, sandboxed expressions, factor-model
sampler, construct-chunked answering, Persian normalisation, atomic work
queue, provider template methods, psychometric analysis.
