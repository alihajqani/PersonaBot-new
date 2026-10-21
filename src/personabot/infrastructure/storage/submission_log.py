"""``submissions.csv``: one row per answer set the form platform confirmed.

Times are written in one named time zone (``SUBMISSION_LOG_TIMEZONE``, default
Asia/Tehran) rather than the machine's, so a run on a server abroad still
reports the hour the client lives in.
"""

from __future__ import annotations

import csv
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

_FIELDS = ["submitted_at", "opened_at", "minutes", "timezone", "answer_file", "persona", "label"]
_FORMAT = "%Y-%m-%d %H:%M:%S"


@dataclass(frozen=True)
class SubmissionTiming:
    """When the form was opened and when the platform confirmed it, in UTC."""

    opened_at: datetime
    submitted_at: datetime

    @classmethod
    def now(cls) -> "SubmissionTiming":
        moment = datetime.now(timezone.utc)
        return cls(moment, moment)


class SubmissionLog:
    def __init__(self, path: Path, zone: str) -> None:
        self.path = path
        self.zone = zone
        self._tz = ZoneInfo(zone)

    def record(self, timing: SubmissionTiming, *, answer_file: str, persona: str | None,
               label: str) -> None:
        new = not self.path.exists()
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.path.open("a", encoding="utf-8", newline="") as handle:
            writer = csv.DictWriter(handle, fieldnames=_FIELDS)
            if new:
                writer.writeheader()
            writer.writerow({
                "submitted_at": timing.submitted_at.astimezone(self._tz).strftime(_FORMAT),
                "opened_at": timing.opened_at.astimezone(self._tz).strftime(_FORMAT),
                "minutes": f"{(timing.submitted_at - timing.opened_at).total_seconds() / 60:.1f}",
                "timezone": self.zone,
                "answer_file": answer_file,
                "persona": persona or "",
                "label": label,
            })
