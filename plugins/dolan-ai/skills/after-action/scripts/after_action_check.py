#!/usr/bin/env python3
"""Check an after action report (aar.md).

Usage:  python3 after_action_check.py aar.md [--sections "Planned,What happened,Sustain,Improve"] [--names <file>] [--allow <kinds>] [--label]
  --sections   the exemplar's own headings, in that order, when the report follows an approved exemplar
               instead of the fallback shape. Every test runs on the mapped sections, at any heading level.
  --names      a file of the people in this event, one per line, kept on the user's computer. Each one is blocked.
  --allow      blocked content kinds the event itself is about, comma separated (for a wine tasting fundraiser,
               "substance"). Kinds: family or personal, money trouble, substance, complaint or investigation.
               Health is always allowed for event counts. ID, card, and account numbers and contact details never are.
  --label      the rules file says to label assisted work. The report must carry the line.
Fails (exit 1): a missing section, no observation lines, an Improve row without a fix, an owner by role, and a
date, a fix that is a topic, a name, blocked content, a dash, a missing label.
Warns: an observation with no time or no number, a Planned section with no number, an incomplete or empty
Sustain row, a Sustain or Improve row that traces to no observation in What happened, a judgment about a
person, a word from the strike list.
The name checks catch common forms only. The user reads the rest.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_checks import blocked_hits, dashes, name_hits, numbers, strike_hits, words  # noqa: E402

LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
TOPIC_FIX = r"^(?:improve|better|more|increase|enhance)\b"
NO_OWNER = r"^(?:tbd|tba|n/?a|unknown|someone|anyone|everyone|all|us|we|the group|the team|volunteers?)\.?$"
TIME = r"\b\d{3,4}\b|\b\d{1,2}:\d{2}\s*(?:[ap]\.?m\.?)?|\b\d{1,2}\s*[ap]\.?m\b|\b\d{1,2} [A-Z][a-z]+ \d{4}\b|\b[A-Z][a-z]+ \d{1,2}\b"
JUDGE = r"\b(?:was|were|is|seemed|got)\s+(?:very\s+|really\s+)?(?:careless|lazy|rude|incompetent|unprofessional|unreliable|sloppy|disorganized|useless|difficult|great|amazing|a star|the best|the problem)\b"
NEVER_ALLOW = {"ID number pattern", "card number", "account or ID number", "email address", "phone number", "titled name"}
STOP = set("""that this with from were have been when what which while their there then than into over under
about after before during because they them your ours also only each every some such more most less""".split())


def section(text, name, any_level=False):
    h = r"#{1,6} " if any_level else r"## "
    m = re.search(r"^" + h + re.escape(name) + r"\s*$(.*?)(?=^" + h + r"|\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def content_words(t):
    return {w.rstrip("s") for w in re.findall(r"[a-z]{4,}", t.lower()) if w not in STOP}


def nums(t):
    return set(x.strip("$%").replace(",", "") for x in numbers(t))


def traces(cell, wh_nums, wh_words):
    """A row traces when it shares a number and a word with What happened, or two words."""
    shared_words = len(content_words(cell) & wh_words)
    return (bool(nums(cell) & wh_nums) and shared_words >= 1) or shared_words >= 2


def take(args, flag, n=1):
    if flag not in args:
        return None
    i = args.index(flag)
    if i + n >= len(args) + (0 if n else 1):
        sys.exit(__doc__)
    val = args[i + 1] if n else True
    del args[i:i + 1 + n]
    return val


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    args = sys.argv[1:]
    names, mapped = ["Planned", "What happened", "Sustain", "Improve"], False
    s = take(args, "--sections")
    if s is not None:
        names = [x.strip() for x in s.split(",")]
        mapped = True
        if len(names) != 4 or not all(names):
            sys.exit("--sections takes four headings: Planned, What happened, Sustain, Improve, in that order")
    nf = take(args, "--names")
    people = [ln.strip() for ln in open(nf, encoding="utf-8") if ln.strip() and not ln.startswith("#")] if nf else []
    label = bool(take(args, "--label", 0))
    allow = {"health"} | {x.strip() for x in (take(args, "--allow") or "").split(",") if x.strip()}
    bad_allow = allow & NEVER_ALLOW
    if bad_allow:
        sys.exit("--allow cannot release " + ", ".join(sorted(bad_allow)))
    if len(args) != 1:
        sys.exit(__doc__)
    path = args[0]
    text = open(path, encoding="utf-8").read()
    sec = dict(zip(("Planned", "What happened", "Sustain", "Improve"), names))
    fails, warns = [], []
    for k, h in sec.items():
        if section(text, h, mapped) is None:
            fails.append(f"missing section: {h}" + (f" (mapped to {k})" if mapped else ""))
    wh = section(text, sec["What happened"], mapped) or ""
    obs = [ln for ln in wh.splitlines() if ln.strip().startswith("-")]
    if not obs and mapped:
        obs = [ln for ln in wh.splitlines() if ln.strip() and not ln.lstrip().startswith("#")]
    if not obs:
        fails.append(f"{sec['What happened']} has no observation lines (- <time>: <fact with a number>)")
    for ln in obs:
        if not re.search(TIME, ln):
            warns.append(f"observation without a time: {ln.strip()[:50]}")
        if len(numbers(ln)) < 2:
            warns.append(f"observation without a number beyond the time: {ln.strip()[:50]}")
    if len(numbers(section(text, sec["Planned"], mapped) or "")) < 1:
        warns.append(f"{sec['Planned']} carries no number (people, supplies, hours, budget)")
    wh_nums, wh_words = nums(wh), content_words(wh)
    for name, cols in (("Sustain", 3), ("Improve", 4)):
        body = section(text, sec[name], mapped) or ""
        rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in body.splitlines()
                if r.strip().startswith("|") and not re.match(r"^\|\s*-", r.strip()) and "Observation" not in r]
        if not rows:
            warns.append(f"{name} has no rows")
        for r in rows:
            incomplete = len(r) < cols or any(not c for c in r[:cols])
            if incomplete:
                (fails if name == "Improve" else warns).append(f"{name} row incomplete: {' | '.join(r)[:60]}")
            if name == "Improve" and len(r) >= 2 and re.match(TOPIC_FIX, r[1].strip(), re.I):
                fails.append(f"Improve fix is a topic, not a change: '{r[1][:40]}'")
            if name == "Improve" and len(r) >= 3 and r[2] and re.match(NO_OWNER, r[2].strip(), re.I):
                fails.append(f"Improve row has no owner by role: '{r[2]}'")
            if name == "Improve" and len(r) >= 4 and r[3] and not re.search(r"\d", r[3]):
                fails.append(f"Improve row has no date: '{r[3]}'")
            if r and r[0] and not traces(r[0], wh_nums, wh_words):
                warns.append(f"{name} row traces to no observation in {sec['What happened']}: '{r[0][:50]}'")
    for h in blocked_hits(text, allow=tuple(allow)):
        fails.append(f"blocked content: {h}")
    for h in name_hits(text, people):
        fails.append(f"a name appears in the report, {h}. Roles only")
    m = re.search(JUDGE, text, re.I)
    if m:
        warns.append(f"a judgment about a person ('{m.group(0)}'). State what happened, not what someone is")
    for w in strike_hits(text):
        warns.append(f"strike list: '{w}'")
    if dashes(text):
        fails.append("em or en dash present")
    if label and LABEL not in text:
        fails.append(f"the rules file says to label assisted work and the report has no assisted work line: \"{LABEL}\"")
    print(f"AAR CHECK: {path}  {len(obs)} observations, {words(text)} words")
    for w in warns:
        print(f"  WARN  {w}")
    for f in fails:
        print(f"  FAIL  {f}")
    if not warns and not fails:
        print("  clean")
    print(f"  -> {len(fails)} failures, {len(warns)} warnings")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
