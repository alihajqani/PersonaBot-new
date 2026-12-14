# FormAfzar provider

Date: 2026-12-14. Established against a live classic form (35 pages, 39 questions).

## Intent

Add `form.provider: formafzar` for forms on formafzar.com. Provider only: no
survey folder is created by this change.

## Approaches

- **Chosen — definition from the API, submission through the real page.**
  Extraction reads `form/getForm` (the request the page itself makes), so nothing
  is typed into the live form. Submission clicks the rendered page, and success
  is read from the server's answer to `form/save`. Tor, pacing, exit-IP and
  queue logic apply unchanged.
- **Rejected — post `form/save` over HTTP.** Faster, but it depends on the
  private payload format and does not behave like a respondent.

## Scope

- Question types: `radio`, `list` (native dropdown), `toggle`, `checkbox`,
  `text`, `number`, `multiline`. `page`, `section` and `label` are layout.
- Anything else fails extraction by name: other field types, searchable
  dropdowns, hidden titles, and `line` forms (one question per screen, which
  advances on its own). None of these was seen live.
- Captcha is never solved or bypassed: submission stops if one is on the page.

## Rules

- Question id = FormAfzar field id. The page does not carry ids, so fields are
  matched by title, duplicates in order of appearance.
- An answer that cannot be applied, or a toggle with no answer (it would record
  its "off" text), stops the submission before anything is sent.
- After the send click: `status == 1` is success; a refusal is retryable; no
  readable answer is `uncertain` and is never re-sent automatically.
