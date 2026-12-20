#!/usr/bin/env python3
"""Submit queued answer sets inside a time window, a few at a time.

Each start is one ``personabot run --phases 4 --limit 1`` in that form's
checkout, so **every start really submits one answer set**. Standard library
only: run it with the system python3. See README, "Submitting inside a time
window".

    python3 scripts/submit_window.py job_stress_fa --start 13:00 --end 16:00
"""

from __future__ import annotations

import argparse
import datetime as dt
import fcntl
import os
import random
import re
import signal
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path
from typing import IO
from zoneinfo import ZoneInfo

REPO_ROOT = Path(__file__).resolve().parents[1]
POLL_SECONDS = 5.0
FIRST_START_MINUTES = (0.3, 2.0)
SLOT_REST_MINUTES = (0.5, 3.0)      # a freed slot is not reused at once
FAILURES_TO_PAUSE = 3
# Minutes between two starts: (share of the gaps, shortest, longest). Mostly a
# few minutes, sometimes a long pause, now and then two close together.
GAP_MIX = ((0.12, 0.6, 1.6), (0.70, 1.8, 6.5), (0.18, 6.5, 13.0))


@dataclass(frozen=True)
class Form:
    survey: str
    root: Path          # the checkout or client worktree that runs it
    output: Path        # its output root

    @property
    def queue(self) -> Path:
        return self.output / self.survey / "answers"

    def count(self, stage: str = "") -> int:
        return sum(1 for _ in (self.queue / stage).glob("*.json"))


def resolve_form(arg: str, output_dir: str) -> Form:
    """A survey id of this checkout, or the path of a client worktree."""
    path = Path(arg)
    if (path / ".venv").is_dir():
        root = path.resolve()
        survey = root.name          # clients/<client>/<survey>
    else:
        root, survey = REPO_ROOT, arg
    if not (root / "surveys" / survey).is_dir():
        raise ValueError(f"no survey {survey!r} under {root / 'surveys'}")
    if not (root / ".venv" / "bin" / "python").exists():
        raise ValueError(f"{root} has no .venv: run `make install` there")
    return Form(survey, root, root / output_dir)


def lock_queue(form: Form) -> IO[str]:
    """Hold this until exit: two drivers on one queue would double the load."""
    path = form.output / form.survey / "submit_window.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    handle = open(path, "w")
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError as exc:
        handle.close()
        raise ValueError(f"another submit_window is already using {form.queue}") from exc
    return handle


def now_in(zone: ZoneInfo | None) -> dt.datetime:
    return dt.datetime.now(zone)


def window(start: str | None, end: str, now: dt.datetime) -> tuple[dt.datetime, dt.datetime]:
    """Today's start and end, in the zone of *now*."""

    def today(text: str) -> dt.datetime:
        return dt.datetime.combine(now.date(), dt.time.fromisoformat(text), tzinfo=now.tzinfo)

    first = today(start) if start else now
    last = today(end)
    if last <= first:
        raise ValueError(f"--end {end} is not after the start ({first:%H:%M})")
    return first, last


def next_gap(rng: random.Random) -> float:
    """Minutes to the next start."""
    roll = rng.random()
    for share, low, high in GAP_MIX:
        if roll < share:
            break
        roll -= share
    return rng.uniform(low, high)


def command(form: Form, *args: str) -> list[str]:
    python = str(form.root / ".venv" / "bin" / "python")
    return [python, "-m", "personabot.cli", "--survey", form.survey, *args]


def environment(output_dir: str, headed: bool) -> dict[str, str]:
    env = {k: v for k, v in os.environ.items() if not k.lower().endswith("_proxy")}
    env.update(
        OUTPUT_DIR=output_dir,
        CONCURRENT_SUBMISSIONS="1",
        SUBMISSION_DELAY_SECONDS="0",
        HEADLESS_MODE="False" if headed else "True",
    )
    return env


def outcome(log: Path) -> str:
    text = log.read_text(encoding="utf-8", errors="replace")
    match = re.search(r"form submission: (\d+) ok", text)
    if match and int(match.group(1)) >= 1:
        return "ok"
    if "may have been submitted" in text:
        return "uncertain"
    return "failed"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Submit queued answer sets inside a time window. "
                    "Every start really submits one response.",
    )
    parser.add_argument("forms", nargs="+", metavar="FORM",
                        help="a survey id of this checkout, or the path of a client worktree")
    parser.add_argument("--end", required=True, help="HH:MM, today")
    parser.add_argument("--start", help="HH:MM, today (default: now)")
    parser.add_argument("--timezone", help="zone of --start/--end, e.g. Asia/Tehran "
                                           "(default: this machine's)")
    parser.add_argument("--max-running", type=int, default=4,
                        help="responses being filled at once (default: 4)")
    parser.add_argument("--margin-minutes", type=float, default=18,
                        help="no start later than this before --end (default: 18); "
                             "use a little more than form.pacing.duration_minutes")
    parser.add_argument("--output-dir", default="output",
                        help="output root holding <survey>/answers (default: output)")
    parser.add_argument("--headed", action="store_true", help="show the browser windows")
    parser.add_argument("--recover", action="store_true",
                        help="first return in-progress items to the queue; they may "
                             "already have been sent")
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    control = REPO_ROOT / args.output_dir
    stop_file = control / "STOP"
    try:
        zone = ZoneInfo(args.timezone) if args.timezone else None
        start, end = window(args.start, args.end, now_in(zone))
        if args.max_running < 1:
            raise ValueError("--max-running must be at least 1")
        forms = [resolve_form(arg, args.output_dir) for arg in args.forms]
        if stop_file.exists():
            raise ValueError(f"remove {stop_file} first")
        locks = [lock_queue(form) for form in forms]
    except (ValueError, KeyError) as exc:       # KeyError: unknown time zone
        print(f"error: {exc}", file=sys.stderr)
        return 2

    log_file = control / "submit_window.log"
    log_file.parent.mkdir(parents=True, exist_ok=True)

    def say(message: str) -> None:
        line = f"== {now_in(zone):%F %T} {message}"
        print(line, flush=True)
        with open(log_file, "a", encoding="utf-8") as handle:
            handle.write(line + "\n")

    interrupted: list[bool] = []
    previous_handler = signal.signal(signal.SIGINT, lambda *_: interrupted.append(True))
    env = environment(args.output_dir, args.headed)
    rng = random.SystemRandom()
    last_start = end - dt.timedelta(minutes=args.margin_minutes)

    for form in forms:
        if args.recover:
            subprocess.run(command(form, "recover"), cwd=form.root, env=env, check=False)
        elif stranded := form.count("inprogress"):
            say(f"{form.survey}: {stranded} item(s) in inprogress/ are left alone")
        say(f"{form.survey}: {form.count()} queued, {form.count('done')} already done")
    say(f"first start from {start:%H:%M}, last start {last_start:%H:%M}, end {end:%H:%M}, "
        f"at most {args.max_running} at once")

    running: list[tuple[subprocess.Popen, Form, Path, dt.datetime]] = []
    fails = {form: 0 for form in forms}
    tally = {form: {"ok": 0, "uncertain": 0, "failed": 0} for form in forms}
    number = 0
    next_start = max(start, now_in(zone)) + dt.timedelta(minutes=rng.uniform(*FIRST_START_MINUTES))

    while True:
        now = now_in(zone)
        for item in running[:]:
            process, form, log, began = item
            if process.poll() is None:
                continue
            running.remove(item)
            result = outcome(log)
            tally[form][result] += 1
            fails[form] = fails[form] + 1 if result == "failed" else 0
            say(f"{form.survey} finished: {result} after "
                f"{(now - began).total_seconds() / 60:.1f} min ({log})")
            if fails[form] == FAILURES_TO_PAUSE:
                say(f"{form.survey}: {FAILURES_TO_PAUSE} failures in a row; no more starts for it")
            if len(running) == args.max_running - 1 and next_start < now:
                next_start = now + dt.timedelta(minutes=rng.uniform(*SLOT_REST_MINUTES))

        open_forms = [f for f in forms if f.count() and fails[f] < FAILURES_TO_PAUSE]
        stopping = bool(interrupted) or stop_file.exists() or now >= last_start or not open_forms
        if stopping and not running:
            break
        if not stopping and now >= next_start and len(running) < args.max_running:
            form = rng.choice(open_forms)
            number += 1
            log = form.output / form.survey / "submit_logs" / f"{now:%Y%m%d-%H%M%S}-{number:03d}.log"
            log.parent.mkdir(parents=True, exist_ok=True)
            with open(log, "w", encoding="utf-8") as handle:
                # Its own session, so Ctrl+C here does not cut a response in half.
                process = subprocess.Popen(
                    command(form, "run", "--phases", "4", "--limit", "1"),
                    cwd=form.root, env=env, stdout=handle, stderr=subprocess.STDOUT,
                    start_new_session=True,
                )
            running.append((process, form, log, now))
            gap = next_gap(rng)
            next_start = now + dt.timedelta(minutes=gap)
            say(f"start #{number}: {form.survey} ({len(running)} running; "
                f"next start in about {gap:.1f} min)")
        time.sleep(POLL_SECONDS)

    for form in forms:
        say(f"{form.survey}: this run {tally[form]}; {form.count()} still queued, "
            f"{form.count('done')} done in total")
    signal.signal(signal.SIGINT, previous_handler)
    for lock in locks:
        lock.close()
    return 0


if __name__ == "__main__":
    sys.exit(main())
