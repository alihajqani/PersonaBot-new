"""Phase 4 keeps a CSV of every successful submission, in a fixed local time.

Operators report to clients in their own time zone, and the form server and
the submitting machine need not share one: a run on a server in Paris must
still say "14:05 Tehran". One row per answer set the platform confirmed;
failures leave no row.
"""

from __future__ import annotations

import csv
import json
from contextlib import asynccontextmanager
from datetime import datetime, timedelta
from types import SimpleNamespace
from zoneinfo import ZoneInfo

import pytest

from personabot.errors import SubmissionUncertainError
from personabot.providers.base import FormSubmitter
from personabot.settings import Settings
from personabot.survey.spec import FormSpec


class _Page:
    async def goto(self, url, **kwargs):
        return SimpleNamespace(status=200)

    def set_default_timeout(self, ms):
        pass

    async def screenshot(self, **kwargs):
        pass

    async def content(self):
        return ""


class _Browser:
    def __init__(self) -> None:
        self.tor = SimpleNamespace(enabled=False)

    @asynccontextmanager
    async def circuit(self, *, label: str = "ctx"):
        async def new_page():
            return _Page()

        yield SimpleNamespace(context=SimpleNamespace(new_page=new_page), proxy=None)


class _OnePage(FormSubmitter):
    name = "fake"
    succeed = True

    async def fill_page(self, page, answers):
        return len(answers)

    async def advance(self, page):
        return False

    async def detect_success(self, page):
        return self.succeed


def make(tmp_path, *, succeed=True, **settings):
    output = tmp_path / "survey"
    answers = output / "answers"
    answers.mkdir(parents=True)
    (answers / "a1b2.json").write_text(json.dumps({"_persona": "persona_7", "q1": "x"}), "utf-8")
    workspace = SimpleNamespace(
        settings=Settings(_env_file=None, gemini_api_keys=(), use_tor=False,
                          submission_delay_seconds=0, **settings),
        output_dir=output, answers_dir=answers, receipts_dir=output / "receipts", max_pages=5,
        require_form_url=lambda: "https://form.example/x",
        spec=SimpleNamespace(form=FormSpec()),
    )
    submitter = _OnePage(workspace, _Browser())
    submitter.succeed = succeed
    return submitter, output / "submissions.csv"


def rows(path):
    with path.open(encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


class TestSubmissionLog:
    @pytest.mark.asyncio
    async def test_a_confirmed_submission_is_logged_in_tehran_time(self, tmp_path):
        submitter, log = make(tmp_path)

        await submitter.run()

        (row,) = rows(log)
        assert row["answer_file"] == "a1b2.json"
        assert row["persona"] == "persona_7"
        assert row["timezone"] == "Asia/Tehran"
        submitted = datetime.strptime(row["submitted_at"], "%Y-%m-%d %H:%M:%S").replace(
            tzinfo=ZoneInfo("Asia/Tehran"))
        assert abs(submitted - datetime.now(ZoneInfo("Asia/Tehran"))) < timedelta(minutes=2)
        assert row["opened_at"] <= row["submitted_at"]
        assert float(row["minutes"]) >= 0

    @pytest.mark.asyncio
    async def test_the_time_zone_is_a_setting(self, tmp_path):
        submitter, log = make(tmp_path, submission_log_timezone="UTC")

        await submitter.run()

        (row,) = rows(log)
        submitted = datetime.strptime(row["submitted_at"], "%Y-%m-%d %H:%M:%S").replace(
            tzinfo=ZoneInfo("UTC"))
        assert abs(submitted - datetime.now(ZoneInfo("UTC"))) < timedelta(minutes=2)

    @pytest.mark.asyncio
    async def test_a_failed_submission_leaves_no_row(self, tmp_path):
        submitter, log = make(tmp_path, succeed=False)

        await submitter.run()

        assert not log.exists() or rows(log) == []

    @pytest.mark.asyncio
    async def test_rows_accumulate_across_runs(self, tmp_path):
        submitter, log = make(tmp_path)
        await submitter.run()
        (submitter.workspace.answers_dir / "c3d4.json").write_text(
            json.dumps({"_persona": "persona_8", "q1": "y"}), "utf-8")

        await submitter.run()

        assert [r["answer_file"] for r in rows(log)] == ["a1b2.json", "c3d4.json"]


class _Uncertain(_OnePage):
    async def detect_success(self, page):
        raise SubmissionUncertainError("the submit request was sent and never answered")


class TestUncertainSubmission:
    @pytest.mark.asyncio
    async def test_is_set_aside_instead_of_returned_to_the_queue(self, tmp_path):
        """Retrying a submission that may have landed would submit it twice."""
        submitter, log = make(tmp_path)
        submitter.__class__ = _Uncertain
        answers = submitter.workspace.answers_dir

        await submitter.run()

        assert (answers / "uncertain" / "a1b2.json").exists()
        assert not (answers / "a1b2.json").exists()
        assert not (answers / "done" / "a1b2.json").exists()
        assert not log.exists()
