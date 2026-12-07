---
name: web-automation-recon
description: "Use to map a site for automation from a HAR capture."
version: 1.0.0
author: Sofia (Hermes)
license: MIT
metadata:
  hermes:
    tags: [browser-automation, har, scraping, selectors, recon]
    category: software-development
    related_skills: [hwm-bot, windows-game-bot, dogfood]
---

# Web app recon for automation (HAR → selector/state map)

## When to Use
The user wants a bot/script/automation for a website and you do NOT yet know the site's
endpoints, form fields, or element selectors. This is the step before writing any
SessionEngine/playbook: one captured session → a written selector+state map.

## Step 0 — Get the capture right on the user's machine (do not guess it later)
Never capture on the user's own account host when they forbade it, and never invent selectors —
ask for a HAR (they will say «это не знакомо», so give the exact clicks):

1. F12 → Network → enable **Preserve log** + **Disable cache**.
2. **Firefox only: also enable “Log request and response bodies”** (gear icon). Without it the HAR
   contains request metadata with EMPTY `response.content.text` for everything — the capture is
   worthless. Chrome logs bodies by default.
3. One HAR per page/flow (login, list page, action page, result page), not one giant HAR.
4. Capture login in a **private window** — otherwise the flow is skipped by existing cookies and
   you never learn the login form/fields. Record the login flow even if the site «auto-logs in»:
   sessions expire (~24h), break on IP change, and hit captcha; the bot needs cold login anyway.
5. Verify the capture programmatically before doing anything else:
   `python scripts/har_mine.py <file.har> --summary` → if `entries with body` ≈ 1, send the user
   back to step 2 instead of analyzing a hollow file.

## Step 1 — Mine the HAR mechanically, do not eyeball it
Run `python scripts/har_mine.py <file.har>` (stdlib only). It reports: entry list, encoding,
cookies the browser sent, saved HTML dumps per document, all element `id=`/class values,
inline `var NAME = value` pairs, hrefs, forms, and `onclick=` handlers. Everything below comes
out of that output. If the helper throws, don't debug it — the equivalent one-off pass is a dozen
lines of `json.load` + `re.findall` in `execute_code` against `entries[i]['response']['content']['text']`.

## Step 2 — What to look for, in order of value
1. **Stable ids** on state readouts. Old-school PHP/HTML apps (games, panels) put every number in
   `id="..."` — that is the whole state model, no heuristics needed. Prefer ids over classes.
2. **State hidden in inline JS**, not the DOM: countdown timers (`var hunt_timer = 0;`), player/session
   tokens, race/type ids, AJAX response framing (`ANSWER_PREFIX` / `ANSWER_DELIMITER`), localized
   strings carrying prices and thresholds. Grep `<script>` blocks for `var NAME = value`.
3. **The non-JS fallback next to every JS action**: an `onclick="send_request(...)"` button almost always
   has a sibling plain link (`page.php?action=...`) or an `<a href>` per table row. Drive the browser
   by the plain URL when possible — one fewer race with the site's own JS.
4. **Server time in the topline** — needed for any interval-based cycle; parse it, don't trust local clock.
5. **Hidden-until-available controls**: activity buttons exist in the HTML with `style="display:none"`
   when unavailable — visibility of that button is a free boolean feature flag, cheaper than parsing text.
6. Encoding (`charset=windows-1251` on legacy RU apps) — set it when saving HTML dumps.

## Step 3 — Write the map into the repo
Deliver `docs/<page>-selectors.md`: a table per block — `what | id/selector | sample value` — plus
the list of pages still not captured. Save raw HTML/HAR under a gitignored `data/raw/`.
**Before committing, grep the doc for capture secrets** (session cookies, tokens, account/player ids):
they leak out of HARs into docs easily, and public repos must not carry them.

## Pitfalls
- Tables whose data lives in a JS object (`var tbls = {...}`) rather than `<td>`: strip-html recon
  returns a few bytes and looks like a blocked page. Check the JS-var dump first.
- Rows that are not closed properly (`<tr ...>` without `</tr>`) — row regexes over the whole table
  silently match nothing; split on the `onclick=` handler or on `<tr` instead.
- Attribute quoting/casing varies (`<TABLE class=wb>`, `onclick='...'`) — make regexes case-insensitive
  and quote-agnostic or the mine returns 0 hits.
- For a browser-driven bot, HAR matters for **selectors**, not for URL replay — do not propose
  switching the transport to raw HTTP just because HAR gives you URLs; that's the user's call.
- Don't claim a selector is stable from one capture; note the page/date and re-verify when the
  app's asset version query (`?v=…`) changes.
