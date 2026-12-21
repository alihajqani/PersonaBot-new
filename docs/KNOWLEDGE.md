# What the forms taught us

Every entry here was learned on a live questionnaire by one of the fifteen 2.x
copies of this project, read back from their code when they were merged into
3.0. Each is now handled for every survey. Keep this file current: when a new
form teaches something, add it here with the symptom you saw first.

Format: **symptom** → cause → what the code does now (where).

## Porsline (`providers/porsline`)

- **Extraction finds nothing** → no question exists until the welcome page's
  «شروع» is clicked → `prepare` clicks it and waits for a question.
- **«Clicked «شروع» but no question ever rendered» after 45 s on a form that
  loads fine** → the welcome button carries the author's `enter_text` («بزن
  بریم»), not «شروع» → the start button is the one inside
  `welcome_button_wrapper`; «شروع» is only a fallback (`_START_BUTTON`,
  `isStart`; same in `porsline_v2`).
- **Every question twice / half the clicks ignored** → clicks during the SPA
  transition are dropped → navigation waits for the visible question id to
  change and retries (`_navigate`, `_wait_for_change`).
- **The next button is never found** → it is an icon with
  `aria-label="بعدی"` and no text → located by aria-label.
- **A question skipped after answering** → answering auto-advances; clicking
  «بعدی» then skips the next one → `advance` checks whether the page already
  moved.
- **Some radio answers blank in the export, no error in the log** → the SPA
  dropped the choice click mid-transition; nothing verified `aria-checked`,
  so `advance` waited, gave up, and clicked «بعدی» past the blank required
  question (Porsline paginates past unanswered required items) → after
  clicking, `_wait_radio_registered` polls the probe (`answered`, or the
  question gone because answering auto-advanced) and the click is retried
  once; still unregistered is warned about and not counted as filled.
  Same verification in `porsline_v2._fill_choice`. A question with an answer
  but no fillable control (a matrix on this renderer) now warns instead of
  falling through.
- **All questions filled, nothing submitted** → the form ends on a statement
  page whose «پایان» precedes the real send button → one JS definition of the
  end button (send class first, text second), click the element the probe
  found, confirm the page moved (`_HELPERS.endButton`, `_finish`).
- **"No success confirmation" although it worked** → the ending screen is free
  text per survey → success = a same-origin 2xx POST/PUT/PATCH to
  `/responses|submit|answers`, then text selectors; when unconfirmed, the log
  says whether the form left its last page (possible double-submit warning).
- **A required dropdown bounces back at submit** → it is a Downshift combobox;
  typing only filters → open the menu, strip «۸.» numbering, click the option
  by index; extraction records `SELECT` options.
- **Group header copied as a question** → header and first question share a
  wrapper → controls belong to the label that precedes them.
- **30 items each with 150 options (K=150 in inspect)** → a «single page
  display» group puts every item in one wrapper → per-item scope = narrowest
  ancestor with exactly one label (`scopeFor`, shared by probe and click).
- **Extraction stopped at page 39 of 70; submissions "succeeded" unsent** → the
  group's confirm button reads «شروع» and carries `shared_submit__` → the end
  button excludes «شروع» and anything inside a group wrapper.
- **Five questions with the same 11 options** → Porsline's grouped renderer →
  extraction refuses when every question reports all of the page's radios; use
  `porsline_v2`.
- **A required question missing from the schema, logged as «Skipping
  statement page»** → it is multiple-choice: its choices are
  `role="checkbox"`, not `role="radio"` → one `CHOICE` selector in
  `_HELPERS`; the probe reports `multi`, the extractor types it `CHECKBOX`,
  the submitter ticks every part of an `"A | B"` answer that is not ticked
  yet and pages on with «بعدی» (ticking never auto-advances).
- **Both phases stop a fifth of the way** → one question per page → set
  `form.max_pages` above the question count.
- **«no question ever rendered» on many sessions at once** → the SPA was still
  on its loader after `networkidle` → `_click_start` waits up to
  `_RENDER_TIMEOUT_MS` for «شروع» or a question.
- **Filled to the end, «ارسال» clicked, no confirmation, page back on an early
  question** → a free-text field failed the form's own validation (the
  definition served on load has `regex_type` 6 = digits only, 7 = Persian
  letters/space/ZWNJ only) → static answers must obey it: no «ندارم» in a digit
  field, no «،» «.» «/» in a Persian-only one.
- **«ارسال» clicked, request sent, no answer** → outcome unknown →
  `SubmissionUncertainError`, file moved to `answers/uncertain/`; compare the
  survey's own response count before re-queuing it.

## Porsline grouped renderer (`providers/porsline_v2`)

- Matrices repeat the matrix id on every cell → rows flattened to
  `<matrix id>#<row>`; cells addressed by position via `data-pb-*` tags.
- **36 questions all reading «فراوانی» or «شدت ناراحتی»** → a row title is
  only a facet of the matrix stem (18 situations × frequency/distress) → the
  flattened row text is «stem — row».
- **20 «submitted» runs, none in the researcher's export** → success was a
  substring text match checked *before* clicking send, and the form's last
  statement page («از وقت ارزشمندی … سپاسگزاریم») sits above the send button →
  success requires a send click, the send button gone, and a 2xx write after
  the click or a thanks text. Never trust a first live send without the
  researcher's export (or the survey's response count) showing it.
- **«submitted (72 field(s) filled)» where 73 were expected, no warning** → a
  required «multiple choice» item (`allow_multiple_select`) renders
  `role="checkbox"`, the reader only looked for radios and called it `other`,
  and Porsline accepted the send with the required item blank → CHECKBOX in
  extraction, `multi` in the tagger, `_fill_checkbox`. Compare the filled
  count with the number of non-blank answers after a first live send.
- **Classic extraction dies on an optional mobile field** («Locator.click
  timeout» on `#question-…` via `_open_combobox`) and leaves one-per-page
  matrices unanswerable → use `porsline_v2`, which reads the definition API
  and fills one-per-page layouts too.
- The group's «ادامه» carries `shared_submit__` → only `shared_send_button__`
  ends the form; «ادامه» validates and relabels itself, «بعدی» turns the page.
- Matrix radios have no hit box → `dispatch_event("click")`, then verify the
  rows registered.
- **A question type this provider does not know is missing from the schema
  entirely** → `questions_from_definition` logged «unsupported type» and
  skipped it, so validation (which only sees the schema) stayed green while
  the live form was submitted with it blank → recorded as `UNKNOWN`, so the
  spec must bind it or list it under `skip:`.
- **Every other question blank, and no warning at all** → the form turns the
  page itself when an answer is selected (auto-advance) and the walk then
  clicked «بعدی» on the page it had just landed on, skipping it whole —
  age/employment/children and half the items of `digital_empathy_marital_fa`
  → if the showing question set differs from the one that was filled,
  the form has already moved: click nothing and fill what is showing.
- **The walk counted every field filled but the review screen disagrees
  (۹۸٪ answered), no fill warning anywhere** → the probe caught a page
  mid-turn and tagged a transient mix of the old and new pages, so a click
  was dispatched against a DOM that was leaving/arriving and lost while
  still reading as registered — first flagged item sits right after a
  section boundary → probe until two consecutive signatures agree, and
  re-run with `--log-level DEBUG` (per-page signatures, per-question
  registered/gone lines) to see the divergence; a failed send now names
  the ids still unanswered on the final page.
- **Numeric rating answers (and age-band demographics) blank on every run,
  no warning beyond «matches none»** → the tagger stripped *every* leading
  digit from a choice label: «۵» became `''` (unmatchable in principle) and
  «۱۸ تا ۲۳» became «تا ۲۳» (fuzzy 77, under the bar) — 18 PRQC items plus
  the age question of `digital_empathy_marital_fa` → strip a leading number
  only when it is really numbering (separator punctuation, or digits equal
  to the choice's 1-based position, with text remaining), and match with a
  strip-numbering-on-both-sides tier before falling back to fuzzy.
- **A dropdown answer «filled» but empty in the export** → the tagger reads a
  combobox search box as a text field, and typing only filters the menu →
  the tagger flags `combobox` and `_fill_text` warns and leaves it blank
  rather than counting the typed filter as filled. (There is still no
  option-clicking path on this renderer; a form that needs one is a
  provider feature, not a survey setting.)
- Voice recorders cannot be typed into → `VOICE` type, answered as prose,
  `export-transcripts`, file named by another submitted answer (serial phone
  derived from `index`).
- The definition endpoint is POST-only and opens a responder session → extract
  once per form.

## Porsa (`providers/porsa`)

- Nothing clickable after load → `body{visibility:hidden}` until
  `pageloaded` → wait for the reveal.
- Label clicks fail → inputs are `opacity:0`, labels zero-height → click
  `span.radioCheckmark`.
- Stuck on a page, no error → client-side validation silently refuses →
  verify `#pageNumber` moved; name the flagged questions; use
  `min_ratio: 1.0`.
- "Missing #pageForm" → either "you already answered" (exit IP spent →
  `AlreadyRespondedError`, retry on another circuit) or the closed-survey
  template (`SurveyClosedError`) — diagnosed from the page text within a
  second.
- Matrix boxes → one question per row, addressed by the row's input `name`.
- **A `multipleChoice` (or matrix-multiple) answer blank in the export** →
  extraction typed it `CHECKBOX`, but the submitter matched the joined
  `"A | B"` answer against single options and matched nothing → `_fill_multiple`
  ticks each named part; the probe carries per-option `checked` state so a
  box already ticked is never clicked again (a second click clears it, and a
  refused advance re-runs `fill_page` on the same page).

## Google Forms (`providers/google_forms`)

- Clicks time out → controls are `aria-disabled` until hydration → wait for it.
- Options with ZWNJ never match → `repr()`-built selectors escape it → CSS
  string escaping only.
- Page 1 refilled 121 times → a rejected Next looks like no navigation → poll
  for "advanced" vs "rejected".
- Controls invisible → a stylesheet failed on a slow link → scripted clicks,
  then verify `aria-checked`.
- **Checkbox questions blank / typed `UNKNOWN` with no options** → extraction
  and submission read radios only (the placeholder filler already clicked
  checkboxes, which hid the gap) → checkbox options are read via
  `_choice_label` (`data-value`, then `aria-label`, then the control's text),
  typed `CHECKBOX`, and each part of an `"A | B"` answer is ticked once
  (already-ticked boxes are left alone). Dropdowns and grid rows still have
  no fill path — they now log a warning naming the question instead of
  falling through silently.

## Avalform (`providers/avalform`)

- **Schema extraction posted a junk response** → `advance` clicked «ارسال»
  before checking for the last page → read the page position first; never
  post the last page while extracting (intermediate pages are held
  server-side and record nothing).
- **The model saw «1، 2، 3»** → options were taken from `value` codes → options
  are labels; the submitter maps a label back to its code.
- **Matrices collapsed / checkbox groups split** → a matrix row is its own
  radio group `element_N`; a checkbox group is `element_N_1…k` → one question
  per row; one `CHECKBOX` question per group, answered `"A | B"`.

## FormAfzar (`providers/formafzar`)

- The public page is a shell; the loader script's query names `domain` and
  `formId`, and `POST <domain>/form/getForm/<formId>` returns the definition.
- A classic form holds every page in the DOM. «مرحله بعد» and «ثبت فرم» share
  one class, so the end is known by the `…/form/save/<id>` request it makes.
- Input names are random on every load and fields carry no id: match by title.
- A radio advances the page by itself only in «line» forms (unsupported); if
  support is added, «next» must not be clicked after it.
- A toggle left alone records its «off» text, so it needs an answer.
- Captcha kinds (`.form-recaptcha`, `.form-captcha`) stop the submission; both
  were read from the script, neither seen live.
- Verified 2026-12-14 on a 35-page form with the save request intercepted; no
  response has been sent to FormAfzar, so its real reply to one is unseen.
- The scale's items may run «5 … 1»: give such a scale `coding: high_first`.

## DigiSurvey (`providers/digisurvey`)

- **Checkbox answers blank, radio misses silent** → the joined `"A | B"`
  answer was filtered as one exact label (matching nothing), and a label
  that matched nothing was passed over without a log line → parts are ticked
  individually, every unmatched part warns, and a choice question with no
  answer in the file warns instead of being skipped.

## Browser and Tor (`infrastructure/browser`, `providers/base`)

- Every context failed with Tor on → Chromium refuses SOCKS5 authentication →
  isolate circuits per SocksPort (`TOR_SOCKS_EXTRA_PORTS`), not per credential.
- One bad circuit lost the work item → `CircuitError` (only before anything is
  POSTed) + `on_circuit` retry on another route; failed ports cool down.
- **Two runs a minute apart used the same exit IP** → each process starts
  its port rotation at the first SocksPort, and a port keeps its circuit until
  it ages out → per-survey ledger `exit_ips.jsonl`; a repeated IP is a
  `CircuitError` raised before the form loads.
- **More circuits burned than forms sent (~1.2 per submission at 150)** → six
  ports keep returning to exits already in the ledger → `EXIT_IP_MIN_GAP`
  allows reuse after N other submissions.
- Dead circuits discovered late → preflight IP echo (20 s) before the form.
- Slow direct link → block images/fonts/media; one retry of a hung navigation
  even without Tor.
- A failure left no evidence → every submission failure writes a receipt.

## LLM (`infrastructure/llm`)

- "All keys exhausted" for non-quota errors → substring "rate" in
  "generate" → classify by exception type and HTTP status first.
- Free tier quota storms → the binding limit is input tokens/min/key → token
  ledger per key (`GEMINI_INPUT_TOKENS_PER_MINUTE`), 85 % safety margin.
- Keys 11–17 never used → ties broken by key index → least recently released.
- Per-day quota retried every minute → read `QuotaFailure` scope and
  `RetryInfo.retryDelay`; day scope parks the key 15 min.
- A 500 retried onto the same key → charge its tokens and park it for its
  backoff.
- Geo-blocked ("User location is not supported") → `GEMINI_PROXY`, scoped to
  the Gemini client (httpx transport pinned; SOCKS needs `socksio`).
- Which key is bad? → `check-keys` (free `count_tokens`, or `--live`).
- **«model returned no prose» on every persona, no error** → an
  OpenAI-compatible endpoint in JSON-object mode cannot return the array the
  prompt asks for; DeepSeek on TokenRouter sent a batch of one as the bare
  persona object → `persona_entries` accepts an array, the one list inside an
  object (any key), or a lone `{id, details}` object.

## Data and method (`domain`, `application`)

- Correct answers discarded → Arabic vs Persian yeh/kaf → normalise both sides
  before matching; store the schema's canonical string.
- Implausibly high alpha → one request for the whole questionnaire → one
  request per construct, items shuffled.
- Careless respondents failed completeness → static answers were skipped →
  careless straight-lining applies static answers too; its RNG is now stable
  across processes.
- Second batch repeated the first → same seed, new numbers → seed mixed with
  the start index; numbering continues automatically.
- Vignette answers sent under the wrong vignette → the form draws the
  scenario → phase 4 opens the form, recognises the scenario (number first,
  fuzzy text second), then claims a matching answer set.
- **A construct holding a multiple-choice question never produced an answer
  file** → the validator judged the joined `"A | B"` answer against single
  options, discarded it, and the persona failed the completeness gate every
  retry → `CHECKBOX` answers are matched part by part and stored joined with
  ` | ` in the schema's canonical strings.

## Operations

- Commands ran another checkout's code → a copied `.venv` → `make check-venv`
  (and, since 3.0, no reason to copy the repository at all).
- One survey's answers risked going to another's form → a shared
  `BASE_FORM_URL` → a survey's `form.url` always wins; mismatch is warned.
