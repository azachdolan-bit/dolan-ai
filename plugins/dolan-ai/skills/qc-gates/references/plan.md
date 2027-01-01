# Test a plan before it is drafted

Four rules and no template. A template gets filled in instead of thought about. In a test on 5 September 2026, a drafter with the four rules beat one with a long method and a worked example.

## 1. Assume it already failed

Not "what could go wrong." The thing has failed, in this plan's own terms, and you are writing the reasons.

- Event plan: a guest was hurt, or the event fell apart an hour in.
- Schedule: the week collapsed on Tuesday.
- Recommendation letter: the committee read it and learned nothing about the applicant.

Write three reasons or more **before** you look at a draft or build a list. Reasons written after rereading a draft only list what the draft already covers.

## 2. Ask what you cannot answer, and only that

A question earns its place by changing the plan. Never put the answer inside the question. "Roughly twelve guests?" gets twelve. "How many guests, from the invitation list?" gets the number. Ask what this request raises, not what a similar one usually raises.

## 3. Say what you assumed. Never say you covered the rest.

State what you did not know and had to fill in, and mark it in the plan so it cannot be used without being closed. Then stop. Never write that every gap is marked or that the list is complete, because the reader stops looking. Name the basis instead: "Checked against the venue's booking email."

## 4. Hand anything that gets signed to the red team

Give the `red-team` agent the draft, the standard, an exemplar if one exists, and nothing about how the draft was made. Use it on anything that can hurt someone, enter a permanent record, have legal or financial effect, or cannot be undone.

## The reply

One page at most, most serious first. Each reason names what fails, the words in the plan that let it, and the fix. Then the questions that would change the plan, then what you assumed. Say which one thing to fix first. Leave out the method.

## The script

`python3 <this skill's folder>/scripts/precision_check.py <draft> [--directive]` fails a claim of full coverage. It warns on long sentences, soft quantifiers, passives with no actor, hidden verbs, mixed modals, loose pronouns, undefined acronyms, "and/or", and vague deadlines. With `--directive`, for a document that tells someone what to do, wording that changes what the reader must do fails instead of warning. Text between `<!-- prescribed -->` and `<!-- /prescribed -->` is skipped, for wording a form or a rule fixes.
