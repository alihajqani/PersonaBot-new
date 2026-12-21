"""DigiSurvey submitter filling, against the provider's own ``_parse`` shapes.

The regression pinned here: a CHECKBOX answer joins its choices with
" | ", and the submitter filtered the labels by that whole string, matched
nothing, and moved on without a word — so every multiple-choice question
was sent blank. A radio answer matching no label did the same silently.
"""

from __future__ import annotations

import re

import pytest

from personabot.providers.digisurvey import DigiSurveySubmitter


def _question_html(qid: str, kind: str, labels: list[str], title: str = "سؤال") -> str:
    if kind == "text":
        return (
            f'<div class="question" data-id="{qid}"><h3>{title}</h3>'
            '<input type="text"></div>'
        )
    inputs = "".join(
        f'<input type="{kind}" value="{label}"><label>{label}</label>' for label in labels
    )
    return f'<div class="question" data-id="{qid}"><h3>{title}</h3>{inputs}</div>'


class _FakeTarget:
    def __init__(self, page: "FakePage", qid: str, label: str | None) -> None:
        self.page, self.qid, self.label = page, qid, label

    async def count(self) -> int:
        return 1 if self.label is not None else 0

    async def click(self, **_kwargs) -> None:
        self.page.clicked.append((self.qid, self.label))


class _FakeLabels:
    def __init__(self, page: "FakePage", qid: str) -> None:
        self.page, self.qid = page, qid

    async def count(self) -> int:
        return len(self.page.labels.get(self.qid, []))

    def filter(self, has_text) -> "_FakeLabels":
        self._pattern = has_text
        return self

    @property
    def first(self) -> _FakeTarget:
        pattern = getattr(self, "_pattern", None)
        for label in self.page.labels.get(self.qid, []):
            if pattern is None or pattern.search(label):
                return _FakeTarget(self.page, self.qid, label)
        return _FakeTarget(self.page, self.qid, None)


class _FakeField:
    def __init__(self, page: "FakePage", qid: str) -> None:
        self.page, self.qid = page, qid

    @property
    def first(self) -> "_FakeField":
        return self

    async def count(self) -> int:
        return 1 if self.qid in self.page.text_questions else 0

    async def fill(self, value: str, **_kwargs) -> None:
        self.page.filled.append((self.qid, value))


class _FakeScope:
    def __init__(self, page: "FakePage", qid: str) -> None:
        self.page, self.qid = page, qid

    def locator(self, selector: str):
        if selector == "label":
            return _FakeLabels(self.page, self.qid)
        return _FakeField(self.page, self.qid)

    @property
    def first(self) -> "_FakeField":
        return _FakeField(self.page, self.qid)


class FakePage:
    def __init__(self, html: str, labels: dict[str, list[str]],
                 text_questions: set[str] | None = None) -> None:
        self._html = html
        self.labels = labels
        self.text_questions = text_questions or set()
        self.clicked: list[tuple[str, str | None]] = []
        self.filled: list[tuple[str, str]] = []

    async def content(self) -> str:
        return self._html

    def locator(self, selector: str) -> _FakeScope:
        match = re.search(r"data-id='([^']*)'", selector)
        return _FakeScope(self, match.group(1) if match else "")


SOURCES = ["اینترنت", "پزشک", "خانواده و دوستان"]


@pytest.fixture
def submitter() -> DigiSurveySubmitter:
    from types import SimpleNamespace

    return DigiSurveySubmitter(SimpleNamespace(settings=None), None)


class TestFillPage:
    @pytest.mark.asyncio
    async def test_a_checkbox_answer_ticks_every_part(self, submitter):
        html = _question_html("q1", "checkbox", SOURCES, "منابع اطلاعات")
        page = FakePage(html, {"q1": SOURCES})

        filled = await submitter.fill_page(page, {"q1": "پزشک | اینترنت"})

        assert filled == 1
        assert page.clicked == [("q1", "پزشک"), ("q1", "اینترنت")]

    @pytest.mark.asyncio
    async def test_a_radio_answer_clicks_its_label(self, submitter):
        html = _question_html("q2", "radio", ["زن", "مرد"], "جنسیت")
        page = FakePage(html, {"q2": ["زن", "مرد"]})

        filled = await submitter.fill_page(page, {"q2": "مرد"})

        assert filled == 1
        assert page.clicked == [("q2", "مرد")]

    @pytest.mark.asyncio
    async def test_an_unmatched_radio_answer_clicks_nothing(self, submitter):
        html = _question_html("q2", "radio", ["زن", "مرد"], "جنسیت")
        page = FakePage(html, {"q2": ["زن", "مرد"]})

        filled = await submitter.fill_page(page, {"q2": "آلاسکا"})

        assert filled == 0
        assert page.clicked == []

    @pytest.mark.asyncio
    async def test_a_missing_answer_is_not_filled_from_the_next_question(self, submitter):
        html = (
            _question_html("q1", "checkbox", SOURCES, "منابع اطلاعات")
            + _question_html("q2", "radio", ["زن", "مرد"], "جنسیت")
        )
        page = FakePage(html, {"q1": SOURCES, "q2": ["زن", "مرد"]})

        filled = await submitter.fill_page(page, {"q2": "زن"})

        assert filled == 1
        assert page.clicked == [("q2", "زن")]

    @pytest.mark.asyncio
    async def test_a_text_answer_is_typed(self, submitter):
        html = _question_html("q3", "text", [], "سن")
        page = FakePage(html, {}, text_questions={"q3"})

        filled = await submitter.fill_page(page, {"q3": "42"})

        assert filled == 1
        assert page.filled == [("q3", "42")]
