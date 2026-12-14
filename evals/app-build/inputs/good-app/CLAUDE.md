# Book Club Shelf

## Stack
Installable web app: plain HTML, CSS, and JavaScript, deployed from main. Demo mode runs with no keys. Tests: node source/tests/state.test.js.

## Where things live
- app.js: shared state, save and merge, navigation
- shelf.js: the reading list screen

## Layout notes
- 02 Dec 26: "Put the next meeting date at the top." -> the home screen opens with the next meeting.

## Never
- Never merge without the user's word.
- Never rename a saved key.
- Never say it is live without checking the live site.

## Before saying done
node source/tests/state.test.js, python3 repo_check.py ., screens.mjs at two phone sizes.
