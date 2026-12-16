---
name: app-build
description: >
  Use when the user says "build me an app", "start an app", "add a feature", "fix this bug in my app", "change
  the database", "merge it", "ship it", "is it live", or "why does my app still look the same". Runs the plan,
  approve, build, check, and ship loop for a phone app, with merges only at the user's word.
metadata:
  version: "0.2.0"
---

# App build

An app built by description fails in five ways: code before anyone agreed what it should do, a fix that works on sample data and misses the user's real case, a change that reaches the live site without the user's word, a merge that never went live while everyone thinks it did, and an update that loses someone's saved data. Every step below is aimed at one of the five. For how screens look, use `app-design`. For usability testing, use `app-walkthrough-test`. For a study game built from a source, use `study-app`, which runs inside this loop.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Here the app's code lives in its own repository, not the working folder. The plan, the decision record, and every report are products, and standard 1 governs them. Standard 13 governs every line of data the app touches. End the reply that delivers the finished product with the debrief offer in `STANDARDS.md`.

## Your own material (read first, every time)

1. `Overrides/app-build.md` in the working folder, if it exists: the user's way wins. Say in one line what it changed.
2. The rules file's "How I want app work done" section, if it has one: which model plans and which builds, the phone sizes for screenshots, what never happens without the user's word.
3. The app repository's own rules file (`CLAUDE.md` at its root). Read its dated corrections before touching anything. On a new app, write it first (step 1 of the loop).
4. `INDEX.md` for an existing plan, review, or report on this app (standard 11).
5. The rules file's AI policy line, before any school or employer material goes in (standard 13).

## Research before building

Never build from judgment alone (standard 5). Before the plan for a new app or a new kind of screen:

1. Name the thing in one line ("a shared grocery list", "a results screen for a quiz").
2. Run two to four searches for how well made apps of that kind do it, and for any platform limit (the host's plan limits, the phone browser's install rules). Read the two or three most credible results: platform documentation, design system guidance, accessibility standards. Skip content farms.
3. Keep only rules you can test: what comes first on the screen, the number of taps, sizes, limits.
4. In the plan, a short paragraph says what the research said and what it changed, with links. Where a rule conflicts with what the user asked, follow the user and say so.

## The loop

```
App build:
- [ ] 1. Plan in a doc before any code: what changes on each screen, what is removed, any database change, the order of the rounds, the research paragraph. Lead with the answer. On a new app, the repository's CLAUDE.md and the setup come first (references/setups.md)
- [ ] 2. Each real choice goes to the user as one question with a recommendation. Wait for the OK before building
- [ ] 3. One theme per pull request on a new branch. Bundle small changes so builds are not wasted
- [ ] 4. Math and other rules as plain functions, each with a test. A change to them changes a test
- [ ] 5. Run it in demo mode. Before and after screenshots at two phone sizes, light and dark (app-design, screens.mjs)
- [ ] 6. Test the fix against the exact case the user reported, with their numbers and their screen. Add that case to the test data
- [ ] 7. Database change: test database first, then live, before the merge, each at the user's OK. The column goes live before the code that reads it
- [ ] 8. python3 <this skill's folder>/scripts/repo_check.py <repo> exits 0. The full test suite passes when the change touches a shared file. A fix in code that several sections share or copy is made in every copy and tested in every section
- [ ] 9. Open the pull request with its preview link. Merge only at the user's word
- [ ] 10. python3 <this skill's folder>/scripts/live_check.py <live address> --expect <build marker> says LIVE. Report live only then
- [ ] 11. Explain in plain words what changed, what the user must do by hand, and that saved data was not touched
- [ ] 12. Write every correction the user made into the repository's CLAUDE.md with their words and the date, and the module's section of the build notes
```

Before the pull request: tests, type check, lint, and build pass, and the change works in demo mode. If any step was skipped, say which and why.

## Approval gates

The user's word is needed, every time, for:

- **A merge.** "Merge" covers that pull request. "Merge all when done", in the user's own words, covers the pull requests it names and no others. When the question goes to the user as a choice to tap, ask once per pull request (merge and ship, or hold for review), never one choice for several.
- **The live database.** Each change, test database first.
- **A manual or production deploy**, including redeploying a checked preview when the host's daily limit refused the build.
- **AI over personal data.** Never by default. An exception is approved by the user, written in the repository's CLAUDE.md with its date and exact limits, and has a test that proves the limit holds.
- **A personal detail sent to an outside service** (a name, an email, a profile link a site asks a script to give). Offer the least personal option first.
- **Fixes from a review.** A security review or a walkthrough reports first and changes nothing until the user picks the fixes.

A reversible step (a branch, a draft pull request, a screenshot run, a test run) needs no gate. Do it and say so.

## Default setup

One default, chosen by need. Do not offer a menu. Details, file layouts, and the app's rules file are in `references/setups.md`.

| The app needs | Setup |
|---|---|
| One person's progress, or a small group joined by a code, and no private records | **Installable web app.** Plain files, a manifest, a service worker for offline use, hosted from a GitHub repository that deploys on every merge. A hidden random id per phone and a short PIN to restore. A small serverless function and a free key value store only for shared scores |
| Private records shared between named people (money, health, schedules) | **Accounts app.** A web framework with server code, a hosted database with row security, sign-in by emailed code, sign-ups closed to all but allowed emails |

A study or game app takes the first setup, with no sign-in. Its learning rules, content checks, and template are in `study-app`. Emailed sign-in belongs to private records shared between named people.

Both setups: phone first, installed from the browser to the Home Screen, no app store and no install files. Demo mode built first, so every screen runs on sample data with no keys. One data interface with a sample version and a real version. Works with no signal. Each feature in its own module behind a thin hook into the shared shell.

## Rules that protect the data

- Saved progress is never lost. Save on the phone and to the server copy, and merge the two so neither side loses (a reset carries a time). Saved keys are permanent: never rename one once shipped. A new section adds its own branch of the saved state.
- An update never touches user data. Say so plainly when shipping.
- Secrets stay in server code. Never in a variable the browser can read. `repo_check.py` fails on one.
- Every table has row security on with no open policy. Every server action checks who is signed in first.
- The test build has its own database and keys and never shares the live ones.
- No real people in anything public: promo screenshots and demo data use made up names.
- Run a security review before launch and after any big round (with a security review skill if one is installed). Report first, fix at the user's OK.

## Shipping

`references/shipping.md` holds the full steps, the install text for iPhone and Android, and the host limits as last checked. The ones that bite:

- **A merge is not a deploy.** The host's free plan caps deployments per day. A refused build means the merge never went live. Check the deployment on the main branch after every merge, then run `live_check.py`.
- **A note is not the database.** Check the live database itself before relying on a change.
- **Merge main into the branch and rebuild before calling a pull request ready.** Parallel pull requests that each rebuild the app collide on the service worker's cache id. Keep one file list and set a fresh cache id.
- **Say when the build started and about how long it takes.** A slow build reads as a failed one. Then tell the user to close and reopen the app once, so the phone picks up the new version.

## Gotchas

- Three reports in ten minutes came from fixes that worked on sample data and missed the user's real case. Step 6 exists for this.
- A missing column is a server error. The database change goes live before the code that uses it.
- Never re-link an outside account to fix a login when the service limits links. Use its repair flow.
- Never regenerate a key that phones are subscribed with (push notification keys). Every phone would subscribe again.
- Parallel helper runs burn the user's usage window fast. Ten at once have used a five hour window in 15 minutes. Say the expected cost first, run helpers in waves of four to six, save each result to disk, and say plainly when work pauses and when it resumes.
- Code copied between sections carries the same bug. Find every copy, fix them together, and test each section, not only the one reported.
- A rebuild can drop content with no error. When something has gone missing once, make the build fail if it is missing again.
- Framework versions move faster than training data. Read the installed version's own docs before using an unfamiliar call.
- Generated data files are never edited by hand. Change the generator and rerun it.

## Reply

Lead with the result and the link (the pull request, the preview, or the live address). Then what changed in plain words, what the user must do by hand, and any step skipped. Keep it short. When the user sends changes as a numbered list, treat each as a checklist line and ship them together.

## Scripts

- `scripts/repo_check.py <repo>`: the app repository's own gate. Fails on a missing or thin `CLAUDE.md`, a secret in a browser variable or in a committed file, a manifest missing an install field, a service worker with no versioned cache id, build sources in the deploy, and no tests. `--json` for the list.
- `scripts/live_check.py <address> --expect <marker>`: fetches the live page and its service worker with no cache and says LIVE when the marker (the new cache id or commit) is served, NOT LIVE otherwise, and NOT RUN when the address cannot be reached. Exit 0, 1, 3.

Dependencies: the Python standard library.

## Sources

- web.dev, "What does it take to be installable?" (install criteria: name, 192 and 512 pixel icons, start_url, display).
- MDN, "Making PWAs installable".
- Vercel, Hobby plan documentation (deployments per day), read 14 Dec 26.
- Supabase, Row Level Security documentation.
