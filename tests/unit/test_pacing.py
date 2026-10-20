"""Human pacing: a submission that takes as long as a person would.

A client asked that every response take 10-13 minutes with a random pause on
each question, and that concurrent sessions open 1-2 minutes apart rather than
in the same second. See docs/specs/2026-10-20-human-pacing-design.md.
"""

from __future__ import annotations

import asyncio
import random
import statistics
import time
from contextlib import asynccontextmanager
from types import SimpleNamespace

import pytest
from pydantic import ValidationError

from personabot.providers.base import FormSubmitter
from personabot.providers.pacing import FormTimer, StartGate
from personabot.settings import Settings
from personabot.survey.spec import FormSpec


class Clock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now


def walk(timer: FormTimer, clock: Clock, pages: list[int], page_cost: float = 1.0) -> list[float]:
    """Fill `pages` (answers per page), letting each page load and each pause pass."""
    delays = []
    for filled in pages:
        clock.now += page_cost
        delay = timer.delay_for(filled)
        delays.append(delay)
        clock.now += delay
    return delays


class TestFormTimer:
    def test_the_whole_form_takes_about_the_drawn_duration(self):
        clock = Clock()
        timer = FormTimer(660.0, answers=79, rng=random.Random(7), clock=clock)

        walk(timer, clock, [1] * 79)

        assert 645.0 <= clock.now <= 660.0

    def test_each_question_gets_its_own_random_pause(self):
        clock = Clock()
        timer = FormTimer(660.0, answers=79, rng=random.Random(7), clock=clock)

        delays = walk(timer, clock, [1] * 79)

        assert all(delay > 0 for delay in delays)
        assert statistics.pstdev(delays) > 1.0, "equal pauses look like a script"

    def test_a_page_with_several_answers_waits_longer(self):
        clock = Clock()
        timer = FormTimer(600.0, answers=60, rng=random.Random(3), clock=clock)

        delays = walk(timer, clock, [10] * 6)

        assert min(delays) > 40.0
        assert 590.0 <= clock.now <= 600.0

    def test_a_statement_page_gets_a_short_reading_pause(self):
        clock = Clock()
        timer = FormTimer(600.0, answers=10, rng=random.Random(1), clock=clock)

        assert 2.0 <= timer.delay_for(0) <= 6.0

    def test_no_pause_once_the_budget_is_spent(self):
        clock = Clock()
        timer = FormTimer(60.0, answers=10, rng=random.Random(1), clock=clock)
        clock.now = 61.0

        assert timer.delay_for(1) == 0.0
        assert timer.delay_for(0) == 0.0

    def test_a_pause_never_overshoots_the_budget(self):
        clock = Clock()
        timer = FormTimer(30.0, answers=1, rng=random.Random(1), clock=clock)
        clock.now = 25.0

        assert timer.delay_for(5) <= 5.0


class TestStartGate:
    @staticmethod
    def gate(clock: Clock, gap=(60.0, 120.0)) -> StartGate:
        async def sleep(seconds: float) -> None:
            clock.now += seconds

        return StartGate(gap, rng=random.Random(5), clock=clock, sleep=sleep)

    @pytest.mark.asyncio
    async def test_the_first_session_opens_at_once(self):
        clock = Clock()
        await self.gate(clock).wait_turn()
        assert clock.now == 0.0

    @pytest.mark.asyncio
    async def test_concurrent_sessions_open_a_random_gap_apart(self):
        clock = Clock()
        gate = self.gate(clock)
        opened: list[float] = []

        async def session() -> None:
            await gate.wait_turn()
            opened.append(clock.now)

        await asyncio.gather(*(session() for _ in range(5)))

        gaps = [b - a for a, b in zip(opened, opened[1:])]
        assert len(gaps) == 4
        assert all(60.0 <= gap <= 120.0 for gap in gaps)
        assert len(set(gaps)) > 1, "the gap is drawn afresh for every session"

    @pytest.mark.asyncio
    async def test_a_session_that_comes_late_does_not_wait(self):
        clock = Clock()
        gate = self.gate(clock)
        await gate.wait_turn()
        clock.now = 500.0

        await gate.wait_turn()

        assert clock.now == 500.0


class TestPacingSpec:
    def test_no_pacing_by_default(self):
        assert FormSpec().pacing is None

    def test_ranges_are_read_from_the_survey(self):
        form = FormSpec(pacing={"duration_minutes": [10, 13], "start_gap_seconds": [60, 120]})
        assert form.pacing.duration_minutes == (10.0, 13.0)
        assert form.pacing.start_gap_seconds == (60.0, 120.0)

    @pytest.mark.parametrize("bad", [[13, 10], [-1, 5]])
    def test_a_backwards_or_negative_range_is_refused(self, bad):
        with pytest.raises(ValidationError):
            FormSpec(pacing={"duration_minutes": bad})


# --- wired into the submitter ------------------------------------------------

class _Page:
    async def goto(self, url, **kwargs):
        return SimpleNamespace(status=200)

    def set_default_timeout(self, ms):
        pass


class _Browser:
    def __init__(self) -> None:
        self.tor = SimpleNamespace(enabled=False)

    @asynccontextmanager
    async def circuit(self, *, label: str = "ctx"):
        async def new_page():
            return _Page()

        yield SimpleNamespace(context=SimpleNamespace(new_page=new_page), proxy=None)


class _ThreePages(FormSubmitter):
    """Three pages of one answer each; records when each page was filled."""

    name = "fake"

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.pages: dict[object, int] = {}
        self.filled_at: list[float] = []
        self.opened_at: list[float] = []

    async def prepare(self, page):
        self.opened_at.append(time.monotonic())

    async def fill_page(self, page, answers):
        self.filled_at.append(time.monotonic())
        return 1

    async def advance(self, page):
        self.pages[page] = self.pages.get(page, 0) + 1
        return self.pages[page] < 3

    async def detect_success(self, page):
        return True


def make_submitter(tmp_path, pacing: dict | None) -> _ThreePages:
    settings = Settings(_env_file=None, gemini_api_keys=(), use_tor=False)
    workspace = SimpleNamespace(
        settings=settings, output_dir=tmp_path, receipts_dir=tmp_path / "r", max_pages=10,
        require_form_url=lambda: "https://form.example/x",
        spec=SimpleNamespace(form=FormSpec(pacing=pacing)),
    )
    return _ThreePages(workspace, _Browser())


class TestSubmitterPacing:
    @pytest.mark.asyncio
    async def test_a_submission_lasts_the_drawn_duration(self, tmp_path):
        submitter = make_submitter(tmp_path, {"duration_minutes": [0.01, 0.01]})  # 0.6 s

        started = time.monotonic()
        await submitter.submit_one({"a": "1", "b": "2", "c": "3"}, "fake-000")

        assert time.monotonic() - started >= 0.4
        gaps = [b - a for a, b in zip(submitter.filled_at, submitter.filled_at[1:])]
        assert all(gap > 0.05 for gap in gaps), "each question is followed by a pause"

    @pytest.mark.asyncio
    async def test_sessions_open_the_gap_apart(self, tmp_path):
        submitter = make_submitter(tmp_path, {"start_gap_seconds": [0.3, 0.3]})

        await asyncio.gather(
            submitter.submit_one({"a": "1"}, "fake-000"),
            submitter.submit_one({"a": "1"}, "fake-001"),
        )

        first, second = sorted(submitter.opened_at)
        assert second - first >= 0.25

    @pytest.mark.asyncio
    async def test_without_pacing_nothing_waits(self, tmp_path):
        submitter = make_submitter(tmp_path, None)

        started = time.monotonic()
        await submitter.submit_one({"a": "1", "b": "2", "c": "3"}, "fake-000")

        assert time.monotonic() - started < 0.2
