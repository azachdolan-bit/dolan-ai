# A situation, or several orders at once

Use this when the user gives facts and asks what to do ("my corporal missed his return date"), asks one pointed question of a long order, or hands over two or more orders that cover one thing. The answer is a decision and a list of actions, not a summary of the orders.

## 1. Pin the question

Write down, for yourself: the question in one line, every fact the user gave, and today's date and hour. Names are not needed. "Him", "the corporal", or `<LAST>` is enough.

## 2. Stack the orders

```
python3 <this skill's folder>/scripts/order_scan.py stack <order> <order> ...
python3 <this skill's folder>/scripts/order_scan.py find "extension|45 days" <order> ...
```

`stack` puts them newest first and lists each line that changes, suspends, restores, or keeps something. `find` pulls every line on the point out of a long order, with its page. Then read those paragraphs in full, with the ones above and below.

- **The newest order controls only what it names** [RO-X8]. "Except for the changes below" means the rest of the older one stands, so a rule can come half from each. A change can itself be changed: follow the chain to the end.
- **An order can change without saying so.** The script finds words such as "changed" and "rescinded". It cannot see a new number for an old rule (60 days where the order says 90). Run `find` on the deciding word or number in every order, and compare.
- **A suspended rule that was later restored** is back on the newer order's terms, not the old ones. Look for a new approver, a new form, and a new limit.
- **A special rule governs its own case** over the general one in the same order. When the two name different approvers, quote both and tell the user to use the higher one until someone confirms.
- A message that changes an order before the order is reissued: follow it, and say in one line that the order's text has not caught up. Quote [RO-11] only when the user has to pick between them.
- A unit's order against a higher one: [RO-15]. Two that conflict with no later word: [RO-X4] and [RO-X5].
- **An order that is cited and not in hand** may hold the deciding rule. Look for it (`library`, `marine-regs`, marines.mil). When you cannot find it, say which question it leaves open.

## 3. Walk the facts through the rules

Take each test in the order's own sequence and write three things: the test, what this case shows, and the result.

- **Measure and round the way the order says before you compare.** Then show the numbers. Dates and days go through `order_scan.py count`. Add `--inclusive` when the first day counts, as with leave.
- **Check the limit, then the exception, then the exception's own condition.** An extra allowance often needs a score, a grade, or a period of its own.
- **Look for what excuses a duty, and the time allowed after.** Light duty, deployment, leave, or an exemption often stops the clock, and a set period starts when it ends.
- **"May" is allowed, not automatic.** Say who decides, whether they can hand it down, and what they look at.
- **Find the weak point.** One fact usually sinks the case or saves it. Name it early, and say what proof would settle it.
- **A fact the user did not give is asked, never filled in** [RO-X9]. Answer now, with a line for each way it could go.
- A time limit counts from an event. Say which event and what hour you used. When it has run out, that is the first line [RO-X3].

## 4. Turn it into actions

Each step has who does it, by when, and the paragraph that says so. Put them in the order they have to happen.

- **A danger to life comes first,** before any paperwork, and even where the order lists it later.
- **Protect people and evidence early,** before leave or a holiday scatters them: who is separated from whom, who is told not to retaliate or ask questions, what is saved.
- **Walk the course you recommend to its end,** not only its first step: reviews, reports up, notices to each person, appeals, and what an extension takes. Give the other course a line or two.
- **Talk to the person who knows the most right away** (the roommate, the clerk who returned the package), before the steps that depend on what they say.
- Start the step that waits on someone else (a doctor, a general officer, a class) on day one.
- Give the exact words, code, or number when the order says what to write or enter, and the common wrong entry to avoid.
- Say what not to do when the old rule, or a natural first move, would be wrong now.
- Name what proves each fact the approver will question (an LES, a printout, a denied request), and who gets it.
- **Give the way ahead when the answer is no or not yet.** List every other route the orders give, not only the nearest one, then the smaller ask that would pass (fewer days, a later date).
- Say who can sign each paper. When a lower signature is enough, say so.
- Mark a step, a number, or a rule from outside the orders in hand as such, with where it came from. "My suggestion" is enough for your own advice.

## 5. The reply

About 450 words, and 550 at most, words to send included. When it runs long, cut quotes and explanation first, never a step.

1. **First line:** the answer. "Yes, if", "No", or "You are late on the first step". Then who decides and the first deadline.
2. **How it works out:** three to six short lines or a small table, with only the tests that decide it, the numbers shown, and the paragraph after each. For a long order, add the page. Quote only the words the answer turns on.
3. **Do this, in order:** the numbered steps.
4. **The words to send or say:** the text, call, or request for the first step that needs one, in a `>` block, with blanks for what you do not know. Every reply has one. For a missing or hurting Marine it is the call for help, and a text to the Marine.
5. **What would change this:** the weak point, any fact to confirm, and the way ahead if it goes the other way.
6. **No longer the rule:** one line, only when the user may still be going by an older order.
7. **What you did not see:** one line, and whether you looked for a later change. When the list you searched is old, give the date it stops.

For several people, give each one a short block: the answer in bold, the rule, who signs, and the next step. No table. The numbered steps then hold only what covers more than one of them.

In an emergency, skip parts 2, 6, and the debrief offer.

**Check it** with every order named, and what the user said in `notes.md`:

```
python3 <this skill's folder>/scripts/read_check.py reply.md <order> <order> ... --situation --notes notes.md [--today YYYY-MM-DD]
```

It fails a quote credited to the wrong order, a paragraph a newer order changed that is given as the rule, and a date nobody gave. It cannot tell whether you applied the rule to the facts correctly, so walk step 3 a second time against the paragraphs before you send.
