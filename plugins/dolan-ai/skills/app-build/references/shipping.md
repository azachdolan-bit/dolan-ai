# Shipping

## Contents

- From branch to live
- When the host refuses a build
- Install text for the user's friends
- Host limits, as last checked

## From branch to live

1. Work on a new branch. One theme per pull request. Bundle small changes into one pull request so the daily build count lasts.
2. Before calling it ready: merge main into the branch, keep one file list for the service worker, set a fresh cache id, check syntax, rebuild, run the full test suite when a shared file changed, push. A change in one section has broken another.
3. Open the pull request with its preview link and the before and after screenshots. Ask.
4. Merge only at the user's word. "Merge" covers that pull request. "Merge all when done" covers the ones it names. When the tool you work in blocks a merge the user already asked for, put one choice per pull request in front of the user: merge and ship, or hold for review.
5. Say when the build started and about how long this app's builds take. Check the deployment on main reached Ready. Then run `live_check.py <live address> --expect <the new cache id or commit>`.
6. Tell the user in plain words: what changed, that saved data was not touched, and to close and reopen the app once.
7. Copy changed source, tests, and build notes to the project's shared folder when other work depends on them, and tell that work.

## When the host refuses a build

The free plan caps deployments per day across every project. When a production build is refused with a message to retry later, the merge did not go live. Say so plainly. Two ways forward, both at the user's word:

- Wait for the limit to reset, then trigger one deployment of main.
- Redeploy the preview the user already checked to production (the host's create deployment call with the production target and the preview's deployment id). The host's promote call refuses a preview.

## Install text for the user's friends

Ready to paste, plain words:

```
iPhone: open <address> in Safari. Tap the Share button, then Add to Home Screen, then Add. Open it from the new icon on your home screen.
Android: open <address> in Chrome. Tap the three dots menu, then Add to Home screen (or Install app). Open it from the new icon.
It updates itself. If it ever looks old, close it fully and open it again.
```

## Host limits, as last checked

Read 14 Dec 26 from Vercel's Hobby plan page: deployments per day, Hobby 100, Pro 6,000. Hobby function maximum duration 300 seconds. Limits change. Check the host's plan page before quoting one to the user, and update this line.
