"""FormAfzar provider against a definition and markup shaped like the live form.

Both are synthetic but reproduce the live structure: a definition whose fields
form a page → section → field tree, and a classic form that keeps every page in
the DOM, shows one, and POSTs ``form/save/<id>`` from the last page's button.
"""

from __future__ import annotations

from types import SimpleNamespace

import pytest

from personabot.domain.models import FormSchema, QuestionType
from personabot.errors import ExtractionError, SubmissionError, SubmissionUncertainError
from personabot.providers import formafzar
from personabot.providers.formafzar import (
    FormAfzarExtractor,
    FormAfzarSubmitter,
    definition_url,
    questions_from_definition,
)

LIKERT = ("5 - کاملا موافقم", "3- نظری ندارم", "1 - کاملا مخالفم")


def field(fid, parent, kind, title="", order=1, column=1, **prop):
    return {
        "id": fid, "parentId": parent, "type": kind, "title": title,
        "order": order, "column": column, "property": prop,
    }


def choices(list_id, *titles):
    return {
        "id": list_id,
        "items": [
            {"id": list_id * 100 + i, "title": title, "order": i + 1}
            for i, title in enumerate(titles)
        ],
    }


def definition(*fields, lists=(), form_type="classic", rules=()):
    return {
        "form": {"id": 1, "title": "t", "type": form_type},
        "fields": list(fields),
        "lists": list(lists),
        "rules": list(rules),
        "property": {"captcha": False},
    }


# ===== definition =====

def test_fields_come_out_in_page_order_not_payload_order():
    payload = definition(
        field(9, 8, "radio", "دوم", listIds="2"),
        field(8, 2, "section"),
        field(2, 0, "page", order=2),
        field(1, 0, "page", order=1),
        field(5, 1, "section", order=2),
        field(4, 1, "section", order=1),
        field(7, 5, "text", "پایان صفحه اول"),
        field(6, 4, "number", "سن"),
        lists=[choices(2, *LIKERT)],
    )

    questions = questions_from_definition(payload)

    assert [q.question_id for q in questions] == ["6", "7", "9"]
    assert [q.type for q in questions] == [QuestionType.TEXT, QuestionType.TEXT, QuestionType.RADIO]
    assert questions[2].option_values == LIKERT


def test_each_choice_type_takes_its_options():
    payload = definition(
        field(1, 0, "page"),
        field(2, 1, "list", "سن", order=1, listIds="20"),
        field(3, 1, "checkbox", "منابع", order=2, listIds="21"),
        field(4, 1, "toggle", "جنسیت", order=3, onText="آقا", offText="خانم"),
        lists=[choices(20, "20 - 29", "30 - 39"), choices(21, "اینترنت", "دوستان")],
    )

    questions = questions_from_definition(payload)

    assert [(q.type, q.option_values) for q in questions] == [
        (QuestionType.SELECT, ("20 - 29", "30 - 39")),
        (QuestionType.CHECKBOX, ("اینترنت", "دوستان")),
        (QuestionType.RADIO, ("آقا", "خانم")),
    ]


def test_labels_and_hidden_fields_ask_nothing():
    payload = definition(
        field(1, 0, "page"),
        field(2, 1, "label", "راهنما"),
        field(3, 1, "text", "پنهان", hidden="True"),
        field(4, 1, "section", hidden="True"),
        field(5, 4, "text", "درون بخش پنهان"),
        field(6, 1, "text", "نام"),
    )

    assert [q.question_id for q in questions_from_definition(payload)] == ["6"]


@pytest.mark.parametrize(
    ("extra", "message"),
    [
        ({"kind": "matrix"}, "matrix"),
        ({"kind": "list", "allowSearch": "True", "listIds": "2"}, "searchable"),
        ({"kind": "text", "hiddenTitle": "True"}, "title"),
    ],
)
def test_what_the_submitter_cannot_fill_fails_extraction(extra, message):
    kind = extra.pop("kind")
    payload = definition(
        field(1, 0, "page"), field(2, 1, kind, "سؤال", **extra), lists=[choices(2, "الف")]
    )

    with pytest.raises(ExtractionError, match=message):
        questions_from_definition(payload)


def test_a_one_question_per_screen_form_is_refused():
    payload = definition(field(1, 0, "page"), field(2, 1, "text", "نام"), form_type="line")

    with pytest.raises(ExtractionError, match="line"):
        questions_from_definition(payload)


# ===== extraction =====

FORM_PAGE = """<script src="/pages/FormBuilder/bundle.ashx?f=FormInsert.js&serverUrl=https://formafzar.com&domain=nZkAw&formId=7&style=page"></script>"""


def test_the_definition_url_is_read_from_the_forms_loader_script():
    assert definition_url(FORM_PAGE) == "https://formafzar.com/nZkAw/form/getForm/7"


def test_a_page_without_the_loader_script_is_an_extraction_error():
    with pytest.raises(ExtractionError):
        definition_url("<html><body>not found</body></html>")


class _Response:
    ok, status = True, 200

    def __init__(self, body):
        self._body = body

    async def json(self):
        return self._body


class _FormPage:
    def __init__(self, body):
        self.posts = []
        self.request = self
        self._body = body

    async def content(self):
        return FORM_PAGE

    async def post(self, url, **kwargs):
        self.posts.append(url)
        return _Response(self._body)


async def test_extraction_reads_the_definition_without_touching_the_form():
    payload = definition(field(1, 0, "page"), field(2, 1, "text", "نام"))
    page = _FormPage({"status": 1, "message": "", "data": [payload, None, 1, []]})
    extractor = FormAfzarExtractor(SimpleNamespace(settings=None), None)

    await extractor.prepare(page)
    questions = await extractor.parse_page(page)

    assert page.posts == ["https://formafzar.com/nZkAw/form/getForm/7"]
    assert [q.question_id for q in questions] == ["2"]
    assert await extractor.advance(page) is False


async def test_a_form_the_server_withholds_is_an_extraction_error():
    page = _FormPage({"status": 0, "message": "needlogin", "data": "/login"})
    extractor = FormAfzarExtractor(SimpleNamespace(settings=None), None)

    with pytest.raises(ExtractionError, match="needlogin"):
        await extractor.prepare(page)


# ===== submission, in a real browser =====

SCHEMA = FormSchema.from_list([
    {"question_id": "10", "question_text": "الف) جنسیت", "type": "RADIO",
     "options": [{"value": "آقا"}, {"value": "خانم"}]},
    {"question_id": "11", "question_text": "ب) سن", "type": "SELECT",
     "options": [{"value": "20 - 29"}, {"value": "30 - 39"}]},
    {"question_id": "12", "question_text": "منابع", "type": "CHECKBOX",
     "options": [{"value": "اینترنت"}, {"value": "دوستان"}, {"value": "تلویزیون"}]},
    {"question_id": "13", "question_text": "نظر شما", "type": "TEXT_INPUT"},
    # The same title twice: matched in order of appearance.
    {"question_id": "14", "question_text": "3.\tاز سفر راضی‌ام", "type": "RADIO",
     "options": [{"value": v} for v in LIKERT]},
    {"question_id": "15", "question_text": "3.\tاز سفر راضی‌ام", "type": "RADIO",
     "options": [{"value": v} for v in LIKERT]},
])

ANSWERS = {
    "10": "آقا", "11": "30 - 39", "12": "اینترنت | تلویزیون",
    "13": "خوب بود", "14": LIKERT[0], "15": LIKERT[2],
}


def _wrap(kind, title, inner):
    return (f'<div class="form-design-field form-field-{kind} col-full"><div class="content">'
            f'<div class="title"><span class="required"> * </span>'
            f'<span class="title-str">{title}</span></div>'
            f'<div class="wrapper">{inner}</div></div></div>')


def _boxes(kind, name, labels):
    return "".join(
        f'<div class="item"><label for="{name}_{i}"><input id="{name}_{i}" name="{name}" '
        f'type="{kind}" value="{i}"><div class="cover"><span>{text}</span></div></label></div>'
        for i, text in enumerate(labels)
    )


def _form(*, extra="", validate="true"):
    toggle = ('<label class="ravesh-toggle" for="t"><input id="t" type="checkbox">'
              '<div>آقا</div><div>خانم</div></label>')
    select = ('<select class="ravesh-dropdown"><option value="">انتخاب کنید</option>'
              '<option value="567">20 - 29</option><option value="568">30 - 39</option></select>')
    first = (_wrap("toggle", "الف) جنسیت", toggle) + _wrap("list", "ب) سن", select)
             + _wrap("checkbox", "منابع", _boxes("checkbox", "c", ("اینترنت", "دوستان", "تلویزیون")))
             + _wrap("multiline", "نظر شما", "<textarea></textarea>"))
    second = _wrap("radio", "3.\tاز سفر راضی‌ام", _boxes("radio", "r1", LIKERT))
    third = _wrap("radio", "3.\tاز سفر راضی‌ام", _boxes("radio", "r2", LIKERT))
    pages = "".join(
        f'<div class="form-design-page" data-n="{n}" style="display:{"block" if n == 0 else "none"}">'
        f"{body}</div>"
        for n, body in enumerate((first, second, third))
    )
    return f"""<html><head><meta charset="utf-8"></head><body>
<div class="ravesh-form-main-container"><div class="ravesh-form-box">{pages}{extra}</div>
<div id="foot">
  <button class="ravesh-button submit" id="go">مرحله بعد</button>
</div></div>
<script>
let page = 0;
const pages = [...document.querySelectorAll('.form-design-page')];
document.getElementById('go').onclick = () => {{
  document.querySelectorAll('.ravesh-error-tip').forEach(e => e.remove());
  if (!({validate})) {{
    pages[page].insertAdjacentHTML('beforeend', '<div class="ravesh-error-tip">این فیلد اجباری است</div>');
    return;
  }}
  if (page < pages.length - 1) {{
    pages[page].style.display = 'none'; page += 1; pages[page].style.display = 'block';
    if (page === pages.length - 1) document.getElementById('go').textContent = 'ثبت فرم';
  }} else {{
    fetch('https://formafzar.test/d/form/save/1', {{method: 'POST', body: 'x'}}).catch(() => {{}});
  }}
}};
</script></body></html>"""


@pytest.fixture
async def open_fake(monkeypatch):
    """A browser page on the fake form, with ``form/save`` answered as told."""
    monkeypatch.setattr(formafzar, "_CHANGE_TIMEOUT_MS", 3000)
    monkeypatch.setattr(formafzar, "_REPLY_TIMEOUT_S", 3.0)
    playwright = pytest.importorskip("playwright.async_api")
    async with playwright.async_playwright() as p:
        try:
            browser = await p.chromium.launch()
        except playwright.Error as exc:
            pytest.skip(f"chromium unavailable: {exc}")

        async def load(*, reply='{"status":1,"message":"","data":""}', status=200, **form):
            page = await browser.new_page()
            saves = []

            async def serve(route):
                if "/form/save/" not in route.request.url:
                    await route.fulfill(content_type="text/html; charset=utf-8", body=_form(**form))
                    return
                saves.append(route.request.url)
                if reply is None:
                    await route.abort()
                else:
                    await route.fulfill(
                        status=status, content_type="application/json", body=reply,
                        headers={"Access-Control-Allow-Origin": "*"},
                    )

            await page.route("https://formafzar.test/**", serve)
            await page.goto("https://formafzar.test/form/abc")
            submitter = FormAfzarSubmitter(SimpleNamespace(settings=None), None, SCHEMA)
            return submitter, page, saves

        yield load
        await browser.close()


async def _run(submitter, page, answers):
    await submitter.prepare(page)
    for _ in range(10):
        await submitter.fill_page(page, answers)
        if not await submitter.advance(page):
            break
    return await submitter.detect_success(page)


async def test_every_type_is_filled_and_the_servers_yes_is_success(open_fake):
    submitter, page, saves = await open_fake()

    assert await _run(submitter, page, ANSWERS) is True

    assert len(saves) == 1
    assert await page.locator("#t").is_checked()
    assert await page.locator("select").input_value() == "568"
    assert [await page.locator(f"#c_{i}").is_checked() for i in range(3)] == [True, False, True]
    assert await page.locator("textarea").input_value() == "خوب بود"
    assert await page.locator("#r1_0").is_checked()
    assert await page.locator("#r2_2").is_checked()


async def test_the_off_side_of_a_toggle_is_left_unchecked(open_fake):
    submitter, page, _ = await open_fake()

    assert await _run(submitter, page, {**ANSWERS, "10": "خانم"}) is True
    assert not await page.locator("#t").is_checked()


async def test_a_refusal_from_the_server_is_not_success(open_fake):
    submitter, page, _ = await open_fake(reply='{"status":0,"message":"x","data":[]}')

    assert await _run(submitter, page, ANSWERS) is False


@pytest.mark.parametrize(("reply", "status"), [(None, 200), ("<html>502</html>", 502)])
async def test_a_send_with_no_readable_answer_is_uncertain(open_fake, reply, status):
    submitter, page, saves = await open_fake(reply=reply, status=status)

    with pytest.raises(SubmissionUncertainError):
        await _run(submitter, page, ANSWERS)
    assert len(saves) == 1


async def test_a_page_the_form_will_not_leave_reports_its_message(open_fake):
    submitter, page, saves = await open_fake(validate="false")

    with pytest.raises(SubmissionError, match="اجباری"):
        await _run(submitter, page, ANSWERS)
    assert saves == []


@pytest.mark.parametrize(
    "answers",
    [{**ANSWERS, "11": "90 سال"}, {k: v for k, v in ANSWERS.items() if k != "10"}],
    ids=["unknown-option", "toggle-without-answer"],
)
async def test_nothing_is_sent_when_an_answer_cannot_be_applied(open_fake, answers):
    submitter, page, saves = await open_fake()

    with pytest.raises(SubmissionError):
        await _run(submitter, page, answers)
    assert saves == []


async def test_a_captcha_stops_the_submission_before_filling(open_fake):
    submitter, page, _ = await open_fake(extra='<div class="form-captcha"><input></div>')

    with pytest.raises(SubmissionError, match="captcha"):
        await submitter.prepare(page)
