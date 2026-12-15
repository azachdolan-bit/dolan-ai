# Default setups

## Contents

- Which setup
- Installable web app
- Accounts app
- The app's rules file (CLAUDE.md)
- Build notes (source/BUILD.md)

## Which setup

Pick by need, once, in the plan. Do not offer a menu. Move to the accounts app only when the app holds private records shared between named people. A score, a streak of study progress, or a group leaderboard is not a private record, so a study or game app has no sign-in. `study-app` builds one from a source in this layout.

## Installable web app

The default. Plain HTML, CSS, and JavaScript, hosted from a GitHub repository that deploys on every merge to main.

```
<repo>/
  index.html              the shell: screens, menu, settings
  app.css                 every color and size as a variable in :root, light and dark
  app.js                  shared state, save and merge, navigation
  <feature>.js            one file per section, drawing into its own screen
  data/<feature>.json     generated content, never edited by hand
  manifest.webmanifest    name, short_name, icons (192 and 512), start_url, display standalone
  sw.js                   service worker: CACHE = "<app>-<version or commit>", cache everything, reload to the new version
  icons/
  fonts/                  a licensed typeface bundled in the app, so it works offline
  api/<name>.js           optional: one small serverless function for shared scores
  source/                 generators, verifiers, tests, BUILD.md; kept out of the deploy
  .vercelignore           lists source/
  CLAUDE.md
```

- **State.** One saved object under one key (`<app>.v1`). Each section has its own branch of it. Save on the phone first, then to the server copy a few seconds later. `mergeState()` merges the two by item and by time, so neither side loses.
- **Players without sign-in.** A hidden random id per phone, a display name, and a short PIN for "New phone? Restore my progress", rate limited on the server.
- **Groups.** A short join code, a small cap on members, several groups per player. Leaderboards and recaps in their own tab.
- **Offline.** Everything cached. A score that fails to send waits in a queue and sends when the phone is back online.
- **Backend.** One serverless function and a free key value store. Count the commands a polling feature uses against the free plan before building it.
- **Feature modules.** Each section is its own script that draws into its own screen and reaches shared state through one bridge object (`window.APP`). The shell gets only small hooks: a screen, a menu card, a merge line. This lets parallel work proceed without collisions.

## Accounts app

For private records shared between named people.

```
<repo>/
  app/ or src/app/        pages and server actions
  lib/data.ts             the one data interface
  lib/data-sample.ts      demo mode: sample data, no keys
  lib/data-live.ts        the real database
  lib/<rules>.ts          math and rules as plain functions, each with tests
  supabase/migrations/    every database change as a file
  tests/
  CLAUDE.md
```

- A web framework with server code and TypeScript (Next.js is the default), styles from one theme file, hosted on the same host as above.
- A hosted Postgres database with row security on every table and no open policy (Supabase is the default). All data access goes through server code that checks the signed in user first.
- Sign-in by a code sent to email. Sign-ups closed. Only allowed emails get in.
- **Demo mode first.** With no keys set, the app runs on the sample data interface. Every screen can be shown and tested with no real data. A new data operation goes into both interfaces in the same pull request.
- The test build has its own database project and keys.
- Nothing tied to two named people: names come from settings, so the app could serve others later. No step requires linking an outside account. Typing an entry by hand always works.

## The app's rules file (CLAUDE.md)

Written on day one, kept current. Sections, in this order:

```
# <App name>

## Stack
<setup, host, database, how to run demo mode, how to run tests>

## Where things live
<one line per folder or module>

## Layout notes
<dated corrections from the user, in their words: - 13 Dec 26: "<their words>" -> <the rule it set>>

## Never
- Never merge without the user's word.
- Never change the live database without the user's OK.
- Never run AI over personal data except the exceptions below.
- Never rename a saved key.
- Never say it is live without checking the live site.

## AI exceptions
<none, or: date, exact use, limits, the test that proves the limit>

## Before saying done
<the commands: tests, type check, lint, build, repo_check.py, screens.mjs>
```

`repo_check.py` fails a rules file that lacks Stack, Never, or Before saying done.

## Build notes (source/BUILD.md)

One section per module, written as the module is built: its hook into the shell, its data shape, its verifier command, its tests, and its rules. A later session reads this before touching the module.
