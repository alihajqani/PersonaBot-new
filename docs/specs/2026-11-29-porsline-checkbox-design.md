# Porsline classic: multiple-choice (checkbox) questions — design

- **Date:** 2026-11-29
- **Found on:** `survey.porsline.ir/s/GOBVYJeX`, question 53895960
  («آیا تاکنون … تشخیص یکی از موارد زیر …», `allow_multiple_select: true`,
  at most 2 choices, required).

## Symptom

Phase 1 wrote 53 of the form's 54 questions. The missing one is required, so
phase 4 would stop on it: nothing on the page is answered and «بعدی» cannot
move past a required question at submit time.

## Cause

A multiple-choice question renders its choices exactly like a single-choice
one, except for the role:

```html
<div role="group" aria-required="true">
  <div role="checkbox" aria-checked="false" data-index="0"
       class="style_multi_choice_item__…">
    <div class="style_choice_label__…">اختلال افسردگی اساسی</div>
  </div>
  …
</div>
```

The probe only collects `[role="radio"]`, and `CONTROL` leaves checkboxes out
too, so the page reported a label with no options and no inputs. The
extractor treats that as a statement page and skips it with an INFO line.

## Change (`providers/porsline`)

- `_HELPERS` gets one `CHOICE` selector (`[role="radio"], [role="checkbox"]`),
  used by the probe, by `CONTROL` and by `_select_choice`, so reading and
  clicking still share one definition.
- The probe reports `multi: true` when the question's choices are checkboxes.
- The extractor types such a question `CHECKBOX` (options as for `RADIO`).
- The submitter splits a `CHECKBOX` answer on `" | "` (the separator Avalform
  already uses), matches every part to an option, and clicks only the choices
  that are not yet checked — a second click would clear them. It then checks
  `aria-checked` on each one. A part that matches no option is logged and
  skipped; the question counts as filled when at least one choice is checked.
- Checking a box does not advance the page, so `advance` uses «بعدی» at once
  on a page whose questions are all `multi`, without waiting out the
  auto-advance timeout first.

## Not changed

- Phase 3 matches one option per answer, so an LLM answer to a `CHECKBOX`
  question can hold one choice. Surveys that need several choices give the
  question a `static_answers` entry with the joined string.
- `max_selectable_choices` is not read from the DOM; the answer must respect
  the form's limit (the form refuses extra clicks itself).
