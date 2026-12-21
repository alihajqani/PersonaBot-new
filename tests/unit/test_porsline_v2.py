"""Tests for the grouped-renderer Porsline provider.

The parts worth pinning are the ones that ran wrong against the live form and
would fail silently if they regressed: flattening a matrix into addressable
rows, and refusing to guess at a column label.
"""

from __future__ import annotations

import pytest

from personabot.domain.models import QuestionType
from personabot.errors import ExtractionError
from personabot.providers import porsline_v2
from personabot.providers.porsline_v2 import (
    PorslineV2Submitter,
    api_url_for,
    matrix_row_id,
    questions_from_definition,
    split_matrix_row_id,
    strip_html,
)


def definition(*questions):
    return {"survey": {"id": 1, "name": "t", "questions": list(questions)}}


def matrix(qid, title, rows, columns):
    return {
        "id": qid,
        "type": 14,
        "title": title,
        "rows": [
            {
                "id": qid + 1 + index,
                "title": row,
                "choices": [{"name": name} for name in columns],
            }
            for index, row in enumerate(rows)
        ],
    }


# ===== url =====

def test_api_url_is_derived_from_the_public_form_url():
    assert (
        api_url_for("https://survey.porsline.ir/s/Ub25MG8N")
        == "https://survey.porsline.ir/api/surveys/Ub25MG8N/responders/"
    )


def test_a_url_without_a_scheme_is_rejected_with_the_fix_named():
    # BASE_FORM_URL without https:// reaches Playwright as an invalid URL and
    # fails deep inside the navigation stack; catching it here says why.
    with pytest.raises(ExtractionError, match="https://"):
        api_url_for("survey.porsline.ir/s/Ub25MG8N")


def test_a_url_that_is_not_a_form_link_is_rejected():
    with pytest.raises(ExtractionError, match="slug"):
        api_url_for("https://survey.porsline.ir/dashboard")


# ===== row ids =====

def test_row_ids_round_trip():
    assert matrix_row_id("53944059", 7) == "53944059#07"
    assert split_matrix_row_id("53944059#07") == ("53944059", 7)


def test_a_plain_question_id_is_not_mistaken_for_a_matrix_row():
    assert split_matrix_row_id("53941844") is None


# ===== flattening =====

def test_each_matrix_row_becomes_its_own_question():
    schema = questions_from_definition(
        definition(matrix(100, "شدت رابطه", ["الف", "ب", "ج"], ["0", "1", "2", "3"]))
    )
    assert [q.question_id for q in schema] == ["100#00", "100#01", "100#02"]
    assert all(q.type is QuestionType.RADIO for q in schema)
    assert schema[0].option_values == ("0", "1", "2", "3")


def test_a_matrix_row_carries_the_matrix_stem():
    # Rows like «فراوانی» / «شدت ناراحتی» mean nothing alone: 18 situations
    # each asked both, and the model saw 36 bare row labels (mI2fENmh).
    schema = questions_from_definition(
        definition(matrix(100, "<p>شدت رابطه</p>", ["الف", "ب"], ["0", "1"]))
    )
    assert [q.question_text for q in schema] == ["شدت رابطه — الف", "شدت رابطه — ب"]


def test_a_matrix_without_a_stem_keeps_the_bare_row_title():
    schema = questions_from_definition(definition(matrix(100, "", ["الف"], ["0", "1"])))
    assert [q.question_text for q in schema] == ["الف"]


def test_welcome_and_group_pages_are_left_out():
    # They own a question id but ask nothing. Admitting them would send them to
    # the LLM and count them against the completeness gate.
    schema = questions_from_definition(
        definition(
            {"id": 1, "type": 1, "title": "<p>با سلام</p>"},
            {"id": 2, "type": 8, "title": "اطلاعات اولیه:"},
            {"id": 3, "type": 2, "title": "نام سازمان", "answer_required": True},
        )
    )
    assert [q.question_id for q in schema] == ["3"]


def test_an_audio_question_is_typed_as_voice_not_text():
    # The distinction is what keeps the submitter from trying to type into a
    # recorder, and what the transcript export selects on.
    schema = questions_from_definition(
        definition({"id": 9, "type": 12, "title": "در یک پیام صوتی توضیح دهید"})
    )
    assert schema[0].type is QuestionType.VOICE


def test_a_choice_question_keeps_its_options():
    schema = questions_from_definition(
        definition({
            "id": 5, "type": 3, "title": "نوع سازمان",
            "choices": [{"name": "دولتی"}, {"name": "مردم نهاد"}],
        })
    )
    assert schema[0].option_values == ("دولتی", "مردم نهاد")


def test_a_multiple_select_question_is_a_checkbox():
    # mI2fENmh: a required «multiple choice» item was read as RADIO, the
    # submitter saw no radios on its page and sent the form without it.
    schema = questions_from_definition(
        definition({
            "id": 7, "type": 3, "title": "دوره‌ها", "allow_multiple_select": True,
            "choices": [{"name": "کارگاه"}, {"name": "واحد دانشگاهی"}, {"name": "خیر"}],
        })
    )
    assert schema[0].type is QuestionType.CHECKBOX
    assert schema[0].option_values == ("کارگاه", "واحد دانشگاهی", "خیر")


def test_a_choice_question_with_no_options_is_an_error_not_a_blank():
    with pytest.raises(ExtractionError, match="no options"):
        questions_from_definition(
            definition({"id": 5, "type": 3, "title": "نوع سازمان", "choices": []})
        )


def test_an_empty_payload_is_an_error():
    with pytest.raises(ExtractionError, match="no questions"):
        questions_from_definition({"survey": {"questions": []}})


def test_titles_arrive_as_html_and_are_flattened():
    assert strip_html("<p>سطر<br/>دوم</p>&nbsp;") == "سطر دوم"


# ===== column matching =====

@pytest.mark.parametrize("answer,expected", [
    ("0", 0),
    ("3", 3),
    ("۳", 3),          # Persian digits fold to ASCII before comparison
    ("1+/2+", None),   # not a column of this scale
    ("متوسط", None),   # a label the model invented
])
def test_a_matrix_answer_only_matches_an_exact_column(answer, expected):
    # Deliberately strict. Matrix columns are one or two characters, so fuzzy
    # matching would happily snap "1" onto "0" — silently recording the wrong
    # score in a cell nobody will re-read. An unmatched answer is reported.
    assert PorslineV2Submitter._column_index(answer, ["0", "1", "2", "3"]) is expected


def test_the_signed_stance_columns_match_exactly():
    columns = ["4-/3-", "2-/1-", "0", "1+/2+", "3+/4+"]
    assert PorslineV2Submitter._column_index("3+/4+", columns) == 4
    assert PorslineV2Submitter._column_index("0", columns) == 2


@pytest.fixture
async def dom():
    """Serve a snippet of Porsline markup from a real browser page."""
    playwright = pytest.importorskip("playwright.async_api")

    async with playwright.async_playwright() as p:
        try:
            browser = await p.chromium.launch()
        except playwright.Error as exc:  # browsers not installed
            pytest.skip(f"chromium unavailable: {exc}")
        page = await browser.new_page()

        async def load(html: str):
            await page.set_content(f"<body>{html}</body>")
            return page

        yield load
        await browser.close()


@pytest.mark.asyncio
async def test_a_relabelled_start_button_is_found_and_clicked(dom):
    """The welcome button reads the author's `enter_text`, not «شروع» (N9IuRpjz)."""
    welcome = (
        '<div class="welcome_welcome_page__j2UPr ">'
        '<div class="welcome_welcome_button_wrapper__A_M2a welcome_bordered__iXb3F">'
        '<button type="button"><span>بزن بریم</span></button></div></div>'
    )
    question = '<div><label for="question-9">سؤال</label><input type="text"></div>'
    page = await dom(f'<div id="app">{welcome}</div>')
    await page.evaluate(
        "(html) => { document.querySelector('button').onclick = () => {"
        " document.getElementById('app').innerHTML = html; }; }",
        question,
    )

    assert await porsline_v2._click_start(page)


_CHECKBOX_PAGE = """
<div><label for="question-7">دوره‌ها</label>
  <div role="checkbox" aria-checked="false"><span class="choice_label_x">کارگاه</span></div>
  <div role="checkbox" aria-checked="false"><span class="choice_label_x">واحد دانشگاهی</span></div>
  <div role="checkbox" aria-checked="true"><span class="choice_label_x">خیر</span></div>
</div>
<script>
  document.querySelectorAll('[role=checkbox]').forEach((box) => box.addEventListener('click',
    () => box.setAttribute('aria-checked', box.getAttribute('aria-checked') === 'true' ? 'false' : 'true')));
</script>
"""


@pytest.mark.asyncio
async def test_checkbox_choices_are_read_as_a_multi_choice(dom):
    page = await dom(_CHECKBOX_PAGE)
    state = await porsline_v2._read_state(page)
    (entry,) = state["questions"]
    assert entry["kind"] == "choice" and entry["multi"] is True
    assert entry["options"] == ["کارگاه", "واحد دانشگاهی", "خیر"]


@pytest.mark.asyncio
async def test_a_checkbox_answer_ticks_each_named_choice_once(dom):
    page = await dom(_CHECKBOX_PAGE)
    submitter = object.__new__(PorslineV2Submitter)
    submitter.name = "t"
    # «خیر» is already ticked: clicking it again would clear it.
    filled = await submitter.fill_page(page, {"7": "کارگاه | خیر"})
    assert filled == 1
    checked = await page.eval_on_selector_all(
        "[role=checkbox]", "(els) => els.map((e) => e.getAttribute('aria-checked'))"
    )
    assert checked == ["true", "false", "true"]


# mI2fENmh: the last statement page («… سپاسگزاریم») sits above the send button.
# The text matched a success selector, `_finish` returned before clicking, and
# 20 forms were logged «submitted» while Porsline received none.
_LAST_PAGE = """
<div id="app">
  <div><label for="question-61">از وقت ارزشمندی که اختصاص دادید سپاسگزاریم.</label></div>
  <button class="shared_send_button__x">ارسال</button>
</div>
<script>
  document.querySelector('button').addEventListener('click', () => {
    window.sendClicks = (window.sendClicks || 0) + 1;
    document.getElementById('app').innerHTML = '<p>پاسخ شما ثبت شد</p>';
  });
</script>
"""


def _submitter():
    submitter = object.__new__(PorslineV2Submitter)
    submitter.name = "t"
    return submitter


@pytest.mark.asyncio
async def test_thanks_text_above_an_unclicked_send_button_is_not_success(dom):
    page = await dom(_LAST_PAGE)
    assert await _submitter().detect_success(page) is False


@pytest.mark.asyncio
async def test_finish_clicks_send_even_when_thanks_text_is_showing(dom):
    page = await dom(_LAST_PAGE)
    submitter = _submitter()
    await submitter._finish(page)
    assert await page.evaluate("window.sendClicks") == 1
    assert await submitter.detect_success(page) is True


def test_an_unsupported_type_is_recorded_unknown_not_dropped():
    """Dropping it removed the question from the schema: no answer was
    generated, validation had nothing to flag, and the live form was
    submitted with the question blank. UNKNOWN forces the spec to bind
    it or skip it explicitly."""
    schema = questions_from_definition(
        definition({"id": 11, "type": 99, "title": "سؤال ناشناخته"})
    )

    assert [q.question_id for q in schema] == ["11"]
    assert schema[0].type is QuestionType.UNKNOWN


class _FakeCell:
    def __init__(self, page: "_FakeChoicePage", index: int = 0) -> None:
        self.page, self.index = page, index

    @property
    def first(self) -> "_FakeCell":
        return self

    async def dispatch_event(self, _event: str, **_kwargs) -> None:
        self.page.clicks += 1
        self.page.indexes.append(self.index)
        if self.page.clicks > self.page.drop_first:
            self.page.state["questions"][0]["answered"] = True


class _FakeChoicePage:
    """Tagger state plus a radio whose first `drop_first` clicks are dropped."""

    def __init__(self, drop_first: int = 0, options: list[str] | None = None) -> None:
        self.drop_first = drop_first
        self.clicks = 0
        self.indexes: list[int] = []
        options = options or ["الف", "ب"]
        self.state = {
            "signature": "7",
            "questions": [{
                "id": "7", "kind": "choice", "options": options,
                "multi": False, "checked": [False] * len(options), "answered": False,
            }],
            "hasStart": False, "hasSend": False, "hasConfirm": False,
            "nextEnabled": True,
        }

    async def evaluate(self, _script, *_args):
        return self.state

    async def wait_for_timeout(self, _ms) -> None:
        return None

    def locator(self, selector: str) -> _FakeCell:
        import re

        match = re.search(r'\[data-pb-i="(\d+)"\]', selector)
        return _FakeCell(self, int(match.group(1)) if match else 0)


@pytest.mark.asyncio
async def test_a_dropped_choice_click_is_clicked_again():
    """`dispatch_event` returning without error never proved the radio
    registered; «بعدی» then paged past it and the required question was
    sent blank."""
    page = _FakeChoicePage(drop_first=1)

    filled = await _submitter().fill_page(page, {"7": "ب"})

    assert filled == 1
    assert page.clicks == 2


@pytest.mark.asyncio
async def test_an_unregistered_choice_click_is_not_counted_as_filled():
    page = _FakeChoicePage(drop_first=10)

    filled = await _submitter().fill_page(page, {"7": "ب"})

    assert filled == 0
    assert page.clicks == 2


@pytest.mark.asyncio
async def test_a_numeric_rating_answer_clicks_its_digit_option():
    """The digital_empathy_marital_fa regression: options «۱»..«۷» reached the
    matcher as '' (the tagger stripped the digit), so all 18 rating items were
    submitted blank on every run."""
    page = _FakeChoicePage(options=["۱", "۲", "۳", "۴", "۵", "۶", "۷"])

    filled = await _submitter().fill_page(page, {"7": "۵"})

    assert filled == 1
    assert page.indexes == [4]


def test_match_choice_index_tiers() -> None:
    match = PorslineV2Submitter._match_choice_index
    # Purely numeric and band labels match exactly, digits intact.
    assert match("5", ["1", "2", "3", "4", "5", "6", "7"]) == 4
    assert match("18 تا 23", ["18 تا 23", "24 تا 29"]) == 0
    # A rendered choice number on either side is stripped for one tier.
    assert match("موافقم", ["1 موافقم", "2 مخالفم"]) == 0
    assert match("موافقم", ["1. موافقم", "2. مخالفم"]) == 0
    assert match("1 موافقم", ["موافقم", "مخالفم"]) == 0
    # Nothing plausible: no match rather than a guess.
    assert match("تلویزیون", ["الف", "ب"]) is None


def _radio_page(qid: str, labels: list[str]) -> str:
    choices = "".join(
        f'<div role="radio" aria-checked="false">'
        f'<span class="choice_label_x">{label}</span></div>'
        for label in labels
    )
    return f'<div><label for="question-{qid}">سؤال</label>{choices}</div>'


@pytest.mark.asyncio
async def test_tagger_keeps_numeric_and_band_labels_intact(dom):
    """Stripping every leading digit turned «۵» into '' and «۱۸ تا ۲۳» into
    «تا ۲۳»: the first could never match, the second only below the fuzzy bar."""
    page = await dom(_radio_page("8", ["۱", "۲", "۳", "۴", "۵", "۶", "۷"]))
    (entry,) = (await porsline_v2._read_state(page))["questions"]
    assert entry["options"] == ["۱", "۲", "۳", "۴", "۵", "۶", "۷"]

    page = await dom(_radio_page("9", ["۱۸ تا ۲۳", "۲۴ تا ۲۹", "بالای ۵۰ سال"]))
    (entry,) = (await porsline_v2._read_state(page))["questions"]
    assert entry["options"] == ["۱۸ تا ۲۳", "۲۴ تا ۲۹", "بالای ۵۰ سال"]


@pytest.mark.asyncio
async def test_tagger_still_strips_a_real_choice_number(dom):
    page = await dom(_radio_page("10", ["۱. موافقم", "۲. مخالفم"]))
    (entry,) = (await porsline_v2._read_state(page))["questions"]
    assert entry["options"] == ["موافقم", "مخالفم"]

    page = await dom(_radio_page("11", ["1 موافقم", "2 مخالفم"]))
    (entry,) = (await porsline_v2._read_state(page))["questions"]
    assert entry["options"] == ["موافقم", "مخالفم"]


class _PagingRadio:
    def __init__(self, page: "_PagingPage") -> None:
        self.page = page

    @property
    def first(self) -> "_PagingRadio":
        return self

    async def dispatch_event(self, _event: str, **_kwargs) -> None:
        self.page.answered = True
        if self.page.auto_advance:
            self.page._turn()


class _PagingButton:
    def __init__(self, page: "_PagingPage") -> None:
        self.page = page

    @property
    def first(self) -> "_PagingButton":
        return self

    async def click(self, **_kwargs) -> None:
        self.page.next_clicks += 1
        if self.page.button_turns:
            self.page._turn()


class _PagingPage:
    """One-question pages in tagger-state shape, question ids 7, 8, 9, …

    With `auto_advance` a selection turns the page unaided — the setting
    digital_empathy_marital_fa runs with, where the extra «بعدی» click used
    to skip the question the form had just shown, leaving every other
    question blank. `flip_after_evaluates` turns the page late, after the
    change-wait has already given up.
    """

    def __init__(
        self,
        *,
        auto_advance: bool = False,
        button_turns: bool = True,
        flip_after_evaluates: int | None = None,
    ) -> None:
        self.auto_advance = auto_advance
        self.button_turns = button_turns
        self.flip_after_evaluates = flip_after_evaluates
        self.evaluates = 0
        self.next_clicks = 0
        self._flipped = False
        self.qid = "7"
        self.answered = False

    def _turn(self) -> None:
        self.qid = str(int(self.qid) + 1)
        self.answered = False

    def _state(self) -> dict:
        return {
            "signature": self.qid,
            "questions": [{
                "id": self.qid, "kind": "choice", "options": ["الف", "ب"],
                "multi": False, "checked": [False, False],
                "answered": self.answered,
            }],
            "hasStart": False, "hasSend": False, "hasConfirm": False,
            "nextEnabled": True,
        }

    async def evaluate(self, _script, *_args):
        self.evaluates += 1
        if (
            self.flip_after_evaluates is not None
            and not self._flipped
            and self.evaluates > self.flip_after_evaluates
        ):
            self._flipped = True
            self._turn()
        return self._state()

    async def wait_for_timeout(self, _ms) -> None:
        return None

    def locator(self, selector: str):
        if "data-pb-i" in selector:
            return _PagingRadio(self)
        return _PagingButton(self)


@pytest.mark.asyncio
async def test_an_auto_advancing_form_is_not_paged_past_its_next_question():
    page = _PagingPage(auto_advance=True)
    submitter = _submitter()

    assert await submitter.fill_page(page, {"7": "ب", "8": "الف"}) == 1
    assert await submitter.advance(page) is True
    # No «بعدی» click: it would land on question 8, the page the form has
    # just turned to, and skip it unanswered.
    assert page.next_clicks == 0
    # The walk carries on by filling the page already showing.
    assert await submitter.fill_page(page, {"8": "الف"}) == 1
    assert await submitter.advance(page) is True
    assert page.next_clicks == 0


@pytest.mark.asyncio
async def test_a_page_that_stays_put_is_still_paged_with_next():
    page = _PagingPage()
    submitter = _submitter()

    assert await submitter.fill_page(page, {"7": "ب"}) == 1
    assert await submitter.advance(page) is True
    assert page.next_clicks == 1


@pytest.mark.asyncio
async def test_a_late_page_turn_is_not_clicked_over():
    """A «بعدی» click whose turn outlives the change-wait must not be
    repeated on the page it landed on. 40 polls is
    `_CHANGE_TIMEOUT_MS // _POLL_MS`; the turn lands on the 41st read,
    which is the retry guard's."""
    page = _PagingPage(button_turns=False, flip_after_evaluates=40)

    moved = await _submitter()._click_and_settle(page, "next", "7")

    assert moved is True
    assert page.next_clicks == 1


@pytest.mark.asyncio
async def test_the_fill_probe_waits_for_the_question_set_to_settle():
    """Probing mid-turn tags a mix of the old and new pages; clicks against
    that transient DOM are lost while still looking registered, and the
    loss surfaces only at the platform's review screen (۹۸٪ answered).
    The probe now reads until two consecutive signatures agree."""
    page = _PagingPage(flip_after_evaluates=1)

    state = await porsline_v2._read_state_settled(page)

    assert state["signature"] == "8"
    # Read 1 (old page), read 2 (turned), read 3 (agrees with 2).
    assert page.evaluates == 3
