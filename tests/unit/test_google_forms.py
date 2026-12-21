"""The Google Forms provider, bound to the real DOM contract.

Regression tests for the two silent defects behind a run where every submission
either stalled or dropped answers:

* Option lookup built its selector with ``repr``, which escapes format
  characters. Any option containing a ZWNJ — «خانه‌دار», «شاغل تمام‌وقت», most
  compound Persian words — produced a selector holding the literal six
  characters ``\\u200c`` and matched nothing, so the question stayed empty and
  the form rejected the page.
* The answer-verification pass keys off entry ids parsed out of
  ``data-params``. The JS copy of that regex must agree with the Python one, or
  every question reads as unanswered.
"""

from __future__ import annotations

import re
from types import SimpleNamespace

import pytest

from personabot.domain.models import QuestionType
from personabot.providers.google_forms import (
    _ANSWERED_JS,
    _CHECKBOX,
    _ENTRY_ID,
    _HAS_LAYOUT_JS,
    _ITEM,
    _RADIO,
    GoogleFormsExtractor,
    GoogleFormsSubmitter,
    _choice_by_value,
    _choice_label,
    _entry_id,
    _find_choice,
    _radio_by_value,
)

ZWNJ = "‌"


def test_radio_selector_keeps_zwnj_literal() -> None:
    selector = _radio_by_value(f"خانه{ZWNJ}دار")

    assert ZWNJ in selector
    assert "u200c" not in selector
    assert selector == f'div[role=\'radio\'][data-value="خانه{ZWNJ}دار"]'


def test_radio_selector_escapes_quotes_and_backslashes() -> None:
    selector = _radio_by_value('a "b" \\c')

    assert selector == 'div[role=\'radio\'][data-value="a \\"b\\" \\\\c"]'


def test_entry_id_reads_the_first_id_in_data_params() -> None:
    assert _entry_id(',[[111690692,null,0]],"i6"') == "entry.111690692"
    assert _entry_id("nothing here") is None
    assert _entry_id(None) is None


def test_checkbox_selector_keeps_zwnj_literal() -> None:
    selector = _choice_by_value(_CHECKBOX, f"خانه{ZWNJ}دار")

    assert ZWNJ in selector
    assert "u200c" not in selector
    assert selector == f'div[role=\'checkbox\'][data-value="خانه{ZWNJ}دار"]'


class FakeControl:
    """One radio/checkbox div: attributes in, clicks recorded on the page."""

    def __init__(self, page: "FakePage", attrs: dict[str, str], text: str = "") -> None:
        self.page, self.attrs, self.text = page, attrs, text

    async def get_attribute(self, name: str) -> str | None:
        return self.attrs.get(name)

    async def inner_text(self) -> str:
        return self.text

    async def count(self) -> int:
        return 1

    async def click(self, **_kwargs) -> None:
        self.attrs["aria-checked"] = "true"
        self.page.clicked.append(self)

    async def evaluate(self, _script, *args) -> None:
        await self.click()


class FakeControls:
    """A locator over a fixed list of controls, optionally filtered by data-value."""

    def __init__(self, page: "FakePage", selector: str) -> None:
        self.page, self.selector = page, selector
        match = re.search(r'\[data-value="((?:\\.|[^"\\])*)"\]', selector)
        self._wanted = (
            match.group(1).replace('\\"', '"').replace("\\\\", "\\") if match else None
        )

    def _controls(self) -> list[FakeControl]:
        if self.selector == _CHECKBOX:
            controls = self.page.checkboxes
        elif self.selector == _RADIO:
            controls = self.page.radios
        else:
            controls = []
        if self._wanted is not None:
            controls = [c for c in controls if c.attrs.get("data-value") == self._wanted]
        return controls

    async def count(self) -> int:
        return len(self._controls())

    async def all(self) -> list[FakeControl]:
        return self._controls()

    @property
    def first(self) -> FakeControl:
        controls = self._controls()
        if controls:
            return controls[0]
        return _MissingControl()


class _MissingControl:
    async def count(self) -> int:
        return 0

    async def get_attribute(self, _name: str) -> None:
        return None

    async def inner_text(self) -> str:
        return ""

    async def click(self, **_kwargs) -> None:
        raise AssertionError("clicked a control that does not exist")


class FakeBlock:
    def __init__(self, page: "FakePage") -> None:
        self.page = page

    def locator(self, selector: str):
        page = self.page
        if selector == "div[data-params]":
            return SimpleNamespace(
                first=SimpleNamespace(
                    count=lambda: _count(1),
                    get_attribute=lambda _name: _value(page.data_params),
                )
            )
        if selector == "div[role='heading']":
            return SimpleNamespace(
                first=SimpleNamespace(count=lambda: _count(0), inner_text=lambda: _value(""))
            )
        return FakeControls(page, selector)


async def _count(n: int) -> int:
    return n


async def _value(v: str) -> str:
    return v


class FakePage:
    def __init__(self, checkboxes=(), radios=()) -> None:
        self.checkboxes = list(checkboxes)
        self.radios = list(radios)
        self.clicked: list[FakeControl] = []
        self.data_params = ',[[111690692,null,0]],"i6"'

    def locator(self, selector: str):
        if selector == _ITEM:
            return SimpleNamespace(all=lambda: _all([FakeBlock(self)]))
        return FakeControls(self, selector)

    async def wait_for_function(self, *_args, **_kwargs) -> None:
        return None

    async def evaluate(self, script, *_args):
        if script is _HAS_LAYOUT_JS:
            return True
        if script is _ANSWERED_JS:
            answered = any(c.attrs.get("aria-checked") == "true" for c in self.checkboxes)
            return {"entry.111690692": answered}
        return None


async def _all(items):
    return items


@pytest.mark.asyncio
async def test_choice_label_reads_data_value_then_aria_label_then_text() -> None:
    page = FakePage()
    by_value = FakeControl(page, {"data-value": "الف"})
    by_aria = FakeControl(page, {"aria-label": "ب"}, text="متن دیگر")
    by_text = FakeControl(page, {}, text="ج")

    assert await _choice_label(by_value) == "الف"
    assert await _choice_label(by_aria) == "ب"
    assert await _choice_label(by_text) == "ج"


@pytest.mark.asyncio
async def test_checkbox_question_is_extracted_as_checkbox() -> None:
    """A checkbox item has no radios; read radio-only it became UNKNOWN with
    no options, so no answer was ever generated and the question went blank."""
    page = FakePage(checkboxes=[
        FakeControl(None, {"data-value": "اینترنت"}),
        FakeControl(None, {"data-value": "پزشک"}),
    ])
    extractor = GoogleFormsExtractor(SimpleNamespace(settings=SimpleNamespace()), None)

    (question,) = await extractor.parse_page(page)

    assert question.question_id == "entry.111690692"
    assert question.type is QuestionType.CHECKBOX
    assert question.option_values == ("اینترنت", "پزشک")


@pytest.mark.asyncio
async def test_fill_page_ticks_each_part_of_a_checkbox_answer() -> None:
    page = FakePage(checkboxes=[
        FakeControl(None, {"data-value": label}) for label in ["اینترنت", "پزشک", "خانواده"]
    ])
    for control in page.checkboxes:
        control.page = page
    submitter = GoogleFormsSubmitter(SimpleNamespace(settings=SimpleNamespace()), None)

    filled = await submitter.fill_page(page, {"entry.111690692": "پزشک | اینترنت"})

    assert filled == 1
    ticked = [c.attrs["data-value"] for c in page.clicked]
    assert ticked == ["پزشک", "اینترنت"]


@pytest.mark.asyncio
async def test_find_choice_matches_an_arabic_spelling() -> None:
    page = FakePage(checkboxes=[FakeControl(None, {"aria-label": "همیشه"})])
    page.checkboxes[0].page = page

    found = await _find_choice(FakeBlock(page), f"هم{'ي'}شه", _CHECKBOX)

    assert found is page.checkboxes[0]


def test_browser_entry_id_regex_matches_the_python_one() -> None:
    """The two copies drift apart silently; this catches it."""
    javascript = re.search(r"/(.+?)/\.exec", _ANSWERED_JS)
    assert javascript is not None, "entry-id regex not found in the injected script"

    assert javascript.group(1) == _ENTRY_ID.pattern
    match = re.compile(javascript.group(1)).search(',[[111690692,null,0]],"i6"')
    assert match is not None and match.group(1) == "111690692"
