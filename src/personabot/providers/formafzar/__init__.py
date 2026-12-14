"""FormAfzar provider — formafzar.com (Ravesh form builder).

Established against a live classic form of 35 pages (2026-12-14).

* The public page is an empty shell. Its loader script names the form
  (``domain``, ``formId``), and ``POST <domain>/form/getForm/<formId>`` returns
  the whole definition: a page → section → field tree plus the option lists.
  Extraction reads that and types nothing into the form.
* A classic form keeps every page in the DOM and shows one. «مرحله بعد» and
  «ثبت فرم» are both ``button.ravesh-button.submit``, so the end is recognised
  by the request it makes: ``POST …/form/save/<id>``, answered with
  ``{"status": 1}`` when the response was recorded.
* The DOM carries no field ids (input names are random on every load), so a
  field is matched to the schema by its title, duplicates in order.
* A toggle left alone records its "off" text, so it always needs an answer.

Not supported, because none was seen live: ``line`` forms (one question per
screen, advancing on its own), matrices, searchable dropdowns, hidden titles and
other field types. Extraction names them and stops. A captcha is never solved:
submission stops if the page shows one.
"""

from __future__ import annotations

import asyncio
import re
import weakref
from html import unescape
from typing import Any
from urllib.parse import parse_qs, urlparse

from bs4 import BeautifulSoup

from personabot.domain.models import Option, Question, QuestionType
from personabot.domain.text import normalize_for_match
from personabot.errors import (
    CircuitError,
    ExtractionError,
    SubmissionError,
    SubmissionUncertainError,
)
from personabot.logging_setup import get_logger
from personabot.providers.base import FormSubmitter, SchemaExtractor
from personabot.providers.registry import register_extractor, register_submitter

log = get_logger(__name__)

_TYPES = {
    "radio": QuestionType.RADIO,
    "list": QuestionType.SELECT,
    "toggle": QuestionType.RADIO,
    "checkbox": QuestionType.CHECKBOX,
    "text": QuestionType.TEXT,
    "number": QuestionType.TEXT,
    "multiline": QuestionType.TEXT,
}
_CONTAINERS = ("page", "section")
_STATIC = ("label",)

_BUTTON = ".ravesh-form-main-container button.ravesh-button.submit"
_FIELD = ".form-design-field"
_CAPTCHA = ".form-captcha, .form-recaptcha"
_SEND_PATH = "/form/save/"
# Between the choices of one checkbox answer, as in the other providers.
_MULTI_SEPARATOR = "|"

_CHANGE_TIMEOUT_MS = 12_000
_POLL_MS = 200
_REPLY_TIMEOUT_S = 30.0

_DIGITS = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")

# What the current page shows. Each field is tagged so it can be addressed.
_READ_PAGE = """
() => {
  const seen = (el) => el.getClientRects().length > 0;
  const fields = [...document.querySelectorAll('.form-design-field[class*="form-field-"]')]
    .map((field, index) => {
      field.setAttribute('data-pb-f', index);
      const kind = [...field.classList]
        .find((c) => c.startsWith('form-field-')).slice('form-field-'.length);
      const title = field.querySelector('.title-str');
      const boxes = [...field.querySelectorAll(
        '.wrapper input[type=radio], .wrapper input[type=checkbox]')];
      const options = [...field.querySelectorAll('select option')].filter((o) => o.value !== '');
      return {
        index, kind,
        title: title ? title.textContent : '',
        visible: seen(field),
        checked: boxes.map((box) => box.checked),
        labels: kind === 'list'
          ? options.map((o) => o.textContent)
          : boxes.map((box) => (box.closest('label') || box).textContent),
        values: options.map((o) => o.value),
      };
    });
  return {
    fields,
    errors: [...document.querySelectorAll('.ravesh-error-tip')]
      .filter(seen).map((el) => el.textContent.trim()),
    signature: fields.filter((f) => f.visible).map((f) => f.index).join(','),
  };
}
"""


# ============================================================== definition

def definition_url(html: str) -> str:
    """The ``getForm`` endpoint of the form a public page loads."""
    match = re.search(r'src="([^"]*bundle\.ashx\?f=FormInsert\.js[^"]*)"', html)
    query = parse_qs(urlparse(unescape(match[1])).query) if match else {}
    try:
        server, domain, form_id = (query[key][0] for key in ("serverUrl", "domain", "formId"))
    except KeyError:
        raise ExtractionError(
            "This page carries no FormAfzar loader script. Check that the URL is "
            "a public form (…/form/<code>) and that the form is open."
        ) from None
    return f"{server.rstrip('/')}/{domain}/form/getForm/{form_id}"


def _on(value: Any) -> bool:
    """The builder stores booleans as «True» / «False» strings."""
    return str(value).lower() == "true"


def _title(entry: dict[str, Any]) -> str:
    rich = (entry.get("property") or {}).get("richTitle")
    text = BeautifulSoup(rich, "html.parser").get_text() if rich else entry.get("title")
    return str(text or "").strip()


def _question(entry: dict[str, Any], lists: dict[int, list[str]]) -> Question:
    kind, props = entry["type"], entry.get("property") or {}
    title = _title(entry)
    where = f"Field {entry['id']} ({title[:40]!r})"
    if not title or _on(props.get("hiddenTitle")):
        raise ExtractionError(
            f"{where} has a hidden or empty title, and the page offers nothing "
            f"else to find it by."
        )
    if kind == "list" and _on(props.get("allowSearch")):
        raise ExtractionError(f"{where} is a searchable dropdown, which is not supported.")

    labels: list[str] = []
    if kind == "toggle":
        labels = [str(props.get(key) or "").strip() for key in ("onText", "offText")]
    elif kind in ("radio", "list", "checkbox"):
        list_id = str(props.get("listIds") or "").split(",")[0].strip()
        labels = lists.get(int(list_id), []) if list_id else []
    if _TYPES[kind] is not QuestionType.TEXT and not (labels and all(labels)):
        raise ExtractionError(f"{where} has no options, or an unnamed one.")

    return Question(
        str(entry["id"]), title, _TYPES[kind],
        tuple(Option(text=label, value=label) for label in labels),
    )


def questions_from_definition(payload: dict[str, Any]) -> list[Question]:
    """Flatten a form definition into the pipeline's schema, in page order."""
    form_type = (payload.get("form") or {}).get("type")
    if form_type != "classic":
        raise ExtractionError(
            f"{form_type!r} forms are not supported, only «classic» ones (a «line» "
            f"form shows one question per screen and advances on its own)."
        )

    lists = {
        item["id"]: [str(o.get("title", "")).strip() for o in item.get("items") or []]
        for item in payload.get("lists") or []
    }
    children: dict[int, list[dict[str, Any]]] = {}
    for entry in payload.get("fields") or []:
        children.setdefault(entry.get("parentId") or 0, []).append(entry)

    questions: list[Question] = []

    def walk(parent: int) -> None:
        ordered = sorted(
            children.get(parent, []),
            key=lambda e: (e.get("order") or 0, e.get("column") or 0),
        )
        for entry in ordered:
            kind = entry.get("type")
            if _on((entry.get("property") or {}).get("hidden")):
                continue
            if kind in _CONTAINERS:
                walk(entry["id"])
            elif kind in _TYPES:
                questions.append(_question(entry, lists))
            elif kind not in _STATIC:
                raise ExtractionError(
                    f"Field {entry.get('id')} ({_title(entry)[:40]!r}) has the "
                    f"unsupported type {kind!r}."
                )

    walk(0)
    if payload.get("rules"):
        log.warning(
            "The form has conditional rules: a field they hide is not filled, and "
            "every other one is expected to have an answer."
        )
    return questions


# ============================================================== extraction

@register_extractor("formafzar")
class FormAfzarExtractor(SchemaExtractor):
    """Reads the definition the page itself loads; one «page», nothing typed."""

    nav_wait_until = "load"

    def __init__(self, *args: Any, **kwargs: Any) -> None:
        super().__init__(*args, **kwargs)
        self._payload: dict[str, Any] | None = None

    async def prepare(self, page: Any) -> None:
        url = definition_url(await page.content())
        log.info("Fetching the form definition from %s", url)
        response = await page.request.post(
            url,
            multipart={
                "group": "public", "token": "undefined", "loginMode": "False",
                "loginToken": "", "timing": "", "editToken": "",
            },
            timeout=60_000,
        )
        if not response.ok:
            raise ExtractionError(f"{url} returned HTTP {response.status}.")
        body = await response.json()
        if body.get("status") != 1:
            raise ExtractionError(
                f"FormAfzar withheld the form: {body.get('message') or 'no reason given'}."
            )
        self._payload = body["data"][0]
        if (self._payload.get("property") or {}).get("captcha") not in (None, False, "False"):
            log.warning("This form has a captcha: it can be read but not submitted.")

    async def parse_page(self, page: Any) -> list[Question]:
        if self._payload is None:
            raise ExtractionError("prepare() did not run; no definition to parse.")
        return questions_from_definition(self._payload)

    async def advance(self, page: Any) -> bool:
        return False


# ============================================================== submission

@register_submitter("formafzar")
class FormAfzarSubmitter(FormSubmitter):
    nav_wait_until = "load"

    async def prepare(self, page: Any) -> None:
        from playwright.async_api import Error as PlaywrightError

        self._watch_send(page)
        try:
            await page.wait_for_selector(_FIELD, state="attached")
        except PlaywrightError as exc:
            # Nothing has been sent: the definition did not arrive on this route.
            raise CircuitError("the form never rendered a field.") from exc
        if await page.locator(_CAPTCHA).count():
            raise SubmissionError("the form asks for a captcha, which is not solved.")

    # --- the send request --------------------------------------------------

    def _sends(self, page: Any) -> list[dict[str, Any]]:
        logs = self.__dict__.setdefault("_send_logs", weakref.WeakKeyDictionary())
        return logs.setdefault(page, [])

    def _watch_send(self, page: Any) -> None:
        sends = self._sends(page)

        def on_request(request: Any) -> None:
            if request.method == "POST" and _SEND_PATH in request.url:
                sends.append({"request": request, "failed": False, "reply": None})

        def on_failed(request: Any) -> None:
            for send in sends:
                if send["request"] is request:
                    send["failed"] = True

        async def on_response(response: Any) -> None:
            from playwright.async_api import Error as PlaywrightError

            for send in sends:
                if send["request"] is response.request:
                    # Read at once: the page may navigate away right after.
                    try:
                        body = await response.json() if response.status == 200 else None
                    except (PlaywrightError, ValueError):
                        body = None
                    send["reply"] = (response.status, body)

        page.on("request", on_request)
        page.on("requestfailed", on_failed)
        page.on("response", on_response)

    # --- filling -----------------------------------------------------------

    def _shown_questions(
        self, fields: list[dict[str, Any]]
    ) -> list[tuple[dict[str, Any], Question]]:
        """Pair each visible field with its question, by title and order."""
        by_title: dict[str, list[Question]] = {}
        for question in self.schema.questions:
            by_title.setdefault(normalize_for_match(question.question_text), []).append(question)

        pairs = []
        used: dict[str, int] = {}
        for entry in fields:
            if entry["kind"] not in _TYPES:
                continue
            title = normalize_for_match(entry["title"])
            index = used[title] = used.get(title, -1) + 1
            if not entry["visible"]:
                continue
            matches = by_title.get(title, [])
            if index >= len(matches):
                raise SubmissionError(
                    f"the form shows {entry['title'].strip()[:40]!r}, which the schema "
                    f"does not have. Has the form changed since phase 1?"
                )
            pairs.append((entry, matches[index]))
        return pairs

    async def fill_page(self, page: Any, answers: dict[str, str]) -> int:
        state = await page.evaluate(_READ_PAGE)
        filled = 0
        for entry, question in self._shown_questions(state["fields"]):
            answer = str(answers.get(question.question_id) or "").strip()
            if not answer:
                if entry["kind"] == "toggle":
                    raise SubmissionError(
                        f"no answer for toggle {question.question_id}; leaving it would "
                        f"record its «off» side."
                    )
                log.warning("%s: no answer for question %s.", self.name, question.question_id)
                continue
            await self._apply(page, entry, question, answer)
            filled += 1
        return filled

    async def _apply(
        self, page: Any, entry: dict[str, Any], question: Question, answer: str
    ) -> None:
        kind = entry["kind"]
        root = page.locator(f'[data-pb-f="{entry["index"]}"]')

        if _TYPES[kind] is QuestionType.TEXT:
            if kind == "number":
                answer = answer.translate(_DIGITS)
            await root.locator(".wrapper input, .wrapper textarea").first.fill(answer)
            return

        def index_of(part: str, labels: Any) -> int:
            target = normalize_for_match(part)
            for index, label in enumerate(labels):
                if normalize_for_match(label) == target:
                    return index
            raise SubmissionError(
                f"answer {part.strip()!r} for {question.question_id} matches none of "
                f"{[label.strip() for label in labels]}."
            )

        if kind == "list":
            index = index_of(answer, entry["labels"])
            await root.locator("select").select_option(value=entry["values"][index])
            return

        boxes = root.locator(".wrapper input[type=radio], .wrapper input[type=checkbox]")
        if kind == "toggle":
            # One box: ticked is the first option, clear is the second.
            wanted = [index_of(answer, question.option_values) == 0]
        else:
            parts = answer.split(_MULTI_SEPARATOR) if kind == "checkbox" else [answer]
            chosen = {index_of(part, entry["labels"]) for part in parts if part.strip()}
            wanted = [index in chosen for index in range(len(entry["checked"]))]

        for index, (want, have) in enumerate(zip(wanted, entry["checked"])):
            # A radio is only ever picked; the one it replaces clears itself.
            if want != have and (want or kind != "radio"):
                await boxes.nth(index).locator("xpath=ancestor::label[1]").click()

        have_now = [await boxes.nth(i).is_checked() for i in range(len(wanted))]
        if have_now != wanted:
            raise SubmissionError(f"the choice for {question.question_id} did not register.")

    # --- moving on ---------------------------------------------------------

    async def advance(self, page: Any) -> bool:
        from playwright.async_api import Error as PlaywrightError

        sends = self._sends(page)
        before = await page.evaluate(_READ_PAGE)
        try:
            await page.locator(_BUTTON).filter(visible=True).first.click()
        except PlaywrightError as exc:
            if not sends:
                raise SubmissionError(f"could not click the next/send button: {exc}") from exc

        errors: list[str] = []
        for _ in range(_CHANGE_TIMEOUT_MS // _POLL_MS):
            await page.wait_for_timeout(_POLL_MS)
            if sends:
                return False
            after = await page.evaluate(_READ_PAGE)
            errors = after["errors"]
            if errors:
                break
            if after["signature"] != before["signature"]:
                return True
        raise SubmissionError(
            f"the form did not move on: {'; '.join(errors) or 'no error message shown'}."
        )

    async def detect_success(self, page: Any) -> bool:
        sends = self._sends(page)
        if not sends:
            return False
        send = sends[-1]

        loop = asyncio.get_running_loop()
        deadline = loop.time() + _REPLY_TIMEOUT_S
        while send["reply"] is None and not send["failed"] and loop.time() < deadline:
            await asyncio.sleep(0.2)

        status, body = send["reply"] or (None, None)
        if not isinstance(body, dict):
            raise SubmissionUncertainError(
                f"the send request left the browser and got no readable answer "
                f"(HTTP {status}); check the form's own count before re-running this file."
            )
        if body.get("status") == 1:
            return True
        log.warning("%s: the form refused the response: %s %s",
                    self.name, body.get("message"), body.get("data"))
        return False
