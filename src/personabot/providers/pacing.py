"""Human pacing for submissions: how long a response takes, and when it starts.

Configured per survey under ``form.pacing``; see
docs/specs/2026-10-20-human-pacing-design.md. Both classes take their clock
(and the gate its sleep) as arguments so the arithmetic is testable without
waiting minutes.
"""

from __future__ import annotations

import asyncio
import random
import time
from collections.abc import Awaitable, Callable

# Spread of one pause around its fair share of the remaining budget. Mean 1, so
# the pauses still add up to the drawn duration.
_JITTER = (0.4, 1.6)
# A page with nothing to answer (a statement) is read, not skipped.
_READING_PAUSE = (2.0, 6.0)


class FormTimer:
    """Spreads one submission over ``total_seconds``, a random pause per answer.

    Each pause is recomputed from the time and answers still left, so slow page
    loads early on shorten later pauses instead of overrunning the total.
    """

    def __init__(
        self,
        total_seconds: float,
        *,
        answers: int,
        rng: random.Random,
        clock: Callable[[], float] = time.monotonic,
    ) -> None:
        self._clock = clock
        self._rng = rng
        self._deadline = clock() + total_seconds
        self._answers_left = max(answers, 1)

    def delay_for(self, filled: int) -> float:
        """Seconds to wait after a page on which ``filled`` answers were given."""
        left = self._deadline - self._clock()
        if left <= 0:
            return 0.0
        if filled <= 0:
            return min(self._rng.uniform(*_READING_PAUSE), left)

        if filled >= self._answers_left:
            # The last answers take whatever is left, so the total lands on time.
            self._answers_left = 0
            return left
        share = left * filled / self._answers_left
        self._answers_left -= filled
        return min(share * self._rng.uniform(*_JITTER), left)


class StartGate:
    """Opens sessions one at a time, a fresh random gap after the previous one."""

    def __init__(
        self,
        gap: tuple[float, float],
        *,
        rng: random.Random,
        clock: Callable[[], float] = time.monotonic,
        sleep: Callable[[float], Awaitable[None]] = asyncio.sleep,
    ) -> None:
        self._gap = gap
        self._rng = rng
        self._clock = clock
        self._sleep = sleep
        self._lock = asyncio.Lock()
        self._next_open: float | None = None

    async def wait_turn(self) -> None:
        async with self._lock:
            if self._next_open is not None:
                wait = self._next_open - self._clock()
                if wait > 0:
                    await self._sleep(wait)
            self._next_open = self._clock() + self._rng.uniform(*self._gap)
