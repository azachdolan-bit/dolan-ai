---
name: think
description: >
  Applies four rules that survived a blind test: assume the product already failed and write the
  reasons before drafting, ask only the questions whose answers change the product, never claim to
  have covered what was not checked, and hand anything that gets signed or submitted to a blind
  reviewer. Use when the user says "think this through", "what am I missing", "red team this",
  "check my thinking", or before any product that can hurt someone, enter a permanent record, or
  decide something that cannot be undone.
metadata:
  version: "0.1.0"
---

# Think

This method used to be larger. It carried an estimate written before drafting, six formal passes
before delivery, ten named tripwires, and tailoring by product type. It was tested against itself on
5 September 2026 and most of it lost.

Two drafters built the same product from the same request. One worked from the full method and a
worked example. One had neither. A blind reviewer chose the second. The first reproduced the
example's questions, never asked the obvious question the request raised, invented twenty five
details, and then told the reader in writing that every gap was marked.

A template gets filled in instead of thought about. What is left is four rules and no template.
Each one either produces something a person reads or checks the product against something outside
this session. Nothing here asks the model to review its own work, which supplies no signal.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## 1. Assume it already failed, before you draft

Not "what could go wrong." The thing has failed, in this product's own terms, and you are writing
the reasons.

- Event plan: a guest was hurt, or the event fell apart an hour in.
- Grant application: the panel scored it last and their notes said why.
- Schedule: the week collapsed on Tuesday.
- Recommendation letter: the committee read it and learned nothing about the applicant.

Three reasons minimum, written **before** you look at a draft or build a list. The order is the
whole mechanism. Reasons written after rereading a draft are a list of what the draft already
covers. In the test this was the one part that earned its keep. It is why one draft caught fatigue
on the drive home after a two day event, which the other left as a named step with nothing under it.

## 2. Ask what you cannot answer, and only that

A question earns its place by changing the product. If the answer would not change what you write,
do not ask it.

Never put the answer inside the question. "Roughly twelve guests?" gets twelve. "How many guests,
from the invitation list?" gets the number. A question that carries a candidate answer produces
that answer.

Ask the question this request raises, not the question a similar product usually raises. The test's
clearest failure was a drafter that asked three questions borrowed from an example, never asked
what a table named in the request referred to, and built five of fourteen items on its own guess.

## 3. Say what you assumed. Never say you covered the rest.

State what you did not know and had to fill in, and mark it in the product itself so it cannot be
used without being closed.

Then stop. Do not write that every gap is marked, that all assumptions are listed, or that anything
is otherwise complete. No pass anywhere establishes that, and the claim is worse than silence,
because the reader stops looking. `scripts/precision_check.py` fails a product that makes the claim.

The honest form names its own basis: "Checked against the venue's booking email" rather than
"everything not listed is confirmed." "The assumptions I noticed" rather than "the assumptions."

## 4. Hand anything that gets signed to the red team

Give the `red-team` agent the draft, the standard, an exemplar if one exists, and nothing about how
the draft was made. It reports findings with evidence and never scores.

This is the only rule here that brings in a signal from outside the session. Use it on any product
that can hurt someone, enter a permanent record, have legal or financial effect, or decide something
that cannot be undone.

## The script

Run `scripts/precision_check.py <draft> [--directive]`.

- It fails a coverage claim in any product.
- It warns on center embedding, sentences past the plain language target (average 15 to 20 words,
  none past 40), paragraphs past 150 words or eight sentences, soft quantifiers, passives with no
  actor, hidden verbs, mixed modals, loose pronouns, undefined acronyms, "and/or", and vague
  deadlines.
- With `--directive`, for a document that tells someone what to do, ambiguity that changes what the
  reader must do fails instead of warning.
- Text between `<!-- prescribed -->` and `<!-- /prescribed -->` is skipped, for wording a form or a
  rule fixes.

## What this does not do

It does not make the answer more likely to be right. Structured technique tested on fifty working
analysts moved accuracy from 33 to 36 percent. It does not supply a fact or decide anything. Where a
shortcut was taken, name it in the delivery.
