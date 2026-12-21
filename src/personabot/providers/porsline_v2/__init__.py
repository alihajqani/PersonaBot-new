"""Porsline provider for the *grouped* renderer — matrices, groups, voice.

Why this is a second provider rather than a patch to ``porsline``
-----------------------------------------------------------------

``porsline`` was written against the **classic** renderer: one question per
page, a flat list of ``[role="radio"]`` choices, no tables. It walks the DOM to
discover the instrument. That is the right tool for the form it was built for,
and the wrong one here — this renderer breaks every assumption it makes:

* **A single-page group.** Five questions share one page inside a ``type: 8``
  group. The classic extractor climbs from a label to the nearest question
  wrapper; here that climb lands on the container holding *all five*, so every
  question comes back carrying the union of the five option lists. Run against
  this form it reported 5 questions each with 11 options — the same 11.
* **Matrix questions.** Fifteen of the twenty-one items are ``<table>`` grids
  (35×4, 6×5, 7×5 — 210 cells in total). Every cell input carries the *matrix's*
  id, so the DOM cannot say which row a cell belongs to; rows are addressable
  only by position.
* **A confirm button that looks like a submit button.** The group's «ادامه»
  carries the class ``shared_submit__``, which the classic provider treats as
  the end of the form. It stopped on page 1 of 22 and called that success.
* **Voice questions.** Six ``type: 12`` items are audio recorders. Nothing can
  be typed into them, so they are answered out of band — see
  :mod:`personabot.application.export_transcripts`.

Extraction reads the API, not the DOM
-------------------------------------

The page fetches its own definition from
``/api/surveys/<slug>/responders/`` on load, and that payload carries every
question, row, column and required-flag exactly as the author configured them.
Reading it is both more faithful and less invasive than paginating a live form:
no placeholder values are typed anywhere.

The endpoint answers **POST only** — GET returns 405 — because the same call
opens a responder session and returns the questionnaire for it. So extraction
registers one responder record, exactly as opening the form in a browser does.
That is Porsline's design, not a choice made here; it is also why extraction is
a once-per-form operation rather than something to re-run casually.

Matrix rows are flattened into ordinary single-choice questions with the id
``"<matrix id>#<row index>"``. That keeps the rest of the pipeline — matcher,
validator, completeness gate, submitter — working on the one shape it knows,
and the row index in the id is exactly what the submitter needs to find the
right table row, since the DOM will not tell it.

Facts established by walking the live form end to end (22 pages)
----------------------------------------------------------------

* A welcome page gates everything; «شروع» is a plain ``<button>``.
* The group page needs «ادامه» (``aria-label="ادامه"``) *and then* «بعدی»; the
  first click validates and relabels the button to «بازبینی» without moving.
* Every other page advances on «بعدی» (``aria-label="بعدی"``, no text).
* «بعدی» paginates past unanswered required questions, so a walk needs no
  placeholder answers. The exception is the final page, where it is disabled.
* On the last question a second «بعدی» reveals the real send button, class
  ``shared_send_button__``. That class — not ``shared_submit__`` — is the one
  that ends the form.
"""

from __future__ import annotations

import asyncio
import re
import weakref
from typing import Any
from urllib.parse import urlparse

from personabot.domain.models import Option, Question, QuestionType
from personabot.domain.text import normalize_for_match
from personabot.errors import ExtractionError, SubmissionError, SubmissionUncertainError
from personabot.logging_setup import get_logger
from personabot.providers.base import FormSubmitter, SchemaExtractor
from personabot.providers.registry import register_extractor, register_submitter

log = get_logger(__name__)

# --- Porsline question type codes, from the definition payload ---
_T_STATEMENT = 1
_T_TEXT = 2
_T_CHOICE = 3
_T_GROUP = 8
_T_UPLOAD = 12
_T_MATRIX = 14

# --- selectors ---
# The welcome button reads the author's `enter_text` («بزن بریم» on N9IuRpjz),
# so its wrapper is the tell; «شروع», the default label, stays as a fallback.
_START_BUTTON = 'div[class*="welcome_button_wrapper"] button, button:has-text("شروع")'
_NEXT_BUTTON = 'button[aria-label="بعدی"]'
_CONFIRM_BUTTON = 'button[aria-label="ادامه"]'
# The real end-of-form button. `shared_submit__` is deliberately NOT here: the
# group's confirm button carries it, and matching it ends the run on page 1.
_SEND_BUTTON = 'button[class*="shared_send_button__"]'

# --- timings ---
_SETTLE_MS = 600
_CHANGE_TIMEOUT_MS = 12_000
_POLL_MS = 300
_NAV_ATTEMPTS = 3
_FINISH_ATTEMPTS = 6
_CONFIRM_TIMEOUT_S = 30.0

_SUCCESS_SELECTORS = (
    "text=سپاس‌گزاریم",
    "text=سپاسگزاریم",
    "text=با تشکر",
    "text=ثبت شد",
    "text=پاسخ شما ثبت",
    'a:has-text("ساخت پرسشنامه در پُرس‌لاین")',
    "[class*='thank']",
)

_TAG = "data-pb"

# A rendered choice number at the start of a label («1. …», «2 …»). Applied to
# already-normalized strings (Persian digits folded to ASCII), on BOTH sides
# of a comparison, and only as a fallback tier — see `_match_choice_index`.
_NUMBERING = re.compile(r"^\d+\s*(?:[.)\-:]\s*|\s+)")

# Between the choices of one checkbox answer, as in the other providers.
_MULTI_SEPARATOR = "|"

# The body the page itself POSTs to open a responder session. Everything here is
# either inert or a value the browser would report anyway; `is_preview: false`
# is what makes the endpoint return the live questionnaire rather than a draft.
_SESSION_REQUEST: dict[str, Any] = {
    "variables": {"continue_token": ""},
    "device": {"resolution": "1280*720"},
    "link_referrer": 8,
    "is_preview": False,
    "auth_code": None,
    "g-recaptcha-response": None,
    "refresh_responder": False,
    "answering_started_surveys": "",
    "responded_surveys": "",
}

# Tags the current page so Playwright can address controls positionally without
# depending on CSS-module class hashes, which change on every vendor deploy.
#
# Scoping matters more than it looks: on the group page five questions share one
# container, so "the radios on this page" is not "the radios of this question".
# The climb below grows a question's box upward only while its parent still
# contains exactly one question label, which lands on the real per-question
# wrapper in both the grouped and the one-per-page layouts.
_TAGGER = """
() => {
  const vis = (el) => {
    if (!el) return false;
    const r = el.getBoundingClientRect(), s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none';
  };
  const clean = (t) => (t || '').trim().replace(/\\s+/g, ' ');

  document.querySelectorAll('[data-pb-q]').forEach((el) => {
    el.removeAttribute('data-pb-q');
    el.removeAttribute('data-pb-i');
    el.removeAttribute('data-pb-row');
    el.removeAttribute('data-pb-col');
    el.removeAttribute('data-pb-kind');
  });

  const labels = [...document.querySelectorAll('label[for^="question-"]')].filter(vis);
  const questions = labels.map((label) => {
    const id = label.getAttribute('for').slice('question-'.length);

    let box = label.parentElement;
    while (box && box.parentElement &&
           box.parentElement.querySelectorAll('label[for^="question-"]').length === 1) {
      box = box.parentElement;
    }
    if (!box) box = label.parentElement;

    const table = box.querySelector('table');
    if (table) {
      const cols = [...table.querySelectorAll('thead th')].map((th) => clean(th.innerText));
      const rows = [...table.querySelectorAll('tbody tr')].map((tr, r) => {
        const radios = [...tr.querySelectorAll('[role="radio"]')];
        radios.forEach((radio, c) => {
          radio.setAttribute('data-pb-q', id);
          radio.setAttribute('data-pb-row', String(r));
          radio.setAttribute('data-pb-col', String(c));
        });
        const titleCell = tr.querySelector('td');
        return {
          title: clean(titleCell ? titleCell.innerText : ''),
          cells: radios.length,
          answered: radios.some((x) => x.getAttribute('aria-checked') === 'true'),
        };
      });
      return { id, kind: 'matrix', cols, rows };
    }

    const radios = [...box.querySelectorAll('[role="radio"], [role="checkbox"]')].filter(vis);
    if (radios.length) {
      const multi = radios.some((x) => x.getAttribute('role') === 'checkbox');
      const options = radios.map((radio, i) => {
        radio.setAttribute('data-pb-q', id);
        radio.setAttribute('data-pb-i', String(i));
        const own = radio.querySelector('[class*="choice_label"]');
        // The first choice's aria-label repeats the question stem; the visible
        // text does not, so prefer it and fall back only when it is empty.
        const raw = clean(own ? own.innerText : radio.innerText);
        // Strip a rendered choice number («1. …») only when it really is
        // numbering: it carries separator punctuation, or it equals this
        // choice's 1-based position, and text remains after it. The blanket
        // strip this replaces turned a purely numeric option («۵» on a
        // 1–7 rating scale) into '', so no answer could ever match it, and
        // cut the leading number off band labels («۱۸ تا ۲۳» → «تا ۲۳») —
        // 18 rating items and both band demographics of one live form were
        // submitted blank on every run.
        const m = raw.match(/^([0-9\\u06F0-\\u06F9]+)([\\s.)\\-:]*)([\\s\\S]*)$/);
        if (!m) return raw;
        const num = parseInt(
          m[1].replace(/[\\u06F0-\\u06F9]/g, (d) => String(d.charCodeAt(0) - 0x06F0)), 10);
        const rest = m[3].trim();
        if (!rest) return raw;
        if (/[.)\\-:]/.test(m[2]) || num === i + 1) return rest;
        return raw;
      });
      return {
        id, kind: 'choice', options, multi,
        checked: radios.map((x) => x.getAttribute('aria-checked') === 'true'),
        answered: radios.some((x) => x.getAttribute('aria-checked') === 'true'),
      };
    }

    const fields = [...box.querySelectorAll(
      'textarea, input:not([type=hidden]):not([type=radio]):not([type=checkbox]):not([type=button])'
    )].filter(vis);
    if (fields.length) {
      fields.forEach((field, i) => {
        field.setAttribute('data-pb-q', id);
        field.setAttribute('data-pb-i', String(i));
      });
      return {
        id, kind: 'text',
        fields: fields.map((f) => ({ type: f.type, value: f.value })),
        // A dropdown's search box is an <input> here, indistinguishable from
        // a text field — but typing into it only filters the menu and
        // records nothing. Flagged so the filler warns instead of counting
        // a typed filter as a filled answer.
        combobox: !!box.querySelector('[role="combobox"]'),
      };
    }

    if (box.querySelector('[class*="voiceRecord"]')) return { id, kind: 'voice' };
    return { id, kind: 'other' };
  });

  const buttons = [...document.querySelectorAll('button')].filter(vis);
  const byClass = (re) => buttons.find((b) => re.test(String(b.className)));
  const next = buttons.find((b) => b.getAttribute('aria-label') === 'بعدی');
  const confirm = buttons.find((b) => b.getAttribute('aria-label') === 'ادامه');

  return {
    signature: questions.map((q) => q.id).join(','),
    questions,
    hasStart: buttons.some((b) => !!b.closest('div[class*="welcome_button_wrapper"]')
                              || clean(b.innerText) === 'شروع'),
    hasSend: !!byClass(/shared_send_button__/),
    hasConfirm: !!confirm && !confirm.disabled,
    nextEnabled: !!next && !next.disabled,
  };
}
"""


def api_url_for(form_url: str) -> str:
    """The definition endpoint behind a public Porsline form URL.

    ``https://survey.porsline.ir/s/Ub25MG8N``
    → ``https://survey.porsline.ir/api/surveys/Ub25MG8N/responders/``
    """
    parts = urlparse(form_url)
    if not parts.scheme or not parts.netloc:
        raise ExtractionError(
            f"BASE_FORM_URL must be an absolute URL, got {form_url!r}. "
            f"Add the https:// scheme."
        )
    segments = [segment for segment in parts.path.split("/") if segment]
    if len(segments) < 2 or segments[0] != "s":
        raise ExtractionError(
            f"Cannot read a survey slug from {form_url!r}; expected a path like /s/<slug>."
        )
    return f"{parts.scheme}://{parts.netloc}/api/surveys/{segments[1]}/responders/"


def strip_html(raw: str | None) -> str:
    """Question titles arrive as HTML fragments."""
    text = re.sub(r"<br\s*/?>", " ", raw or "", flags=re.IGNORECASE)
    text = re.sub(r"<[^>]+>", " ", text)
    text = text.replace("&nbsp;", " ").replace("&zwnj;", "‌")
    text = text.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    return re.sub(r"\s+", " ", text).strip()


def matrix_row_id(matrix_id: str | int, row_index: int) -> str:
    """The flattened id for one matrix row.

    The row index is carried in the id because the rendered DOM does not carry
    it: every cell input in a matrix repeats the *matrix's* id, so position is
    the only handle the submitter has.
    """
    return f"{matrix_id}#{row_index:02d}"


def split_matrix_row_id(question_id: str) -> tuple[str, int] | None:
    """Inverse of :func:`matrix_row_id`, or ``None`` for a plain question."""
    matrix_id, separator, row = question_id.partition("#")
    if not separator or not row.isdigit():
        return None
    return matrix_id, int(row)


def questions_from_definition(payload: dict[str, Any]) -> list[Question]:
    """Flatten a Porsline definition payload into the pipeline's schema shape."""
    raw_questions = (payload.get("survey") or {}).get("questions")
    if not isinstance(raw_questions, list) or not raw_questions:
        raise ExtractionError(
            "The definition payload carried no questions. Either the survey is "
            "closed or the response shape has changed."
        )

    questions: list[Question] = []
    for entry in raw_questions:
        kind = entry.get("type")
        question_id = str(entry.get("id"))
        title = strip_html(entry.get("title"))

        if kind in (_T_STATEMENT, _T_GROUP):
            # A welcome screen or a group header. It owns an id but asks
            # nothing, so admitting it would send it to the LLM and count it
            # against the completeness gate.
            log.info("Skipping %s page %s — %r", "group" if kind == _T_GROUP else "statement",
                     question_id, title[:60])
            continue

        if kind == _T_TEXT:
            questions.append(Question(question_id, title, QuestionType.TEXT))

        elif kind == _T_CHOICE:
            options = tuple(
                Option(text=str(choice.get("name", "")), value=str(choice.get("name", "")))
                for choice in entry.get("choices") or []
                if str(choice.get("name", "")).strip()
            )
            if not options:
                raise ExtractionError(
                    f"Choice question {question_id} ({title[:40]!r}) has no options."
                )
            # «Multiple choice» renders role="checkbox" choices; read as RADIO
            # the submitter finds nothing to click and the form is sent without it.
            kind_of = (
                QuestionType.CHECKBOX if entry.get("allow_multiple_select") else QuestionType.RADIO
            )
            questions.append(Question(question_id, title, kind_of, options))

        elif kind == _T_UPLOAD:
            # An audio recorder. Answered as prose and exported to a file; the
            # submitter leaves the control alone.
            questions.append(Question(question_id, title, QuestionType.VOICE))

        elif kind == _T_MATRIX:
            rows = entry.get("rows") or []
            if not rows:
                raise ExtractionError(f"Matrix {question_id} ({title[:40]!r}) has no rows.")
            for index, row in enumerate(rows):
                # The stem travels with every row: a row title is often just a
                # facet («فراوانی», «شدت ناراحتی») that means nothing alone.
                row_title = strip_html(row.get("title"))
                row_text = f"{title} — {row_title}" if title else row_title
                options = tuple(
                    Option(text=str(choice.get("name", "")), value=str(choice.get("name", "")))
                    for choice in row.get("choices") or []
                )
                if not options:
                    raise ExtractionError(
                        f"Matrix {question_id} row {index} has no columns."
                    )
                questions.append(
                    Question(
                        question_id=matrix_row_id(question_id, index),
                        question_text=row_text,
                        type=QuestionType.RADIO,
                        options=options,
                    )
                )

        else:
            # Recorded, not dropped. Skipping it removed the question from
            # the schema entirely: no answer was generated, validation had
            # nothing to flag (it only sees the schema), and the live form
            # was submitted with the question blank. As UNKNOWN the spec
            # must bind it or list it under `skip:` explicitly.
            log.warning(
                "Question %s has unsupported Porsline type %r (%r); recording "
                "it as UNKNOWN so it cannot vanish silently.",
                question_id, kind, title[:50],
            )
            questions.append(
                Question(question_id, title, QuestionType.UNKNOWN)
            )

    return questions


async def _read_state(page: Any) -> dict[str, Any]:
    return await page.evaluate(_TAGGER)


async def _read_state_settled(page: Any) -> dict[str, Any]:
    """Probe until the visible question set stops changing.

    A page turn — ours, or the renderer's own auto-advance — takes a moment
    to settle, and probing mid-turn tags a mix of the old and new pages (or
    just the old one). Clicks dispatched against that transient DOM can be
    lost while the probe still reports them registered, which surfaces only
    later, on the platform's review screen, as a question the walk counted
    filled. Two equal signatures a poll apart mark the settled set; the
    loop is bounded so a restless page cannot hang the fill.
    """
    state = await _read_state(page)
    for _ in range(10):
        await page.wait_for_timeout(_POLL_MS)
        nxt = await _read_state(page)
        if nxt["signature"] == state["signature"]:
            return nxt
        state = nxt
    return state


async def _wait_for_change(page: Any, signature: str) -> dict[str, Any] | None:
    """Wait until the visible question set changes. ``None`` if it never does."""
    for _ in range(_CHANGE_TIMEOUT_MS // _POLL_MS):
        await page.wait_for_timeout(_POLL_MS)
        state = await _read_state(page)
        if state["signature"] != signature or state["hasSend"]:
            await page.wait_for_timeout(_SETTLE_MS)
            return await _read_state(page)
    return None


async def _click_start(page: Any) -> bool:
    """Get past the welcome page. True once a question is showing."""
    state = await _read_state(page)
    if not state["hasStart"]:
        return bool(state["questions"])

    from playwright.async_api import Error as PlaywrightError

    log.info("Welcome page: clicking «شروع».")
    for attempt in range(1, _NAV_ATTEMPTS + 1):
        try:
            await page.locator(_START_BUTTON).first.click(force=True, timeout=15_000)
        except PlaywrightError as exc:
            log.debug("Could not click «شروع»: %s", exc)
        if await _wait_for_change(page, state["signature"]) is not None:
            return True
        log.debug("«شروع» did not take (attempt %d/%d).", attempt, _NAV_ATTEMPTS)
    return False


@register_extractor("porsline_v2")
class PorslineV2Extractor(SchemaExtractor):
    """Reads the whole instrument from the definition endpoint in one request.

    It still runs inside the page-walking template, but as a single "page": the
    definition is fetched in :meth:`prepare`, returned by :meth:`parse_page`,
    and :meth:`advance` immediately ends the walk. Nothing is typed into the
    live form.
    """

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._payload: dict[str, Any] | None = None

    async def prepare(self, page: Any) -> None:
        url = api_url_for(self.workspace.require_form_url())
        log.info("Fetching the survey definition from %s", url)

        # The page has already POSTed this endpoint to open a responder session,
        # so a GET on the same context returns the definition for that session.
        response = await page.request.post(url, data=_SESSION_REQUEST, timeout=60_000)
        if not response.ok:
            raise ExtractionError(
                f"{url} returned HTTP {response.status}. The survey may be closed, "
                f"the slug wrong, or the endpoint may have moved. (It answers POST "
                f"only; a 405 means the request method is no longer what it wants.)"
            )
        payload = await response.json()
        if not isinstance(payload, dict):
            raise ExtractionError(
                f"{url} returned {type(payload).__name__}, expected a JSON object."
            )
        self._payload = payload

        survey = payload.get("survey") or {}
        log.info(
            "Survey %r (id=%s): %d top-level item(s).",
            survey.get("name"), survey.get("id"), len(survey.get("questions") or []),
        )

    async def parse_page(self, page: Any) -> list[Question]:
        if self._payload is None:
            raise ExtractionError("prepare() did not run; no definition to parse.")
        questions = questions_from_definition(self._payload)

        kinds: dict[str, int] = {}
        for question in questions:
            kinds[str(question.type)] = kinds.get(str(question.type), 0) + 1
        log.info("Flattened to %d answerable question(s): %s", len(questions), kinds)
        return questions

    async def advance(self, page: Any) -> bool:
        return False


@register_submitter("porsline_v2")
class PorslineV2Submitter(FormSubmitter):
    """Fills the rendered form page by page.

    Matrix cells are addressed by ``(row, column)`` position — see
    :func:`matrix_row_id` for why there is no id to use instead — and every
    control is reached through the ``data-pb-*`` attributes the tagger writes,
    so a vendor redeploy that rehashes the CSS-module class names does not
    break the selectors.
    """

    async def prepare(self, page: Any) -> None:
        self._watch_writes(page)
        if not await _click_start(page):
            raise SubmissionError(
                "Clicked «شروع» but no question rendered. The welcome page markup "
                "has probably changed."
            )

    # --- what the send click did -------------------------------------------
    #
    # Success is never read off the page alone: on mI2fENmh the last statement
    # page says «… سپاسگزاریم» right above the send button, and a text match
    # there logged 20 forms as submitted that were never sent. A form counts as
    # sent only after the send button was clicked AND has left the page, with
    # either a 2xx write from the server or a thank-you text to show for it.

    def _send_log(self, page: Any) -> dict[str, Any]:
        logs = self.__dict__.setdefault("_send_logs", weakref.WeakKeyDictionary())
        return logs.setdefault(page, {"clicked": False, "writes": []})

    def _filled_signature(self, page: Any) -> dict[str, Any]:
        """The question set `fill_page` last probed on this page.

        `advance` compares it against the page now showing: a changed
        signature means the renderer already turned the page when the last
        answer landed (auto-advance forms), so the click that follows must
        not happen — it would skip the page just landed on.
        """
        logs = self.__dict__.setdefault(
            "_filled_signatures", weakref.WeakKeyDictionary()
        )
        return logs.setdefault(page, {"signature": None})

    def _watch_writes(self, page: Any) -> None:
        """Record same-origin writes made after the send click, with status."""
        state = self._send_log(page)

        def is_write(request: Any) -> bool:
            return request.method in ("POST", "PUT", "PATCH")

        def on_request(request: Any) -> None:
            if state["clicked"] and is_write(request):
                state["writes"].append([request, None])

        def on_response(response: Any) -> None:
            for write in state["writes"]:
                if write[0] is response.request and write[1] is None:
                    write[1] = response.status
                    break

        page.on("request", on_request)
        page.on("response", on_response)

    async def _send_visible(self, page: Any) -> bool:
        from playwright.async_api import Error as PlaywrightError

        try:
            return await page.locator(_SEND_BUTTON).first.is_visible(timeout=500)
        except PlaywrightError:
            return False

    async def _thanks_visible(self, page: Any) -> bool:
        from playwright.async_api import Error as PlaywrightError

        for selector in _SUCCESS_SELECTORS:
            try:
                if await page.locator(selector).first.is_visible(timeout=500):
                    return True
            except PlaywrightError:
                continue
        return False

    async def fill_page(self, page: Any, answers: dict[str, str]) -> int:
        state = await _read_state_settled(page)
        self._filled_signature(page)["signature"] = state["signature"]
        log.debug(
            "%s: filling page %s (%d question(s)).",
            self.name, state["signature"] or "(no questions)", len(state["questions"]),
        )
        filled = 0

        for entry in state["questions"]:
            match entry["kind"]:
                case "matrix":
                    filled += await self._fill_matrix(page, entry, answers)
                case "choice":
                    filled += await self._fill_choice(page, entry, answers)
                case "text":
                    filled += await self._fill_text(page, entry, answers)
                case "voice":
                    # Answered as text and exported to a transcript file; there
                    # is nothing here a browser can fill.
                    log.debug("Leaving voice question %s empty (optional).", entry["id"])
                case _:
                    if answers.get(entry["id"]) is not None:
                        log.warning(
                            "%s: question %s renders in a form this provider "
                            "cannot fill; leaving it blank.",
                            self.name, entry["id"],
                        )
                    else:
                        log.debug("Nothing to fill for question %s.", entry["id"])

        return filled

    async def _fill_matrix(
        self, page: Any, entry: dict[str, Any], answers: dict[str, str]
    ) -> int:
        matrix_id = entry["id"]
        columns = [normalize_for_match(col) for col in entry["cols"]]
        filled = 0
        attempted: dict[int, int] = {}

        for row_index, row in enumerate(entry["rows"]):
            if row.get("answered"):
                continue
            question_id = matrix_row_id(matrix_id, row_index)
            answer = answers.get(question_id)
            if answer is None:
                log.warning(
                    "%s: no answer for matrix row %s (%r).",
                    self.name, question_id, row.get("title", "")[:40],
                )
                continue

            column_index = self._column_index(answer, columns)
            if column_index is None:
                log.warning(
                    "%s: answer %r for %s matches none of the columns %s.",
                    self.name, answer, question_id, entry["cols"],
                )
                continue
            if column_index >= row.get("cells", 0):
                log.warning(
                    "%s: column %d is out of range for row %s (%d cells).",
                    self.name, column_index, question_id, row.get("cells", 0),
                )
                continue

            attempted[row_index] = column_index
            cell = page.locator(
                f'[{_TAG}-q="{matrix_id}"][{_TAG}-row="{row_index}"]'
                f'[{_TAG}-col="{column_index}"]'
            ).first
            if await self._click(cell, question_id):
                filled += 1

        # Check the DOM instead of trusting the click count. A radio that failed
        # to register is the one failure mode that would otherwise reach the
        # platform as a required field left blank — and the form then refuses to
        # submit, several pages later, with nothing pointing back to the cause.
        # Rows we clicked that are still blank get one more click before the
        # warning: a dispatch the SPA dropped is the usual cause, and it is
        # the cheapest one to retry.
        async def _current() -> dict[str, Any] | None:
            after = await _read_state(page)
            return next(
                (q for q in after["questions"]
                 if q["id"] == matrix_id and q["kind"] == "matrix"),
                None,
            )

        current = await _current()
        if current is not None:
            rows = current["rows"]
            dropped = [
                index for index in attempted
                if index < len(rows) and not rows[index].get("answered")
            ]
            if dropped:
                log.debug(
                    "%s: matrix %s has %d clicked-but-unanswered row(s); "
                    "clicking them again.", self.name, matrix_id, len(dropped),
                )
                for row_index in dropped:
                    cell = page.locator(
                        f'[{_TAG}-q="{matrix_id}"][{_TAG}-row="{row_index}"]'
                        f'[{_TAG}-col="{attempted[row_index]}"]'
                    ).first
                    await self._click(cell, matrix_row_id(matrix_id, row_index))
                current = await _current() or current
                rows = current["rows"]

            filled = sum(
                1 for index in attempted
                if index < len(rows) and rows[index].get("answered")
            )
            blank = [
                index for index, row in enumerate(rows) if not row.get("answered")
            ]
            if blank:
                shown = ", ".join(str(i) for i in blank[:12])
                log.warning(
                    "%s: matrix %s still has %d unanswered row(s) after filling: %s%s",
                    self.name, matrix_id, len(blank), shown,
                    "…" if len(blank) > 12 else "",
                )

        return filled

    @staticmethod
    def _column_index(answer: str, columns: list[str]) -> int | None:
        """Which column a stored answer refers to.

        Phase 3 snaps answers onto the schema's own option strings, so exact
        equality after normalization is the expected path. Matrix column labels
        are short ("0", "3+/4+"), which makes fuzzy matching more dangerous than
        useful here — a near miss silently records the wrong score — so an
        unmatched answer is reported rather than guessed at.
        """
        target = normalize_for_match(answer)
        for index, column in enumerate(columns):
            if column and column == target:
                return index
        return None

    async def _fill_choice(
        self, page: Any, entry: dict[str, Any], answers: dict[str, str]
    ) -> int:
        question_id = entry["id"]
        answer = answers.get(question_id)
        if entry.get("multi"):
            return await self._fill_checkbox(page, entry, answer)
        if entry.get("answered"):
            return 0
        if answer is None:
            log.warning("%s: no answer for choice question %s.", self.name, question_id)
            return 0

        target = normalize_for_match(answer)
        options = [normalize_for_match(option) for option in entry["options"]]

        index = self._match_choice_index(target, options)
        if index is None:
            log.warning(
                "%s: answer %r for %s matches none of %s.",
                self.name, answer, question_id, entry["options"],
            )
            return 0

        # Verify, don't trust the dispatch: a click the SPA drops leaves the
        # radio unset, «بعدی» then pages past a required question, and the
        # form is sent with it blank. One retry (tags are rewritten by the
        # poll's re-read, so the locator is rebuilt for it).
        for attempt in range(2):
            radio = page.locator(f'[{_TAG}-q="{question_id}"][{_TAG}-i="{index}"]').first
            if not await self._click(radio, question_id):
                return 0
            if await self._wait_answered(page, question_id):
                return 1
            if attempt == 0:
                log.debug(
                    "%s: choice for %s did not register first time; retrying.",
                    self.name, question_id,
                )
        log.warning(
            "%s: choice for %s did not register after two clicks; "
            "leaving it blank.", self.name, question_id,
        )
        return 0

    async def _wait_answered(self, page: Any, question_id: str) -> bool:
        """True once the probe shows ``question_id`` answered — or gone.

        Gone means the page moved on, which on this renderer follows a
        registered answer; still present and unanswered is the dropped
        click this exists to catch.
        """
        for _ in range(6):
            state = await _read_state(page)
            entry = next(
                (q for q in state["questions"] if q["id"] == question_id), None)
            if entry is None or entry.get("answered"):
                return True
            await page.wait_for_timeout(_POLL_MS)
        return False

    async def _fill_checkbox(
        self, page: Any, entry: dict[str, Any], answer: str | None
    ) -> int:
        """Tick every choice an ``"A | B"`` answer names. 1 if any was ticked.

        A box that is already ticked is left alone: a second click clears it.
        Ticking never turns the page, so «بعدی» still has to be clicked.
        """
        question_id = entry["id"]
        if answer is None:
            log.warning("%s: no answer for checkbox question %s.", self.name, question_id)
            return 0
        options = [normalize_for_match(option) for option in entry["options"]]
        checked = list(entry.get("checked") or [False] * len(options))

        ticked = 0
        for part in str(answer).split(_MULTI_SEPARATOR):
            target = normalize_for_match(part)
            if not target:
                continue
            index = self._match_choice_index(target, options)
            if index is None:
                log.warning(
                    "%s: answer part %r for %s matches none of %s.",
                    self.name, part.strip(), question_id, entry["options"],
                )
                continue
            if checked[index]:
                continue
            box = page.locator(f'[{_TAG}-q="{question_id}"][{_TAG}-i="{index}"]').first
            if await self._click(box, question_id):
                checked[index] = True
                ticked += 1
        return 1 if ticked else 0

    @staticmethod
    def _strip_numbering(text: str) -> str:
        """``text`` without a leading choice number, or itself if that is all it is.

        A purely numeric label («۵» on a 1–7 scale) must survive intact —
        stripping it to '' is what made those options unmatchable.
        """
        stripped = _NUMBERING.sub("", text, count=1).strip()
        return stripped or text

    @classmethod
    def _match_choice_index(cls, target: str, options: list[str]) -> int | None:
        """Which option ``target`` (both already normalized) refers to.

        Exact first. Then exact again with any rendered choice number
        stripped from BOTH sides, so «موافقم» finds a «1 موافقم» label (and
        vice versa) deterministically, instead of through the fuzzy tier
        whose 85-point bar a short option cannot clear. The tagger already
        strips honest numbering; this tier covers what it cannot tell apart
        from content (a global counter, a differently punctuated label).
        Fuzzy last, as before.
        """
        for index, option in enumerate(options):
            if option and option == target:
                return index
        stripped_target = cls._strip_numbering(target)
        for index, option in enumerate(options):
            if option and cls._strip_numbering(option) == stripped_target:
                return index
        return cls._fuzzy_index(target, options)

    @staticmethod
    def _fuzzy_index(target: str, options: list[str]) -> int | None:
        """Last-resort match for a choice label that drifted since extraction.

        Only used for prose-length options, never for matrix columns.
        """
        from thefuzz import fuzz

        best_index, best_score = None, 85
        for index, option in enumerate(options):
            if not option:
                continue
            score = int(fuzz.ratio(target, option))
            if score > best_score:
                best_index, best_score = index, score
        return best_index

    async def _fill_text(
        self, page: Any, entry: dict[str, Any], answers: dict[str, str]
    ) -> int:
        question_id = entry["id"]
        answer = answers.get(question_id)
        if answer is None or not str(answer).strip():
            log.warning("%s: no answer for text question %s.", self.name, question_id)
            return 0
        if entry.get("combobox"):
            # Typing into a dropdown's search box only filters its menu;
            # nothing is recorded until an option is clicked, and this
            # renderer has no option-clicking path. Counted as filled, the
            # answer was silently lost; say so instead.
            log.warning(
                "%s: question %s is a dropdown; typing the answer would "
                "record nothing, so it is left blank.", self.name, question_id,
            )
            return 0
        fields = entry.get("fields") or []
        if not fields:
            log.warning(
                "%s: text question %s has no field to type into.",
                self.name, question_id,
            )
            return 0
        if fields[0].get("value"):
            return 0

        field = page.locator(f'[{_TAG}-q="{question_id}"][{_TAG}-i="0"]').first
        from playwright.async_api import Error as PlaywrightError

        try:
            await field.fill(str(answer), timeout=15_000)
            return 1
        except PlaywrightError as exc:
            log.warning("%s: could not type into %s: %s", self.name, question_id, exc)
            return 0

    async def _click(self, locator: Any, question_id: str) -> bool:
        """Select a choice by dispatching the click rather than aiming at it.

        The radio is an ``<input>`` hidden behind a styled ``<span>``: it has no
        usable hit box, and a matrix is both wider and taller than the viewport,
        so Playwright's real mouse click fails with "Element is outside of the
        viewport" — even with ``force=True``, which skips the actionability
        checks but still needs a point to aim at. Scrolling does not help,
        because the obstacle is the element's own geometry, not the page's.

        ``dispatch_event`` sends a bubbling DOM click straight to the element,
        which React's delegated listener handles exactly like a user's, and it
        costs no actionability wait — which matters when one page holds 35 of
        them. Whether the click actually *registered* is then checked against
        the DOM by the caller rather than assumed.
        """
        from playwright.async_api import Error as PlaywrightError

        try:
            await locator.dispatch_event("click", timeout=10_000)
            return True
        except PlaywrightError as exc:
            log.warning("%s: could not click %s: %s", self.name, question_id, exc)
            return False

    async def advance(self, page: Any) -> bool:
        state = await _read_state(page)

        if state["hasSend"]:
            await self._finish(page)
            return False

        filled_signature = self._filled_signature(page)["signature"]
        if filled_signature is not None and state["signature"] != filled_signature:
            # The renderer turned the page itself when the last answer
            # landed — on auto-advance forms (digital_empathy_marital_fa)
            # every answer moves to the next question unaided. Clicking
            # «بعدی» now would skip the question just landed on, leaving
            # every other question blank while the walk looks healthy.
            # Report the move; the loop fills the page already showing.
            log.debug(
                "%s: form advanced on its own after filling (%s -> %s); "
                "not clicking further.", self.name,
                filled_signature or "(none)", state["signature"] or "(none)",
            )
            return True

        if state["hasConfirm"]:
            # «ادامه» validates the group and stays on the same page, relabelling
            # its own button to «بازبینی»; «بعدی» is what actually turns it.
            #
            # So this click must NOT wait for the question set to change. An
            # earlier version reused the retrying navigation helper here, which
            # waited 12s for a change that never comes, gave up, and clicked
            # «ادامه» twice more — and those surplus clicks landed on the
            # relabelled button and jumped the form forward, silently skipping
            # the whole first matrix. 35 required cells went unanswered and
            # nothing in the log said so.
            await self._click_once(page, _CONFIRM_BUTTON)
            after = await _read_state(page)
            if after["hasSend"]:
                await self._finish(page)
                return False
            if after["signature"] != state["signature"]:
                return True
            state = after

        if not state["nextEnabled"]:
            log.info("«بعدی» is disabled and no send button is showing; stopping.")
            return False

        moved = await self._click_and_settle(page, _NEXT_BUTTON, state["signature"])
        if not moved:
            after = await _read_state(page)
            if after["hasSend"]:
                await self._finish(page)
            return False
        return True

    async def _click_once(self, page: Any, selector: str) -> None:
        """Click a button that is not expected to turn the page."""
        from playwright.async_api import Error as PlaywrightError

        try:
            await page.locator(selector).first.click(force=True, timeout=15_000)
        except PlaywrightError as exc:
            log.debug("Could not click %s: %s", selector, exc)
        await page.wait_for_timeout(_SETTLE_MS)

    async def _click_and_settle(self, page: Any, selector: str, signature: str) -> bool:
        """Click a navigation button, retrying the clicks Porsline drops.

        Clicks landing mid-transition are silently ignored by the SPA, so this
        waits for the visible question set to actually change rather than
        trusting a sleep — otherwise the walk clicks "next" over a page it never
        filled.
        """
        from playwright.async_api import Error as PlaywrightError

        for attempt in range(1, _NAV_ATTEMPTS + 1):
            if attempt > 1:
                # The previous click may have landed after its wait already
                # gave up (a slow SPA turn outliving the poll): the page has
                # moved, and clicking again would skip the page it moved to.
                now = await _read_state(page)
                if now["signature"] != signature or now["hasSend"]:
                    return True
            target = page.locator(selector).first
            try:
                await target.click(force=True, timeout=15_000)
            except PlaywrightError as exc:
                log.debug("Could not click %s: %s", selector, exc)

            if await _wait_for_change(page, signature) is not None:
                return True
            log.debug(
                "Porsline ignored the %s click (attempt %d/%d).",
                selector, attempt, _NAV_ATTEMPTS,
            )
        return False

    async def _finish(self, page: Any) -> None:
        """Click through the end-of-form buttons until the platform confirms.

        The last page shows «بازبینی» (review) before the final send, and the
        vendor has changed how many steps sit between the two. Clicking whatever
        send button is present and re-checking is more durable than encoding a
        fixed number of screens.
        """
        from playwright.async_api import Error as PlaywrightError

        state = self._send_log(page)
        for attempt in range(1, _FINISH_ATTEMPTS + 1):
            # Never ask "did it work?" before the first click: the page above
            # the send button may already be thanking the respondent.
            button = page.locator(_SEND_BUTTON).first
            if not await button.count():
                return
            label = ""
            try:
                label = (await button.inner_text()).strip()
            except PlaywrightError:
                pass
            log.info("%s: clicking the send button (%r), step %d.", self.name, label, attempt)
            state["clicked"] = True
            try:
                await button.click(force=True, timeout=20_000)
            except PlaywrightError as exc:
                log.warning("%s: send click failed: %s", self.name, exc)
                return
            await page.wait_for_timeout(2_500)
            if not await self._send_visible(page):
                return

    async def detect_success(self, page: Any) -> bool:
        state = self._send_log(page)
        if not state["clicked"]:
            return False

        loop = asyncio.get_running_loop()
        started = loop.time()
        while True:
            writes = state["writes"]
            accepted = any(s is not None and 200 <= s < 300 for _, s in writes)
            if not await self._send_visible(page):
                if accepted:
                    return True
                if await self._thanks_visible(page):
                    return True
            in_flight = any(s is None for _, s in writes)
            waited = loop.time() - started
            if waited >= _CONFIRM_TIMEOUT_S or (not in_flight and waited >= 10.0):
                break
            await asyncio.sleep(0.5)

        if any(s is None for _, s in state["writes"]):
            raise SubmissionUncertainError(
                "the send request left the browser and was never answered; the "
                "response may have landed — check the survey's own count before "
                "re-running this file."
            )
        refused = [f"{s} {w.url}" for w, s in state["writes"] if s is not None and s >= 300]
        # Name what the final page still shows unanswered (the review screen
        # lists exactly those) before the generic verdict below: the walk's
        # own filled count cannot be trusted over the platform's, and the
        # receipt screenshot is a poor search index when this stays unnamed.
        try:
            showing = await _read_state(page)
            unanswered = [
                q["id"] for q in showing["questions"]
                if (q["kind"] == "matrix"
                    and any(not r.get("answered") for r in q.get("rows", [])))
                or (q["kind"] == "text"
                    and not any(f.get("value") for f in q.get("fields", [])))
                or (q["kind"] == "choice" and not q.get("answered"))
            ]
            if unanswered:
                log.warning(
                    "%s: question(s) still unanswered on the final page: %s",
                    self.name, ", ".join(unanswered),
                )
        except Exception as exc:  # diagnostics only; never mask the verdict
            log.debug("%s: could not probe the final page: %s", self.name, exc)
        log.warning(
            "%s: no confirmation after the send click (send button %s; refused: %s).",
            self.name, "still showing" if await self._send_visible(page) else "gone",
            ", ".join(refused) or "none",
        )
        return False
