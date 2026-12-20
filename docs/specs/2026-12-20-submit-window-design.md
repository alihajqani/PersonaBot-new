# Submission inside a time window

## Need

An operator wants to send queued answer sets between two clock times, a few at a
time, possibly every day, without writing code. `make submit` has no start or
end time.

## Design

`scripts/submit_window.py` (standard library only) starts
`personabot run --phases 4 --limit 1` once per response, at random gaps, until
the last start time (`--end` minus `--margin-minutes`). It serves one or more
forms: a survey id of this checkout, or the path of a client worktree. Scheduling
itself is left to `systemd-run --on-calendar`.

- A lock file per queue stops a second driver from using the same queue.
- `recover` is opt-in (`--recover`): a claim left by a killed run may already
  have been sent.
- A `STOP` file or Ctrl+C stops new starts; running responses finish.
- A form with three failed responses in a row gets no more starts.

## Alternative

A `personabot submit-window` command. Rejected for now: one form per process is
the CLI's shape, and each client worktree needs its own virtualenv anyway.
