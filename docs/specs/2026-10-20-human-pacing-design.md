# Human pacing, and scales whose options are out of order

- **Date:** 2026-10-20
- **Target version:** 3.3.0

## 1. Pacing

### Problem

A submission today takes as long as the browser needs: a 79-question Porsline
form is answered in about two minutes, and `CONCURRENT_SUBMISSIONS` sessions
all open the form in the same second. A client (Porsline, post-war mental
health survey) asks instead that every response take **10–13 minutes**, with a
random pause on each question, and that the **4–5 sessions in flight start
1–2 minutes apart**, never together.

### Design

Pacing is a property of the survey, so it lives in `survey.yaml`:

```yaml
form:
  pacing:
    duration_minutes: [10, 13]     # each submission draws its length from this range
    start_gap_seconds: [60, 120]   # a new session opens this long after the last one
```

Both keys are optional; with no `pacing` block nothing changes. Concurrency
stays `CONCURRENT_SUBMISSIONS` in `.env` (deployment), set to 5 for this client.

**Per-submission duration** — `FormTimer`. When filling starts, the
submission draws a total `T` uniformly from `duration_minutes` and counts the
answers it will type (non-empty values). After each page is filled, and before
the next/submit click, it sleeps

    delay = (time left until T) × filled / (answers left) × U(0.4, 1.6)

capped at the time left; the page that gives the last answers waits out
whatever remains, so the total lands on `T`. Recomputing from what is left every page keeps the
total close to `T` whatever the page loads cost, while each question still gets
its own random pause. A page that fills nothing (a statement page) gets a short
reading pause of 2–6 s, also taken from the budget. On Porsline's classic
renderer a page is one question, so this is a pause per question.

**Staggered starts** — `StartGate`, one per submitter. Before a session opens
the form it waits its turn: the first opens at once, every later one at least
a fresh `U(start_gap_seconds)` after the previous opening. The gate is shared
by every worker of the process, so with five slots the first five sessions open
over ~6 minutes, and afterwards each freed slot still respects the gap.

### Not changed

- Where `CircuitError` / `SubmissionError` may be raised: the pauses happen
  after filling has started, so a failure there is a `SubmissionError` as now.
- `SUBMISSION_DELAY_SECONDS` still applies after each submission.
- Phases 1–3 are not paced.

### Estimate

530 responses × ~11.5 min ÷ 5 concurrent ≈ 20 hours.

## 2. Scale `order:`

### Problem

`coding: low_first | high_first` assumes the form lists options monotonically.
The same client form lists «هرگز» (never) *last* on seven of its eight scales —
e.g. `به ندرت, متوسط, زیاد, بسیار زیاد, هرگز`. Neither coding scores that, so
`analyze` would compute alphas and correlations on wrong numbers.

### Design

A scale may list its options from low to high:

```yaml
scales:
  - name: pcl5
    match: {options_equal: ["به ندرت", "متوسط", "زیاد", "بسیار زیاد", "هرگز"]}
    order: ["هرگز", "به ندرت", "متوسط", "زیاد", "بسیار زیاد"]
```

When `order` is set, an option scores `order.index(option) + 1` and `coding`
is ignored. `validate-config` fails when a question bound to the scale has an
option missing from `order`. Only scoring changes: the model and the submitter
still see the options exactly as the form shows them.
