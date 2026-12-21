#!/usr/bin/env python3
"""Build the edited copy from a numbered change list, and stop any change that touches a fact.

Usage:  python3 apply_edits.py --original draft.md --edits edits.md --out edited.md [--reject 3,7]

The edited copy is the writer's draft with the accepted changes and nothing else: this script makes it, so a
change that is not on the list cannot be in it. The original is never written to.

The change list, one block for each change, in the order they apply:

  ## 1
  Before: <words copied from the draft, enough of them to be found once>
  After: <the new words, or (cut)>
  Why: <the reason> [ED-2]

  ## 2
  Move: <words copied from the draft>
  Ahead of: <the words they go in front of>
  Why: <the reason> [ED-1]

  ## 3
  Break before: <the words that start a new paragraph>
  Why: <the reason> [ED-4]

An open question can be marked in the copy with [CONFIRM: 8 or 9?], and nowhere else can new words carry a fact.

Two optional lines, each shown to the user as a warning:
  Drops: <every number, date, or name the change takes out of the draft>
  Same meaning: <why a changed not, may, should, or must still says the same thing>

A "## Questions" part and anything else that is not a numbered block is left alone.

Exit 0 = every accepted change applied (warnings allowed) and --out written. Exit 1, with nothing written, when a change:
  - quotes words that are not in the draft, or that appear more than once
  - adds a number, a name, or a judgment word the writer did not give, or drops one without a Drops line
  - changes a not, a may, a should, or a must with no Same meaning line
  - touches words inside quotation marks, carries a dash, or is a rewrite and not an edit
  - names no rule ID, or one that references/rules.md does not carry
  - cannot stand when another change is undone, because the user undoes changes by number
"""
import argparse
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.join(HERE, "..", "references", "rules.md")

STOP = set("""a an the and or but nor so yet of to in on at by for from with without within into onto over under
as is are was were be been being has have had do does did not no this that these those it its he she him her his hers
they them their theirs we us our you your i me my mine which who whom whose what when where why how than then there
here also each every all any both either neither more most less least such same other another one own only very can
could should would will shall may might must after before during while until since because if though although
up down out off about above below between through across against among per via upon""".split())
# Everyday words an edit may bring in: they replace a longer word and carry no fact.
PLAIN = set("""use used help helps start started begin began end ended stop get got give gave make made made need needs
want wants ask asks show shows tell told try tried send sent buy bought find found hold held keep kept let think
believe meet met run ran set go went come came take took put work works enough many few some several now later soon
near next last first second then thing people way time change part lack still affect affects whether""".split())
# Words a wordy phrase leaves behind when it is cut
FILLER = set("""wanted reach reaching regard regards reference know determined due fact however moreover personal opinion
prior order period purpose event currently basically actually please note advised able regarding pertaining subsequent""".split())
JUDGMENT = set("""best greatest finest outstanding exceptional exceptionally superb phenomenal incredible flawless
flawlessly perfect perfectly unmatched unparalleled tireless tirelessly selfless selflessly dedicated motivated
invaluable instrumental pivotal vital critical crucial essential remarkable remarkably extraordinary superior stellar
elite exemplary impeccable unwavering relentless tremendous tremendously brilliant truly utmost significant
significantly greatly highly extremely dramatically consistently severe severely serious seriously urgent urgently
unacceptable poor careless lazy unprofessional major robust key clearly obviously successful successfully effective
effectively immediately always""".split())
WORD_NUMBERS = {w: str(i) for i, w in enumerate("zero one two three four five six seven eight nine ten eleven twelve "
                "thirteen fourteen fifteen sixteen seventeen eighteen nineteen twenty".split())}
WORD_NUMBERS.update(thirty="30", forty="40", fifty="50", sixty="60", seventy="70", eighty="80", ninety="90",
                    hundred="100", thousand="1000", half="0.5", dozen="12", twice="2")
del WORD_NUMBERS["one"]  # "one" is a pronoun as often as a count
MONTHS = "jan feb mar apr may jun jul aug sep oct nov dec".split()
FULL_MONTHS = "january february march april may june july august september october november december".split()
NEGATIVE = r"\b(?:not|no|never|none|nobody|nothing|neither|nor|without|cannot|unless|except|\w+n't)\b"
FORCE = {
    "must": r"\b(?:must|shall|required|requires?|needs?|ha(?:s|ve) to|mandatory)\b",
    "should": r"\b(?:should|ought|recommend(?:s|ed)?)\b",
    "may": r"\b(?:may|might|could|possibl[ey]|probabl[ey]|likely|about|approximately|estimated?|appears?|seems?)\b",
}


def flat(s):
    return s.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")


def words(s):
    return re.findall(r"[a-z0-9]+(?:'[a-z]+)?", flat(s).lower())


def stem(w):
    w = re.sub(r"'s$", "", w)
    for suf in ("ings", "ing", "edly", "ed", "es", "s", "ly", "e"):
        if len(w) > len(suf) + 2 and w.endswith(suf):
            return w[: -len(suf)]
    return w


def numbers(s):
    """The facts in digits: counts, dates, and times, with the ways Marines write the same one made equal."""
    s = flat(s)
    out = set()

    def clock(m):
        h, mi, half = int(m.group(1)), int(m.group(2) or 0), (m.group(3) or "").lower()
        h = h % 12 + 12 if half.startswith("p") else (h % 12 if half else h)
        out.add(f"{h:02d}{mi:02d}")
        return " "

    s = re.sub(r"\b(\d{1,2}):(\d{2})(?:\s*([ap])\.?m\b\.?)?", clock, s, flags=re.I)
    s = re.sub(r"\b(\d{1,2})()\s*([ap])\.?m\b\.?", clock, s, flags=re.I)

    def year(m):
        out.add("20" + m.group(2) if len(m.group(2)) == 2 else m.group(2))
        return m.group(1)

    s = re.sub(r"(\b\d{1,2}\s+(?:%s)[a-z]*\.?),?\s+(\d{4}|\d{2})\b" % "|".join(MONTHS), year, s, flags=re.I)
    for m in re.findall(r"\d[\d,]*(?:\.\d+)?", s):
        v = m.replace(",", "").rstrip(".")
        out.add(v if len(v) == 4 and v[0] == "0" else (v.lstrip("0") or "0"))
    for w in words(s):
        if w in WORD_NUMBERS:
            out.add(WORD_NUMBERS[w])
    return out


def month(w):
    """The month a word names, long or short, so Mar and March are one fact."""
    w = w.lower()
    return w[:3] if w in MONTHS or w in FULL_MONTHS or w == "sept" else None


def names(s, known):
    """Capitalized words that do not open a sentence, plus acronyms, that the draft never uses."""
    out, dated = [], {month(k) for k in known} - {None}
    for m in re.finditer(r"[A-Z][A-Za-z'.-]*", flat(s)):
        w = re.sub(r"'s$", "", m.group(0).rstrip(".'-"))
        opens = not s[:m.start()].strip() or re.search(r"[.!?:]\s*$|\n\s*$", s[:m.start()])
        if w.lower() in known or stem(w.lower()) in known or w in ("I", "I'm", "I've", "OK") or month(w) in dated:
            continue
        if opens and not (w.isupper() and len(w) > 1):
            continue
        out.append(w)
    return sorted(set(out))


def stands_for(short, new):
    """True when the new words write out a short form: SUP to supply, RSO to range safety officer."""
    w, a = words(new), short.lower()
    return any(x.startswith(a) and len(x) > len(a) for x in w) or a in "".join(x[0] for x in w if x not in ("and", "of", "the", "for")) and len(a) > 1


def quoted(s):
    return re.findall(r'"([^"\n]+)"', flat(s))


def find(text, piece):
    toks = [re.escape(x) for x in flat(piece).split()]
    if not toks:
        return []
    return list(re.finditer(r"(?<!\w)" + r"\s+".join(toks) + r"(?!\w)", flat(text)))


def force(s):
    return {k for k, pat in FORCE.items() if re.search(pat, flat(s), re.I)}


def parse(text):
    blocks, cur, field = [], None, None
    for ln in text.splitlines():
        h = re.match(r"^##\s+(.*)$", ln)
        if h:
            n = re.match(r"^(\d+)\b", h.group(1))
            cur, field = ({"n": int(n.group(1))} if n else None), None
            if cur:
                blocks.append(cur)
            continue
        if cur is None:
            continue
        f = re.match(r"^(Before|After|Why|Move|Ahead of|Break before|Drops|Same meaning):\s?(.*)$", ln)
        if f:
            field = f.group(1).lower()
            cur[field] = f.group(2)
        elif field:
            cur[field] += "\n" + ln
    return [{k: v.strip() if isinstance(v, str) else v for k, v in b.items()} for b in blocks]


def build(original, edits, reject):
    """Apply every change that is not rejected, in order. Returns the text, the failures, and the warnings."""
    text, fails, warns = original, [], []
    known = {w for w in words(original)} | {stem(w) for w in words(original)}
    given = numbers(original)
    for e in edits:
        n = e["n"]
        if n in reject:
            continue
        if "break before" in e:
            hits = find(text, e["break before"])
            if len(hits) != 1:
                fails.append(f"change {n}: Break before \"{e['break before'][:60]}\" is in the draft {len(hits)} times, and it must be there once")
                continue
            text = text[:hits[0].start()].rstrip() + "\n\n" + text[hits[0].start():]
            continue
        moving = "move" in e
        src = e.get("move") if moving else e.get("before")
        if not src or (moving and not e.get("ahead of")) or (not moving and "after" not in e):
            fails.append(f"change {n}: needs Before and After, or Move and Ahead of")
            continue
        hits = find(text, src)
        if len(hits) != 1:
            fails.append(f"change {n}: \"{src[:60]}\" is " + ("not in the draft as it stands at this change. Copy the writer's words exactly"
                         if not hits else f"there {len(hits)} times. Quote more of the sentence"))
            continue
        s, t = hits[0].span()
        old = text[s:t]
        if moving:
            rest = text[:s].rstrip(" ") + (" " if text[:s].strip() and not text[:s].endswith("\n") and text[t:t + 1] not in ("\n", "") else "") + text[t:].lstrip(" ")
            to = find(rest, e["ahead of"])
            if len(to) != 1:
                fails.append(f"change {n}: Ahead of \"{e['ahead of'][:60]}\" is in the draft {len(to)} times, and it must be there once")
                continue
            text = re.sub(r"\n{3,}", "\n\n", rest[:to[0].start()] + old + " " + rest[to[0].start():])
            continue

        new = "" if e["after"].lower() in ("(cut)", "") else e["after"]
        put, asked = new, re.findall(r"\[CONFIRM: [^\]]+\]", new)
        for q in asked:  # a question to the user, not a claim, so it is not read as one
            new = " ".join(new.replace(q, " ").split())
            warns.append(f"change {n}: leaves {q} in the copy. The user closes it before sending")
        whole = text[text.rfind("\n", 0, s) + 1:(text + "\n").index("\n", t)]
        capitals = re.sub(r"(?i)^\s*subj(?:ect)?\s*:", "", whole).isupper()
        drops, same = e.get("drops", ""), e.get("same meaning", "")
        # Words in quotation marks belong to whoever is quoted
        line = text[text.rfind("\n", 0, s) + 1:s]
        inside = flat(line).count('"') % 2 == 1
        if inside or any(q not in quoted(new) for q in quoted(old) if new):
            fails.append(f"change {n}: edits words inside quotation marks. A quote stays as it was said or printed [ED-X8]")
        if re.search("[\u2013\u2014]", new):
            fails.append(f"change {n}: puts a dash in. Use a period, a comma, or two sentences [ED-X5]")
        # Facts in
        extra = sorted(numbers(new) - given)
        if extra:
            fails.append(f"change {n}: {', '.join(extra)} is a number the writer did not give. Ask for it instead [ED-X1]")
        body, spelled = new, []
        for m in re.finditer(r"((?:[A-Za-z-]+\s+){1,8})\(([A-Z][A-Za-z&-]*[A-Z])s?\)", new):
            if m.group(2).lower() in known:
                k = len(re.findall("[A-Z]", m.group(2)))
                exp = " ".join(m.group(1).split()[-(k + 2):])
                spelled.append(f"{exp} ({m.group(2)})")
                body = body.replace(m.group(0), " ")
        for x in spelled:
            warns.append(f"change {n}: spells out an acronym: {x}. Confirm those are the right words")
        body_names = names(body, known)
        if body_names and capitals:
            warns.append(f"change {n}: rewords an all capitals line, where a name looks like any other word. Confirm these: {', '.join(body_names)}")
        elif body_names:
            fails.append(f"change {n}: {', '.join(body_names)} is a name the writer did not give. Ask for it instead [ED-X1]")
        judged = sorted({w for w in words(body) if w in JUDGMENT and w not in known})
        if judged:
            fails.append(f"change {n}: {', '.join(judged)} is a judgment the writer did not make [ED-X1]")
        # Facts out
        left = text[:s] + new + text[t:]
        gone = sorted(x for x in numbers(old) - numbers(left) if x not in numbers(drops))
        lost = [w for w in names(old, {stem(w) for w in words(left)} | set(words(left))) if w.lower() not in words(drops)
                and w.lower() not in ("subject", "subj")]
        for w in [w for w in lost if new and len(w) > 1 and w.isupper() and stands_for(w, new)]:
            lost.remove(w)
            if not spelled:
                warns.append(f"change {n}: writes out {w}. Confirm those are the right words")
        if lost and capitals and new:
            warns.append(f"change {n}: takes {', '.join(lost)} out of an all capitals line. Confirm the reader still knows the topic")
            lost = []
        labels = set(re.findall(r"<([A-Z][A-Z ]*\d*)>", old)) - set(re.findall(r"<([A-Z][A-Z ]*\d*)>", left))
        gone += sorted(x for x in labels if x.lower() not in drops.lower())
        if gone or lost:
            fails.append(f"change {n}: drops {', '.join(gone + lost)}. Keep it, or name it on a Drops line so the user sees it [ED-X1]")
        if drops:
            warns.append(f"change {n}: takes out {drops}. The user decides whether the reader needs it")
        # The same kind of fact in, another one out: 1 Mar to 8 Mar, or one label for another
        tag = r"<([A-Z][A-Z ]*\d*)>"
        a_in = numbers(re.sub(tag, " ", new)) - numbers(re.sub(tag, " ", old)) | set(re.findall(tag, new)) - set(re.findall(tag, old))
        a_out = numbers(re.sub(tag, " ", old)) - numbers(re.sub(tag, " ", new)) | set(re.findall(tag, old)) - set(re.findall(tag, new))
        a_in -= set(extra)
        if a_in and a_out:
            fails.append(f"change {n}: swaps {', '.join(sorted(a_out))} for {', '.join(sorted(a_in))}. A fact is not the tool's to change. Ask the user which is right [ED-X1]")
        elif a_in:
            warns.append(f"change {n}: brings {', '.join(sorted(a_in))} in from another part of the draft. Confirm it means the same thing here")
        kept = {stem(w) for w in words(left)}
        cut = [w for w in dict.fromkeys(words(old)) if w not in STOP and w not in PLAIN and w not in FILLER and len(w) > 1 and not w[0].isdigit() and stem(w) not in kept]
        if len(cut) >= 3:
            warns.append(f"change {n}: these words are now nowhere in the copy: {', '.join(cut)}. If they told the reader something, say so in the change table")
        # Who did it
        doer = r"\b(we|i|they|he|she)\b"
        if new and not re.match(r"request\b", old, re.I) and re.search(r"\b(?:is|are|was|were|be|been)\s+(?:(?!required|needed|located|supposed)\w+ed|\w+en|found|held|made|done|sent|kept|left)\b", old, re.I) and not re.search(r"\bby\b", old) \
                and re.search(doer, new, re.I) and not re.search(doer, old, re.I) and not re.search(r"\b(?:my|our)\b", old, re.I) and not same:
            fails.append(f"change {n}: says who did it, and the draft does not. Ask the user who, or show where the draft says so on a Same meaning line [ED-X2]")
        m = re.match(r"(?:the|a|an|our|his|her|their)\s+([a-z-]+)", new, re.I)
        if m and stem(m.group(1).lower()) not in {stem(w) for w in words(old)}:
            warns.append(f"change {n}: the sentence now opens with \"{m.group(0)}\", and the writer's did not. Confirm that is who or what it is about")
        # Meaning
        if new:
            bent = []
            if len(re.findall(NEGATIVE, flat(old), re.I)) != len(re.findall(NEGATIVE, flat(new), re.I)):
                bent.append("a not, no, or unless")
            if force(old) != force(new):
                bent.append(f"how firm it is ({', '.join(sorted(force(old))) or 'plain statement'} to {', '.join(sorted(force(new))) or 'plain statement'})")
            if bent and not same:
                fails.append(f"change {n}: says something else. It changes {' and '.join(bent)}. Put the word back, or say why it means the same on a Same meaning line [ED-X1]")
            elif bent:
                warns.append(f"change {n}: changes {' and '.join(bent)}. The reason given: {same}")
            fresh = [w for w in words(body) if w not in STOP and not w[0].isdigit() and stem(w) not in known and w not in known and w not in PLAIN
                     and w not in WORD_NUMBERS and not (month(w) and month(w) in {month(k) for k in known})]
            content = [w for w in words(body) if w not in STOP]
            if len(fresh) >= 4 and len(fresh) > len(content) / 2:
                fails.append(f"change {n}: a rewrite, not an edit ({len(fresh)} of {len(content)} content words are new: {', '.join(fresh[:8])}). Fix the writer's sentence, or ask the question")
            elif fresh and not (capitals and body_names):
                warns.append(f"change {n}: new words: {', '.join(sorted(set(fresh)))}. Confirm none of them adds a fact")
        head, tail = text[:s], text[t:]
        if not new:
            tail = tail.lstrip(" ") if (not head or head[-1] in " \n") else tail
            opens = not head.strip() or re.search(r"[.!?:]\s*$|\n\s*$", head)
            if opens and tail[:1].islower():
                tail = tail[:1].upper() + tail[1:]
        text = head + put + tail
    return text, fails, warns


def main():
    ap = argparse.ArgumentParser(description="Apply a numbered change list to a draft, and keep every fact.")
    ap.add_argument("--original", required=True)
    ap.add_argument("--edits", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--reject", default="", help="change numbers to leave out, such as 3,7")
    a = ap.parse_args()
    if os.path.abspath(a.out) == os.path.abspath(a.original):
        print("  FAIL  --out is the original. The original is never written to. Name a new file")
        return 1
    original = open(a.original, encoding="utf-8").read()
    edits = parse(open(a.edits, encoding="utf-8").read())
    ids = set(re.findall(r"^- \*\*\[(ED-X?\d+)\]", open(RULES, encoding="utf-8").read(), re.M))
    fails, warns = [], []
    if not edits:
        fails.append("the change list has no numbered change. Each one opens with ## and its number")
    nums = [e["n"] for e in edits]
    for n in sorted({n for n in nums if nums.count(n) > 1}):
        fails.append(f"two changes carry the number {n}. The user rejects by number, so each number is used once")
    reject = {int(x) for x in re.findall(r"\d+", a.reject)}
    for n in sorted(reject - set(nums)):
        fails.append(f"--reject {n}: no change carries that number")

    for e in edits:
        cites = re.findall(r"\[(ED-[^\]]+)\]", e.get("why", ""))
        if not cites:
            fails.append(f"change {e['n']}: Why names no rule. End it with a rule ID such as [ED-2] from references/rules.md")
        fails += [f"change {e['n']}: {c} is not in references/rules.md" for c in cites if c not in ids]
    text, f, w = build(original, edits, reject)
    fails += f
    warns += w
    if not fails and not reject:
        # The user undoes a change by its number, so every other change has to work without it
        for n in nums:
            for x in build(original, edits, {n})[1]:
                fails.append(f"{x.split(':')[0]} fails when change {n} is undone, so the user could not undo change {n} alone. Make them one change, or quote words that change {n} does not touch")

    print(f"APPLY EDITS: {a.original}")
    print(f"  {len(edits)} changes listed, {len(reject & set(nums))} rejected, {len(words(original))} words before, {len(words(text))} words after")
    for w in warns:
        print(f"  WARN  {w}")
    for f in fails:
        print(f"  FAIL  {f}")
    if fails:
        print(f"  -> {len(fails)} failures. Nothing was written")
        return 1
    with open(a.out, "w", encoding="utf-8") as fh:
        fh.write(text)
    print(f"  -> written to {a.out}. It is the writer's draft with the accepted changes and nothing else")
    return 0


if __name__ == "__main__":
    sys.exit(main())
