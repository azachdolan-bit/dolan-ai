#!/usr/bin/env python3
"""Scan a draft against the rules in references/rules.md. Each flag names its rule, and the rule's own words follow.

Usage:  python3 style_scan.py <draft.md|draft.txt>

FIX   breaks a rule as written.
LOOK  may break one. A person reads it and decides: a passive can be right, and rank can be the word meant.

The scan finds candidates. It does not read for sense, order, or whether the sentence is true, and it never says a
draft is good. Words inside quotation marks are skipped, because they are not the writer's to change.

Exit 0 = no FIX (LOOK lines allowed). Exit 1 = at least one FIX.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
RULES = os.path.join(HERE, "..", "references", "rules.md")

LONG = {
    "in order to": "to", "prior to": "before", "subsequent to": "after", "utilize": "use", "utilized": "used",
    "utilizes": "uses", "utilizing": "using", "utilization": "use", "commence": "start", "commenced": "started", "terminate": "end",
    "facilitate": "help", "in the event that": "if", "due to the fact that": "because", "at this point in time": "now",
    "at this time": "now", "for the purpose of": "to", "in the near future": "soon, or the date",
    "with regard to": "about", "with regards to": "about", "in regards to": "about", "in reference to": "about",
    "pertaining to": "about", "a number of": "some, or the number", "the majority of": "most", "is able to": "can",
    "are able to": "can", "has the ability to": "can", "in accordance with": "by, or keep it when you cite an order",
    "in addition to": "besides", "on a daily basis": "daily", "on a weekly basis": "weekly", "until such time as": "until",
    "in conjunction with": "with", "endeavor": "try", "ascertain": "find out", "expedite": "speed up", "it was found that": "cut",
    "it is important to note that": "cut", "please be advised that": "cut", "the purpose of this email is to": "cut",
    "be advised that": "cut", "conduct an inspection of": "inspect", "make a decision": "decide", "provide assistance": "help",
}
REDUNDANT = ["thorough and complete", "considered opinion", "true facts", "true fact", "my own personal", "loyal devotion"]
# The same class as the supplement's examples, but not named there, so a person decides
REDUNDANT_TOO = ["past history", "end result", "final outcome", "advance planning", "each and every",
             "completely finished", "close proximity", "first and foremost", "past experience", "general consensus", "future plans"]
CLICHE = ["at the end of the day", "low hanging fruit", "think outside the box", "move the needle", "circle back", "tip of the spear",
          "hit the ground running", "all hands on deck", "boots on the ground", "going forward", "low-hanging fruit"]
IRREGULAR = """found held made given taken sent kept left lost told shown written known done seen built paid met led brought
bought taught caught put set read cut hit run driven drawn broken chosen begun flown worn sworn torn issued""".split()
NOT_PASSIVE = "interested tired located scheduled concerned committed qualified united based used limited".split()
WRONG = {  # the word on the page is misspelled: FIX
    r"\balot\b": "a lot, or the number", r"\b(?:should|could|would|must) of\b": "have, not of", r"\brecieve": "receive",
    r"\bseperat": "separate", r"\bdefinately\b": "definitely", r"\boccured\b": "occurred", r"\buntill\b": "until",
    r"\baccomodat": "accommodate", r"\bsargent\b": "sergeant", r"\bequiptment\b": "equipment", r"\bmaintainance\b": "maintenance",
}
MIXED = {  # a real word, and maybe not the one meant: LOOK
    r"\b(?:not|to|will|would|can|could|may|might|should|did|does|do) effect\b": "is affect the word meant?",
    r"\b(?:an|the|no|any|little) affect\b": "is effect the word meant?",
    r"\bwho's\b": "it means who is. Is whose the word meant?",
    r"\bmoral\b(?! (?:courage|code|character|obligation|duty|standard|compass|conduct))": "is morale the word meant?",
    r"\bit's\b(?= (?:own|crew|driver|owner|condition|location))": "it means it is. Is its the word meant?",
    r"\bloose\b(?= (?:a|the|any|gear|time|points))": "is lose the word meant?",
}
SMALL = "A AN AND AS AT BY FOR FROM IN IS NO NOT OF ON OR THE TO UP WITH".split()  # never an acronym in a line of capitals
COMMON = "USMC U.S. US USA CO XO HQMC DOD FY POC OK AM PM ID TV PDF".split()


def rules():
    return dict(re.findall(r"^- \*\*\[(ED-X?\d+)\]\*\* ([^\n]*)", open(RULES, encoding="utf-8").read(), re.M))


def main():
    if len(sys.argv) != 2 or not os.path.isfile(sys.argv[1]):
        print(__doc__)
        return 2
    raw = open(sys.argv[1], encoding="utf-8").read()
    text = raw.replace("\u201c", '"').replace("\u201d", '"').replace("\u2019", "'").replace("\u2018", "'")
    text = re.sub(r'"[^"\n]*"', lambda m: " " * len(m.group(0)), text)  # quoted words are skipped, places kept
    R, out, seen = rules(), [], set()

    def flag(level, pos, ident, what):
        key = (ident, what.lower())
        if key not in seen:
            seen.add(key)
            out.append((text.count("\n", 0, pos) + 1, level, ident, what))

    def each(pat, level, ident, say, flags=re.I):
        for m in re.finditer(pat, text, flags):
            flag(level, m.start(), ident, say(m))

    # Words
    for w, plain in LONG.items():
        each(r"\b" + re.escape(w) + r"\b", "LOOK" if w == "in accordance with" else "FIX", "ED-10", lambda m, p=plain: f"\"{m.group(0)}\": {p}")
    for w in REDUNDANT:
        each(r"\b" + re.escape(w) + r"\b", "FIX", "ED-32", lambda m: f"\"{m.group(0)}\" says it twice")
    for w in REDUNDANT_TOO:
        each(r"\b" + re.escape(w) + r"\b", "LOOK", "ED-32", lambda m: f"\"{m.group(0)}\" may say it twice")
    for w in CLICHE:
        each(r"\b" + re.escape(w) + r"\b", "LOOK", "ED-11", lambda m: f"\"{m.group(0)}\" is a stock phrase")
    each(r"\bshall\b", "FIX", "ED-50", lambda m: "\"shall\": must for a duty, will for the future")
    each(r"(?:^|(?<=[.!?]\s))(However|Moreover|Meanwhile)\b", "LOOK", "ED-28", lambda m: f"a sentence opens with \"{m.group(1)}\"", re.M)
    each(r"\bto (?:quickly|fully|better|properly|immediately|effectively|successfully|completely|clearly|safely|carefully) [a-z]+\b", "LOOK", "ED-30", lambda m: f"\"{m.group(0)}\" splits the verb")

    # Errors
    for pat, say in WRONG.items():
        each(pat, "FIX", "ED-5", lambda m, p=say: f"\"{m.group(0)}\": {p}")
    for pat, say in MIXED.items():
        each(pat, "LOOK", "ED-5", lambda m, p=say: f"\"{m.group(0)}\": {p}")
    each(r"(?:\ba|(?:^|(?<=[.!?]\s))A)\s+(?!(?:uni|us[eu]|[Ee]u|once\b|one\b|ut[ei]|ubiq|ura|U))[aeiouAEIO][\w-]*", "FIX", "ED-5", lambda m: f"\"{m.group(0)}\": an before a vowel sound", re.M)
    each(r"\ban\s+(?:[bcdfgjklmnpqrstvwyz][a-z]|unit|use|[Ee]uro|one\b)[\w-]*", "FIX", "ED-5", lambda m: f"\"{m.group(0)}\": a before a consonant sound", 0)

    # Marine Corps conventions
    each(r"\bmarines?\b(?! (?:life|biolog|science|layer|animal))", "FIX", "ED-20", lambda m: f"\"{m.group(0)}\" takes a capital M", 0)
    each(r"\b(\d*(?:2nd|3rd))\s+(?=Marine|Battalion|Bn|Platoon|Plt|Company|Squad|Regiment|Division|MarDiv|MAW|MLG|LAR|LAAD|Bde|Brigade)", "FIX", "ED-23", lambda m: f"\"{m.group(1)}\" for a unit is \"{m.group(1)[:-2]}d\"")
    each(r"\b(?:won|winning|wins)\b[^.\n]{0,40}\b(?:medal|award|commendation|NAM|decoration|citation|certificate)\b", "FIX", "ED-27", lambda m: f"\"{m.group(0)}\": received, or was awarded")
    each(r"\brank\b", "LOOK", "ED-26", lambda m: "\"rank\": is grade the word meant?")
    each(r"\bthe US\b(?! [A-Z])", "FIX", "ED-25", lambda m: "\"US\" as a noun is spelled out", 0)
    each(r"\b\d{1,2}(?::\d{2})?\s*[ap]\.?m\b\.?", "FIX", "ED-43", lambda m: f"\"{m.group(0)}\" in four digit military time, unless the reader is a civilian")
    each(r"\b\d{1,2}:\d{2}\b(?!\s*[ap]\.?m)", "FIX", "ED-43", lambda m: f"\"{m.group(0)}\": no colon in military time")
    each(r"\b(?:he or she|he/she|his/her|his or her|s/he|manned|manpower)\b", "LOOK", "ED-41", lambda m: f"\"{m.group(0)}\": is there a neutral way to say it?")

    # Acronyms
    body = text
    subj = re.search(r"^(?:Subj(?:ect)?)\s*:\s*(.+)$", text, re.M | re.I)
    if subj:
        line = subj.group(1)
        if line.upper() != line:
            short = re.findall(r"\b[A-Z][A-Z&-]*[A-Z]\b", line)
        else:  # an all capitals subject hides its acronyms: look for clipped words and for ones the text also uses
            short = [w for w in re.findall(r"\b[A-Z&-]{2,}\b", line) if w not in SMALL and (len(w) <= 6 and not re.search(r"[AEIOU]", w[1:]))
                     or w in ("SUP", "MAINT", "COORD", "ADMIN", "LOG", "OPS", "INFO", "REQ", "TNG", "MTG") or w not in SMALL and re.search(r"\b" + w + r"\b", text[subj.end():])]
        for w in dict.fromkeys(short):
            flag("FIX", subj.start(), "ED-13", f"\"{w}\" is shortened in the subject line")
        body = text[:subj.start()] + " " * (subj.end() - subj.start()) + text[subj.end():]
    for m in re.finditer(r"\b\d{1,2} (?:(?:Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sept?|Oct|Nov|Dec)\b\.?(?: \d{4}| \d{2}\b)?|(?:%s) \d{2}\b(?!\d))" % "January|February|March|April|May|June|July|August|September|October|November|December", body):
        flag("LOOK", m.start(), "ED-42", f"\"{m.group(0)}\": in the text, the month is spelled out and the year has four digits")
    body = re.sub(r"<[A-Z][A-Z ]*\d*>|\[CONFIRM: [^\]]*\]", lambda m: " " * len(m.group(0)), body)  # a label such as <LAST> or the tool's own marker is not an acronym
    for w in dict.fromkeys(re.findall(r"\b[A-Z][A-Z&]*[A-Z]\b", body)):
        if w in COMMON or len(w) < 2:
            continue
        uses = [m.start() for m in re.finditer(r"\b" + re.escape(w) + r"\b", body)]
        spelled = re.search(r"[a-z]\s+\(" + re.escape(w) + r"s?\)", body)
        if not spelled and len(uses) == 1:
            flag("FIX", uses[0], "ED-12", f"\"{w}\" is used once and never spelled out, so write the words and drop the short form")
        elif not spelled:
            flag("FIX", uses[0], "ED-12", f"\"{w}\" is never spelled out")
        elif len(uses) == 1:
            flag("FIX", uses[0], "ED-12", f"\"{w}\" is spelled out and never used again, so the short form is not needed")

    # Sentences
    for m in re.finditer(r"[^.!?\n]+(?:[.!?](?=\s|$)|\n|$)", body):
        sent = m.group(0).strip()
        n = len(re.findall(r"[A-Za-z0-9']+", sent))
        lead = " ".join(sent.split()[:6])
        if n > 25:
            flag("FIX" if n > 40 else "LOOK", m.start(), "ED-3", f"{n} words in one sentence: \"{lead}...\"")
        p = re.search(r"\b(?:is|are|was|were|be|been|being)\s+(?:not\s+|also\s+|then\s+)?(\w+ed|" + "|".join(IRREGULAR) + r")\b(.*)", sent, re.I)
        if p and p.group(1).lower() not in NOT_PASSIVE:
            if re.match(r"[^.]*?\bby\s+(?:(?!noon|the end|close|then|\d)|(?=\d+(?:st|nd|rd|th|d)\s+[A-Z]))\w+", p.group(2)):
                flag("LOOK", m.start() , "ED-2", f"passive, and it names who: \"{sent[:70]}\"")
            else:
                flag("LOOK", m.start(), "ED-2] [ED-X2", f"passive with no one named, so ask who: \"{sent[:70]}\"")
    for para in re.finditer(r"(?:[^\n]+\n?)+", body):
        n = len(para.group(0).split())
        if n > 120:
            flag("LOOK", para.start(), "ED-4", f"a paragraph of {n} words: \"{' '.join(para.group(0).split()[:6])}...\"")

    out.sort()
    print(f"STYLE SCAN: {sys.argv[1]}")
    for line, level, ident, what in out:
        print(f"  {level:<5} line {line}  {' '.join(what.split())} [{ident}]")
    if out:
        print("\n  The rules, in their own words:")
        for ident in sorted({i for o in out for i in o[2].split("] [")}, key=lambda x: (len(x), x)):
            print(f"  {ident}: {R[ident]}")
    fixes = sum(1 for o in out if o[1] == "FIX")
    print(f"  -> {fixes} to fix, {len(out) - fixes} to look at. The scan does not read for sense, order, or truth")
    return 1 if fixes else 0


if __name__ == "__main__":
    sys.exit(main())
