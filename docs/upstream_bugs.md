# Upstream bug candidates: verified facts (for the user's own reports)

Facts only, collected 26 Nov 2026 (D67). The reports themselves must be written by the user in their own words:
BookStack's community rules (bookstackapp.com/about/community-rules, updated 21 May 2026, "Use of LLMs/AI") prohibit
LLM-written issue descriptions and LLM idea generation. Do not paste text from this file into a report.

## Where to file

| App | Tracker | Status |
|---|---|---|
| BookStack | **codeberg.org/bookstack/bookstack/issues** (moved from GitHub; GitHub issue form redirects there). Needs a Codeberg account. Bug form fields: Describe the Bug, Steps to Reproduce, Expected Behaviour, Screenshots or Additional Context, Browser Details, Exact BookStack Version | very active (latest v26.09.3, pushes daily) |
| Conduit backend | github.com/gothinkster/node-express-realworld-example-app | dormant: last push 1 May 2024, recent issues unanswered (#155, #150, #146) |

Duplicate search (GitHub + Codeberg API, 26 Nov): no existing report of BookStack bugs 1-3 below. Related, not
duplicate: Codeberg #6233 (open, no maintainer reply since 30 Sep 2026: revision restore returns 500 instead of 404),
#6171 (a11y, logo alt text; maintainer fixed it, so a11y reports get attention).

## BookStack (we ran 25.2.1; source checked at tag v26.09.3)

### B1. Search treats `%` and `_` as SQL wildcards
- Observed (25.2.1, Night 4 and pilots, 12 labelled findings): a search for `%` returns pages that do not contain `%`.
- Source v26.09.3, `app/Search/SearchRunner.php`: exact-term search builds `'%' . $inputTerm . '%'` for `name`,
  `description`, `text` (lines 134-141) with no escaping of `%`/`_`; term search escapes only the backslash
  (`str_replace('\\', '\\\\', $inputTerm)`, line 186) before `like $escapedTerm . '%'`; line 249 `like $term . '%'`
  unescaped. So `%` matches anything and `_` matches any one character.
- Not yet re-run live on v26.09.3.

### B2. HTTP 500 (not 404) for a non-numeric id in draft and user-settings addresses
- Observed (25.2.1): `/books/<book>/draft/<non-numeric>` and `/settings/users/<non-numeric>` answer 500.
- Source v26.09.3: routes `routes/web.php` 92, 93, 106, 112 (`/books/{bookSlug}/draft/{pageId}`) and 251-256
  (`/settings/users/{id}...`) have no numeric constraint; controllers type the parameter `int`
  (`PageController::editDraft/store/showDeleteDraft/destroyDraft(..., int $pageId)`,
  `UserController::edit/update/delete(int $id)`), so a non-numeric value raises a PHP TypeError -> 500.
- Roles: fixed upstream since 25.2.1. `RoleController::edit(string $id)` now does `intval($id)` then
  `findOrFail` -> 404. Leave roles out of the report.
- Not yet re-run live on v26.09.3.

### B3. "Skip to main content" link has no target on guest pages
- Observed (25.2.1, I86): the skip link points to `#main-content`, but no element has that id on `/login` and
  `/password/email` (checked as a guest; book and shelf pages have it).
- Source v26.09.3: the link is in `layouts/parts/skip-to-content.blade.php` (included by `layouts/base.blade.php:55`);
  `layouts/simple.blade.php` wraps `@yield('body')` in `<div id="main-content">` inside its `content` section, but
  `auth/login.blade.php` extends `layouts.simple` and defines `@section('content')` itself, replacing the wrapper.
- Chapter pages (also flagged in 25.2.1): `layouts/tri.blade.php` has the id in v26.09.3; re-check live before
  including chapters.
- Not yet re-run live on v26.09.3.

## Conduit backend candidates (Express/Prisma, commit 30b68e1; not yet checked against the repo's last commit)
- Follow/unfollow of a user that no longer exists -> 500, not 404 (7 findings).
- Comment on a deleted article -> 500 (3); favourite of a deleted article -> 500 (1).
- Whitespace-only username/email/password accepted in settings (11); email format not validated (2).
- U1 duplicate username/email -> 500 (possibly related: GitHub #145 "_id is already taken").
- Front end (AutoE2E's Angular copy, not the backend repo): blank page with 'null' stored values (I93), U4-U7.

## Live check still needed (after Night 4, never beside a run, I84)
Start BookStack v26.09.3 on a spare port and repeat B1-B3 as admin and as a guest; note the exact responses.

## Filing guide for the user (BookStack, Codeberg)

Write each report yourself; this lists only what each field needs. One issue per bug (B1, B2, B3).
Open: codeberg.org/bookstack/bookstack/issues/new/choose -> "Bug Report".

| Form field | B1 search wildcard | B2 500 on non-numeric id | B3 skip link |
|---|---|---|---|
| Title | the behaviour, short: what you search, what you get | which addresses, which status code | which link, which pages |
| Describe the Bug | `%` (and `_`) in a search act as wildcards: results that do not contain the character | `/settings/users/abc` and `/books/<book>/draft/abc` give the generic error page (500); other missing items give 404 | "Skip to main content" points to `#main-content`, which does not exist on the login and forgot-password pages |
| Steps to Reproduce | 1. log in 2. search `%` 3. note results without `%` (also try `a_c`) | 1. log in as admin 2. open `/settings/users/abc` 3. open `/books/<any book slug>/draft/abc` | 1. log out 2. open `/login` 3. press Tab once, then Enter on "Skip to main content" 4. focus/scroll does not move; no element with id `main-content` (DevTools) |
| Expected Behaviour | `%`/`_` matched literally | 404 page, as for other missing items | the link moves focus to the main content |
| Additional Context (optional, your own words) | code: `app/Search/SearchRunner.php`, exact-term `like '%' . $term . '%'` (lines ~134-141) and term search escape only `\` (line ~186) | the route parameters are typed `int` (`PageController::editDraft` etc., `UserController::edit/update/delete`) with no numeric route constraint, so PHP throws a TypeError; roles were fixed by `intval()` | `auth/login.blade.php` overrides `@section('content')` of `layouts.simple`, which drops the `<div id="main-content">` wrapper |
| Browser Details | your browser + version | server side, any browser | your browser + version |
| Exact BookStack Version | v26.09.3 (after the live check; we observed it first on v25.2.1) | same | same |

Before posting: (1) do the steps yourself on the v26.09.3 instance the assistant starts after Night 4, so the report
describes what you saw; (2) paste your draft to the assistant for a fact and spelling check (allowed by the rules:
grammar/spell checking and review), then post it yourself. Record each issue URL in `docs/upstream_bugs.md`.

## Live check on v26.09.3 (26 Nov 2026, linuxserver image, fresh install, admin@admin.com)

Content: book "Gardening Notes", chapter "Spring Planting", page "Tomatoes" ("Water the tomatoes every morning.").
- B1: search `%` -> Gardening Notes, Spring Planting, Tomatoes; `_` -> the same three; `tomat_es` -> Tomatoes. None contains `%` or `_`.
- B2: `/settings/users/abc` 500, `/settings/users/abc/delete` 500, `/books/gardening-notes/draft/abc` 500,
  `/books/gardening-notes/draft/abc/delete` 500; with `999999`: 404 "Page Not Found"; `/settings/roles/abc` 404 (fixed).
- B3 (guest): `/login`, `/password/email`, `/register`: skip link present, no element `#main-content`. Chapter and page
  views have it (fixed).

## Filed (26 Nov 2026)

| # | Where | Bug | Filed by |
|---|---|---|---|
| C1 | github.com/gothinkster/node-express-realworld-example-app/issues/196 | missing profile/article -> 500 (follow, unfollow, favourite, unfavourite, comment) | assistant, user's account, at the user's request (D67) |
| C2 | .../issues/197 | duplicate username/email on update -> 500 | same |
| C3 | .../issues/198 | password not trimmed on update -> user locked out; whitespace-only username/email; no email format check | same |
| C4 | .../issues/199 | bio/image cannot be cleared | same |

Each was reproduced first on clean Conduit (faults off, 30b68e1 = upstream HEAD) on 26 Nov; texts in `docs/upstream_reports/conduit/`.
BookStack B1-B3: filed by the user on Codeberg.
- B1: codeberg.org/bookstack/bookstack/issues/6271 (26 Nov 2026, 17:08 CET), account qasimhafeez. Posted with the assistant's reference draft nearly verbatim (the user asked for drafts to rewrite); the user was advised to reword it (BookStack LLM rule) and to fill Browser Details (Microsoft Edge 158, Windows 11).
- B2: codeberg.org/bookstack/bookstack/issues/6272 (26 Nov 2026, 17:12 CET), same account; posted with the assistant's reference draft nearly verbatim; Browser Details filled (Microsoft Edge 158, Windows 11).
- B3: codeberg.org/bookstack/bookstack/issues/6273 (resubmitted by the user, Codeberg time 26 Nov 2026, 20:58 CET), Browser Details filled.
- #6271 Browser Details still empty on 27 Nov.

## Maintainer responses

| # | Bug | Response (checked via Codeberg API, 2 Dec 2026) |
|---|---|---|
| #6272 | B2 | **Acknowledged and fixed.** Maintainer (danb, owner) added it to milestone "Next Feature Release" (~27 Nov), fixed it in commit `26fb1660e5630ca74423be080a544404d227e283` (1 Dec 2026, 16:09 UTC, "URLs: Improved handling of unexpected path param type"; "Prevented a 500 response due to type error, by changing param types to be string which are converted manually as needed. Just for pages and users."; files `app/Entities/Controllers/PageController.php`, `app/Users/Controllers/UserController.php`, `tests/Entity/PageDraftTest.php`, `tests/User/UserManagementTest.php`), commented "I've improved the handling as suggested", closed 1 Dec 2026 17:13 CET. Ships in the next feature release. |
| #6271 | B1 | open, no reply, no milestone (2 Dec) |
| #6273 | B3 | open, no reply, no milestone (2 Dec) |
| C1-C4 | Conduit | not checked on 2 Dec (repo dormant) |

