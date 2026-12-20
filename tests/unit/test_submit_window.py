"""scripts/submit_window.py, against a fake checkout: no browser, no network."""

from __future__ import annotations

import datetime as dt
import importlib.util
import random
import sys
import time
from pathlib import Path

import pytest

from personabot.domain.models import PhaseResult

REPO_ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location(
    "submit_window", REPO_ROOT / "scripts" / "submit_window.py"
)
submit_window = importlib.util.module_from_spec(_spec)
sys.modules["submit_window"] = submit_window
_spec.loader.exec_module(submit_window)


def make_checkout(tmp_path, survey="job_stress_fa", queued=3):
    root = tmp_path / survey
    answers = root / "output" / survey / "answers"
    (answers / "done").mkdir(parents=True)
    (root / "surveys" / survey).mkdir(parents=True)
    for n in range(queued):
        (answers / f"{n}.json").write_text("{}")
    python = root / ".venv" / "bin" / "python"
    python.parent.mkdir(parents=True)
    # Stands in for `personabot run --phases 4 --limit 1`.
    line = PhaseResult(phase="form submission", succeeded=1).summary()
    python.write_text(
        "#!/bin/sh\n"
        f"cd output/{survey}/answers || exit 1\n"
        "for f in *.json; do mv \"$f\" done/; break; done\n"
        f"echo '{line}'\n"
    )
    python.chmod(0o755)
    return root


@pytest.fixture
def fast(monkeypatch, tmp_path):
    """A fixed noon, no waiting between starts."""
    began = time.monotonic()
    monkeypatch.setattr(submit_window, "now_in", lambda zone: dt.datetime(
        2026, 1, 5, 12, 0, tzinfo=zone) + dt.timedelta(seconds=time.monotonic() - began))
    monkeypatch.setattr(submit_window, "REPO_ROOT", tmp_path / "control")
    monkeypatch.setattr(submit_window, "POLL_SECONDS", 0.01)
    monkeypatch.setattr(submit_window, "FIRST_START_MINUTES", (0.0, 0.0))
    monkeypatch.setattr(submit_window, "SLOT_REST_MINUTES", (0.0, 0.0))
    monkeypatch.setattr(submit_window, "next_gap", lambda rng: 0.0)


def test_gaps_stay_inside_the_mix():
    rng = random.Random(1)
    gaps = [submit_window.next_gap(rng) for _ in range(500)]
    assert 0.6 <= min(gaps) and max(gaps) <= 13.0


def test_the_queue_is_drained(fast, tmp_path):
    root = make_checkout(tmp_path)
    code = submit_window.main([str(root), "--end", "18:00", "--max-running", "1"])
    answers = root / "output" / "job_stress_fa" / "answers"
    assert code == 0
    assert len(list((answers / "done").glob("*.json"))) == 3
    log = (tmp_path / "control" / "output" / "submit_window.log").read_text()
    assert log.count("finished: ok") == 3


def test_nothing_starts_after_the_last_start(fast, tmp_path):
    root = make_checkout(tmp_path)
    # Noon is already past 12:10 minus the 18-minute margin.
    assert submit_window.main([str(root), "--end", "12:10"]) == 0
    assert len(list((root / "output" / "job_stress_fa" / "answers").glob("*.json"))) == 3


def test_a_stop_file_refuses_to_start(fast, tmp_path):
    root = make_checkout(tmp_path)
    stop = tmp_path / "control" / "output" / "STOP"
    stop.parent.mkdir(parents=True)
    stop.touch()
    assert submit_window.main([str(root), "--end", "18:00"]) == 2


def test_a_second_driver_on_the_same_queue_is_refused(fast, tmp_path):
    root = make_checkout(tmp_path)
    form = submit_window.resolve_form(str(root), "output")
    lock = submit_window.lock_queue(form)
    try:
        assert submit_window.main([str(root), "--end", "18:00"]) == 2
    finally:
        lock.close()


def test_times_are_read_in_the_given_zone():
    from zoneinfo import ZoneInfo

    zone = ZoneInfo("Asia/Tehran")
    now = dt.datetime(2026, 1, 5, 9, 0, tzinfo=zone)
    start, end = submit_window.window("13:00", "16:00", now)
    assert (start.hour, end.hour, start.tzinfo) == (13, 16, zone)


def test_an_end_before_the_start_is_an_error():
    with pytest.raises(ValueError):
        submit_window.window("16:00", "13:00", dt.datetime(2026, 1, 5, 9, 0))
