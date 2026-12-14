# Simulated use and the findings file

## Contents

- Before the run
- The run
- Grading and rounds
- The findings file

## Before the run

1. Write the plan as a doc and get the user's OK on the cast, the depth (how many months), and the expected usage cost.
2. Fix the cast and their behavior in files before anything runs:
   - one character sheet per cast member: who they are, their goal, how often they open the app, their habits and limits;
   - a rulebook with every number the run uses (income, prices, how often each habit fires);
   - a sealed list of surprises (a lost phone, a yearly bill, a month away) drawn once from a recorded seed. Never redraw.
3. Pin the app version being tested.
4. Run one pilot: one cast member, two months. Fix the harness, not the app, then run the rest.

## The run

- Generate realistic daily data from the rulebook and drive the app through real sessions with the clock moved forward, on a throwaway copy.
- Keep a no-app twin for each cast member: the same life with no app. A finding is weighed against what doing nothing would have cost.
- Number every finding as it is seen. Keep them in one file.

## Grading and rounds

- **A**: seen on screen. It has a picture.
- **B**: something missing that the person needed.
- **C**: reasoned from the model, not seen.

Group the findings into themes, then into fix rounds: plainly wrong numbers first (no design decision needed), then rounds that need the user's choices. Mark each fix that needs a database change.

## The findings file

```json
{
  "app": "Book Club Shelf",
  "check": "persona walkthrough",
  "app_version": "shelf-2026-12-02-a",
  "seed": 4127,
  "cast": ["cast/glancer.md", "cast/organizer.md"],
  "not_tested": ["Push reminders: need a paid key in demo mode"],
  "findings": [
    {"id": "F1", "screen": "Home", "grade": "A", "seen_by": "The glancer",
     "what": "The next meeting date is below the fold on the small phone.",
     "picture": "_shots/home - iphone - light - first screen.png",
     "fix": "Move the date to the first line.", "fix_rank": 1, "needs": []}
  ]
}
```

- `check` is one of: page pass, persona walkthrough, simulated use, play-through, replay.
- `seed` and `cast` are required for simulated use.
- `picture` is a path relative to the findings file. Grade A needs one on disk.
- `fix_rank` orders the fixes, 1 first, each rank once. A finding with no fix leaves it out.
- `needs` may hold `database` and `decision`.
- A replay adds `status` to each finding: closed, still open, or new. Every finding of the prior file appears with its id.
