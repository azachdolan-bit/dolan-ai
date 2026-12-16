#!/usr/bin/env python3
"""The writer writes. Checks that an edited passage is still the writer's own words.

The award, fitrep, and counseling tools coach: the writer drafts every sentence of the narrative and the tool
edits for grammar, length, and the order's rules. This script compares the edited passage with the writer's own
draft, as the writer typed it, and fails when the edit added substance the writer did not give.

Usage:  python3 edit_check.py --mine mine.txt --edited edited.txt [--facts facts.md] [--allow allow.txt]
            [--exemplars file.md ...]

  --mine       the writer's own text, exactly as typed, before any edit
  --edited     the edited passage the tool proposes
  --facts      the confirmed fact list (numbers and names of events the writer gave in the intake)
  --allow      words the form itself supplies, such as the manual's standard opening and closing sentences
  --exemplars  the tool's fictional exemplars; a run of six or more words lifted from one fails

Exit 0 = the edit stays the writer's (warnings allowed). Exit 1 when the edited passage:
  - carries a number that is in neither the writer's text nor the fact list
  - carries a judgment word (a superlative, an intensifier, a characterization) the writer did not write
  - adds more than 25 percent new content words (over 10 percent warns, and lists them)
  - rewrites one sentence: four or more new content words that are over half of that sentence's content words
  - carries a run of six or more words from an exemplar that the writer did not type
"""
import argparse
import re
import sys

STOP = set("""a an the and or but nor so yet of to in on at by for from with without within into onto over under
as is are was were be been being has have had do does did not no this that these those it its he she him her his hers
they them their theirs we us our you your i me my mine which who whom whose what when where why how than then there
here also each every all any both either neither more most less least such same other another one own only very can
could should would will shall may might must after before during while until since because if though although
up down out off about above below between through across against among per via upon""".split())

JUDGMENT = [
    "best", "greatest", "finest", "top", "outstanding", "exceptional", "exceptionally", "superb", "phenomenal",
    "incredible", "flawless", "perfect", "unmatched", "unparalleled", "epitome", "epitomizes", "tireless",
    "tirelessly", "selfless", "selflessly", "dedicated", "motivated", "enthusiastic", "enthusiastically",
    "invaluable", "instrumental", "pivotal", "vital", "critical", "crucial", "remarkable", "remarkably",
    "extraordinary", "superior", "superlative", "stellar", "elite", "exemplary", "impeccable", "unwavering",
    "relentless", "tremendous", "tremendously", "highest", "brilliant", "truly", "utmost", "always", "never",
    "lazy", "unreliable", "careless", "sloppy", "disrespectful", "unprofessional", "poor", "bad", "attitude",
    "significantly", "greatly", "highly", "extremely", "dramatically", "consistently",
]

WORD_NUMBERS = {
    "one": "1", "two": "2", "three": "3", "four": "4", "five": "5", "six": "6", "seven": "7", "eight": "8",
    "nine": "9", "ten": "10", "eleven": "11", "twelve": "12", "thirteen": "13", "fourteen": "14", "fifteen": "15",
    "sixteen": "16", "seventeen": "17", "eighteen": "18", "nineteen": "19", "twenty": "20", "thirty": "30",
    "forty": "40", "fifty": "50", "sixty": "60", "seventy": "70", "eighty": "80", "ninety": "90", "hundred": "100",
    "thousand": "1000", "half": "0.5", "dozen": "12",
}


def read(path):
    return open(path, encoding="utf-8").read() if path else ""


def words(text):
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", text.lower())


def stem(w):
    for suf in ("ings", "ing", "edly", "ed", "es", "s", "ly"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def numbers(text):
    out = set()
    for m in re.findall(r"\d[\d,]*(?:\.\d+)?", text):
        out.add(m.replace(",", "").rstrip("."))
    for w in words(text):
        if w in WORD_NUMBERS:
            out.add(WORD_NUMBERS[w])
    return out


def runs(text, k=6):
    w = words(text)
    return {" ".join(w[i:i + k]) for i in range(len(w) - k + 1)}


def main():
    ap = argparse.ArgumentParser(description="The writer writes: check an edit against the writer's own draft.")
    ap.add_argument("--mine", required=True)
    ap.add_argument("--edited", required=True)
    ap.add_argument("--facts")
    ap.add_argument("--allow")
    ap.add_argument("--exemplars", nargs="*", default=[])
    a = ap.parse_args()

    mine, edited, facts, allow = read(a.mine), read(a.edited), read(a.facts), read(a.allow)
    if not mine.strip():
        sys.exit("--mine is empty: the writer drafts first, then the tool edits")
    fails, warns = [], []

    given_nums = numbers(mine) | numbers(facts) | numbers(allow)
    new_nums = sorted(numbers(edited) - given_nums)
    if new_nums:
        fails.append(f"numbers the writer did not give: {', '.join(new_nums)}. Ask the writer for the number instead")

    mine_w = set(words(mine)) | set(words(allow))
    known = {stem(w) for w in mine_w | set(words(facts)) | set(words(allow))}
    judged = sorted({w for w in words(edited) if w in JUDGMENT and w not in mine_w})
    if judged:
        fails.append(f"judgment words the writer did not write: {', '.join(judged)}. Every judgment is the writer's")

    content = [w for w in words(edited) if w not in STOP and not w.isdigit()]
    new = [w for w in content if stem(w) not in known]
    share = len(new) / max(1, len(content))
    listed = ", ".join(sorted(set(new))[:25])
    if share > 0.25:
        fails.append(f"{len(new)} of {len(content)} content words are new ({share:.0%}): {listed}. "
                     "That is rewriting, not editing. Show the writer the problem and let them rewrite it")
    elif share > 0.10:
        warns.append(f"{len(new)} of {len(content)} content words are new ({share:.0%}): {listed}. "
                     "Confirm each one is grammar or a cut, never a new fact or judgment")

    for sent in re.split(r"(?<=[.!?])\s+|\n+", edited):
        sw = [w for w in words(sent) if w not in STOP and not w.isdigit()]
        sn = [w for w in sw if stem(w) not in known]
        if len(sn) >= 4 and len(sn) > len(sw) / 2:
            fails.append(f"a sentence was rewritten ({len(sn)} of {len(sw)} content words are new): "
                         f"\"{sent.strip()[:70]}\". Point to the sentence and let the writer rewrite it")

    for ex in a.exemplars:
        lifted = (runs(edited) & runs(read(ex))) - runs(mine)
        if lifted:
            fails.append(f"lifted from the exemplar {ex}: \"{sorted(lifted)[0]}\". Exemplars teach shape, never words")

    print(f"EDIT CHECK: {a.edited} against the writer's {a.mine}")
    print(f"  {len(words(mine))} words written, {len(words(edited))} words after the edit, "
          f"{len(new)} new content words")
    for w in warns:
        print(f"  WARN  {w}")
    for f in fails:
        print(f"  FAIL  {f}")
    if not warns and not fails:
        print("  clean: the edit stays the writer's")
    print(f"  -> {len(fails)} failures, {len(warns)} warnings")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
