#!/usr/bin/env python3
"""Content check for a thank-you note or letter, against references/standard.md and the user's notes.

Usage:  python3 thanks_check.py <note.md|note.txt|spec.json> --source <notes file> [--source <file>]... [--no-count]

  note.md or note.txt  the note form: salutation, body paragraphs separated by blank lines, close, name.
                       A first line that is the assisted work label is skipped.
  spec.json            the letter form: the letter skill's spec. The paragraphs are the body. The recipient,
                       salutation, and cc lines are checked for labels and names.
  --source             the user's notes, the rules file, and the request saved as text when it carries facts.
  --no-count           the user gave no number for the act. The count rule is skipped and the output says so.

What it cannot see: whether a number belongs to the right noun, and a name that opens a sentence. Read for both.

Fails: no thanks, no sentence with "you" as the subject of an act, no count (a date, a time, or a year is not
a count), a number, month, weekday, or mid-sentence capitalized word that appears nowhere in the sources, a
number the notes give only as uncertain, an approximate number stated exactly, praise of a trait, a recipient
or salutation with no label, a dash, a malformed label or a bracketed placeholder, the wrong paragraph count.
Warns: an act sentence the script cannot confirm, no day or date, inflated or stock words, thanks said more
than twice or missing from the first or last paragraph, a last paragraph of one sentence, a request, a hedge or
apology, more about the writer than the person, a period of service, a health, family, or money detail, a
British spelling, length.
Exit 0 = no failures (warnings allowed), 1 = failures.
"""
import json
import re
import sys

LABEL_LINE = "Drafted with AI assistance (Dolan AI). The author owns the words."
MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]
MON_ABBR = {"Jan": 0, "Feb": 1, "Mar": 2, "Apr": 3, "Jun": 5, "Jul": 6, "Aug": 7, "Sep": 8, "Sept": 8, "Oct": 9,
            "Nov": 10, "Dec": 11}
DAYS = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
DAY_ABBR = {"Mon": 0, "Tue": 1, "Tues": 1, "Wed": 2, "Thu": 3, "Thur": 3, "Thurs": 3, "Fri": 4, "Sat": 5, "Sun": 6}
UNITS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
         "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
         "seventeen": 17, "eighteen": 18, "nineteen": 19, "dozen": 12}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
SMALL = {"one": 1, **{k: v for k, v in UNITS.items() if v < 10}}
APPROX = r"(?:about|around|roughly|approximately|nearly|almost|more than|close to|~)"
UNSURE = re.compile(r"\b(?:not sure|i think|i guess|maybe|need to check|to confirm|unconfirmed|or so)\b|\?", re.I)

THANKS = re.compile(r"\b(?:thank|thanks|thankful|grateful|gratitude|appreciat\w*)\b", re.I)
IRREGULAR = ("took|ran|kept|made|gave|built|rebuilt|taught|led|wrote|came|drove|caught|found|brought|did|held|met|"
             "put|set|stood|spent|won|sold|bought|got|went|read|saw|told|knew|began|rode|swept|cut|fed|hung|lent|lit|"
             "paid|sent|spoke|split|stuck|swam|threw|understood|woke|overcame|undertook|oversaw|dealt|chose|shut|"
             "dug|drew|flew|grew|hid|hit|laid|left|lost|meant|rang|rose|sang|sank|shook|shot|slid|sought|spun|stole|"
             "struck|swore|tore|wove|wound|beat|bore|broke|forgave|froze|gave up|let|quit|redid|remade|retook|"
             "rewrote|sewed|showed|sat|picked")
NOT_ED = ("deserved|seemed|appeared|wanted|needed|liked|loved|hoped|wished|noticed|mattered|indeed|need|exceed|"
          "proceed|succeed|feed|seed|speed|deed|bleed|breed|freed|agreed|guaranteed")
AUX = r"(?:'ve|'d| have| had| also| then| still| even| quietly| personally| each| both| all| once| again)*"
YOU_DID = re.compile(rf"\byou{AUX}\s+(?!(?:{NOT_ED})\b)(?:\w+ed|{IRREGULAR})\b", re.I)
YOU_START = re.compile(r"(?:^|[.!?]\s+)You\s+(?!(?:are|were|is|'re|will|would|could|should|can|may|might|must|"
                       r"deserve|deserved|know|knew|seem|seemed|make me|made me|always|never)\b)[a-z]+", re.M)
WHEN = re.compile(r"\b(?:" + "|".join(MONTHS + DAYS) + r")s?\b|\b(?:yesterday|today|tonight|tomorrow|this (?:morning|"
                  r"afternoon|evening|week|weekend|month)|last (?:week|weekend|night|month|spring|summer|fall|winter)|"
                  r"weekend|week of|that (?:morning|afternoon|evening|night|week|weekend|day))\b|\b\d{1,2}/\d{1,2}\b", re.I)
DATE_NUM = re.compile(r"\b(?:" + "|".join(MONTHS + list(MON_ABBR)) + r")\.? \d{1,2}(?:st|nd|rd|th)?(?:,? \d{4})?"
                      r"(?: (?:to|and|through|or) \d{1,2}(?:st|nd|rd|th)?)?|\b\d{1,2}/\d{1,2}(?:/\d{2,4})?\b|"
                      r"\b\d{4}-\d{2}-\d{2}\b|\b(?:19|20)\d{2}\b|\b\d{1,2}(?::\d{2})? ?(?:a\.m\.|p\.m\.|am|pm)(?![a-z])",
                      re.I)
STRIKE = ["amazing", "awesome", "incredible", "incredibly", "outstanding", "exceptional", "exceptionally", "superb",
          "phenomenal", "fantastic", "extraordinary", "stellar", "superstar", "rock star", "rockstar", "hero", "MVP",
          "above and beyond", "went the extra mile", "tireless", "tirelessly", "invaluable", "instrumental", "pivotal",
          "truly", "utmost", "sincerest", "heartfelt", "from the bottom of my heart", "words cannot express",
          "hard work", "dedication", "unsung", "second to none", "best ever"]
STOCK = ["couldn't have done it without you", "could not have done it without you", "could not have gotten through",
         "couldn't have gotten through", "you made it look easy", "team player", "you rock", "means the world",
         "can't thank you enough", "cannot thank you enough", "in good hands"]
TRAIT = re.compile(r"\byou(?:'re| are)\s+(?:so |such an? |a |an |the |truly |really |just )*(?:amazing|awesome|great|"
                   r"wonderful|best|star|rock ?star|incredible|brilliant|natural|talented|gifted|fantastic|greatest|gem|"
                   r"irreplaceable|indispensable|treasure|lifesaver|life saver|godsend)\b|\bthank you for your "
                   r"(?:reliability|flexibility|generosity|kindness|dedication|professionalism|positivity|attitude|"
                   r"commitment|hard work)\b", re.I)
ASK = ["keep up the", "keep it up", "going forward", "i hope you will", "i hope you'll", "look forward to more",
       "next time", "can you", "could you", "would you", "please continue", "i'd love for you to", "i expect",
       "i'm counting on", "i am counting on"]
HEDGE = ["i just wanted", "just a quick note", "i know this is", "this may sound", "i'm not good at", "i am not good at",
         "i am writing to", "i'm writing to", "i wanted to take a moment", "on behalf of"]
APOLOGY = ["sorry this is late", "sorry for the delay", "sorry it took", "apologize for the delay", "belated"]
SERVICE = re.compile(r"\b(?:all year|over the (?:past|last) (?:year|months|few months)|throughout the year|"
                     r"during your time|your (?:entire )?tenure|everything you (?:have done|do|did))\b", re.I)
PERSONAL = re.compile(r"\b(?:sick|ill|illness|knee|injur\w*|surgery|hospital\w*|chemo\w*|cancer|doctor|medical|"
                      r"diagnos\w*|pregnan\w*|therap\w*|medication|kid|kids'? (?:was|were) sick|child(?:ren)?|son|"
                      r"daughter|mom|dad|mother|father|parents?|husband|wife|spouse|family|divorce\w*|funeral|grief|"
                      r"passed away|debt|paycheck|money (?:trouble|problems))\b", re.I)
BRITISH = [a + b for a, b in (("colo", "ur"), ("organi", "sation"), ("organi", "sed"), ("cent", "re"), ("recogni", "se"),
           ("behavio", "ur"), ("favo", "ur"), ("labe", "lled"), ("catalo", "gue"), ("program", "me"), ("practi", "se"),
           ("travel", "led"), ("cancel", "led"), ("neighbo", "ur"), ("neighbo", "urs"))]
LABEL = re.compile(r"<[A-Z][A-Z0-9_']*>")
SKIP_CAPS = {"I", "I'm", "I've", "I'd", "I'll", "OK", "Thank", "Thanks", "Dear", "Mr", "Ms", "Mrs", "Dr", "Mx", "Miss"}


def num_words(t):
    out = []
    words = re.findall(r"[a-z]+", t.lower())
    i = 0
    while i < len(words):
        w = words[i]
        if w in TENS:
            v = TENS[w]
            if i + 1 < len(words) and words[i + 1] in SMALL:
                v += SMALL[words[i + 1]]
                i += 1
            out.append(str(v))
        elif w in UNITS:
            out.append(str(UNITS[w]))
        elif w == "both" and i + 1 < len(words) and words[i + 1] == "of":
            out.append("2")
        elif w == "hundred":
            out.append("100")
        i += 1
    return out


def norm_numbers(text):
    """Every number in the text, digits and number words, as strings."""
    t = re.sub(r"<[^<>]*>", " ", text)
    out = {m.group(0).replace(",", "").rstrip(".") for m in re.finditer(r"\d[\d,]*(?:\.\d+)?", t)}
    return out | set(num_words(t))


def counts(text):
    """Numbers that are not part of a date, a time, or a year."""
    return norm_numbers(DATE_NUM.sub(" ", text))


def months_days(text):
    found = set()
    for m in MONTHS:
        if re.search(rf"\b{m}\b", text):
            found.add(m)
    for a, i in MON_ABBR.items():
        if re.search(rf"\b{a}\b\.?", text):
            found.add(MONTHS[i])
    for d in DAYS:
        if re.search(rf"\b{d}s?\b", text):
            found.add(d)
    for a, i in DAY_ABBR.items():
        if re.search(rf"\b{a}\b\.?", text):
            found.add(DAYS[i])
    for m in re.finditer(r"\b(\d{1,2})/(\d{1,2})(?:/\d{2,4})?\b|\b\d{4}-(\d{2})-\d{2}\b", text):
        k = int(m.group(1) or m.group(3))
        if 1 <= k <= 12:
            found.add(MONTHS[k - 1])
    return found


def source_marks(src):
    """Numbers whose every mention in the sources is on an uncertain line, or comes after an approximation word."""
    unsure, approx, sure = set(), set(), set()
    for line in src.splitlines():
        nums = norm_numbers(line)
        if UNSURE.search(line):
            unsure |= nums
        else:
            sure |= nums
        for m in re.finditer(rf"\b{APPROX}\s+(\d[\d,]*|[a-z]+(?: [a-z]+)?)", line, re.I):
            approx |= norm_numbers(m.group(1))
    exact = set()
    for line in src.splitlines():
        stripped = re.sub(rf"\b{APPROX}\s+(?:\d[\d,]*|[a-z]+(?: [a-z]+)?)", " ", line, flags=re.I)
        if not UNSURE.search(line):
            exact |= norm_numbers(stripped)
    return unsure - sure, approx - exact


def sentences(paras):
    out = []
    for p in paras:
        out += [s for s in re.split(r"(?<=[.!?])\s+", p.strip()) if s]
    return out


def caps_terms(paras):
    """Capitalized words that are not the first word of a sentence, labels, months, or weekdays."""
    terms = []
    for s in sentences(paras):
        toks = re.findall(r"[A-Za-z][A-Za-z'\-]*", LABEL.sub(" ", s))
        for t in toks[1:]:
            base = re.sub(r"'s$", "", t)
            if not base[0].isupper() or base in SKIP_CAPS:
                continue
            if base in MONTHS or base in DAYS or base.rstrip("s") in DAYS or base in MON_ABBR or base in DAY_ABBR:
                continue
            terms.append(base)
    return terms


def flat(p):
    if isinstance(p, dict):
        return " ".join([p.get("text", "")] + list(p.get("bullets", [])))
    return str(p)


def strings(x):
    """Every string value in a spec, for the label, placeholder, and dash checks."""
    if isinstance(x, str):
        return [x]
    if isinstance(x, dict):
        return [s for v in x.values() for s in strings(v)]
    if isinstance(x, list):
        return [s for v in x for s in strings(v)]
    return []


def clean(t):
    return t.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')


def read_target(path):
    """Return (form, body paragraphs, whole text, heading lines that must carry a label, other heading lines)."""
    if path.lower().endswith(".json"):
        spec = json.load(open(path, encoding="utf-8"))
        paras = [clean(flat(p)) for p in spec.get("paragraphs", []) if flat(p).strip()]
        rec = spec.get("recipient") or [""]
        must = [("recipient", clean(rec[0])), ("salutation", clean(spec.get("salutation", "")))]
        other = [clean(x) for x in list(spec.get("cc", [])) + list(rec[1:])]
        return "letter", paras, clean("\n".join(strings(spec))), must, other
    text = clean(open(path, encoding="utf-8").read())
    lines = text.splitlines()
    if lines and lines[0].strip() == LABEL_LINE:
        text = "\n".join(lines[1:])
    blocks = [b.strip() for b in re.split(r"\n\s*\n", text) if b.strip()]
    must = []
    if blocks and "\n" not in blocks[0] and len(blocks[0].split()) <= 6 and blocks[0].rstrip().endswith((",", ":")):
        must = [("salutation", blocks[0])]
        blocks = blocks[1:]
    # the close: the last block whose first line is two to four words ending in a comma, and the name after it
    for k in range(len(blocks) - 1, -1, -1):
        first = blocks[k].splitlines()[0].strip()
        if first.endswith(",") and len(first.split()) <= 4 and not re.search(r"[.!?]", first):
            blocks = blocks[:k]
            break
    else:
        if blocks and len(blocks[-1].split()) <= 4 and not re.search(r"[.!?]", blocks[-1]):
            blocks = blocks[:-1]
    return "note", [" ".join(b.split()) for b in blocks], text, must, []


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("--"):
        sys.exit(__doc__)
    path, sources, no_count = a[0], [], False
    i = 1
    while i < len(a):
        if a[i] == "--source" and i + 1 < len(a):
            sources.append(a[i + 1])
            i += 2
        elif a[i] == "--no-count":
            no_count = True
            i += 1
        else:
            i += 1
    form, paras, whole, must, other = read_target(path)
    body = " ".join(paras)
    low = body.lower()
    fails, warns = [], []

    # structure
    lo, hi = (2, 4) if form == "letter" else (1, 3)
    if not lo <= len(paras) <= hi:
        fails.append(f"{len(paras)} body paragraphs. A {form} carries {lo} to {hi}: the act and the thanks, what the "
                     "person did and what it made possible, and the thanks again")
    wc = len(body.split())
    limit = 250 if form == "letter" else 150
    if wc > limit:
        warns.append(f"{wc} words, over {limit} for a {form}. Cut to the acts and their effect")

    # the act, the count, the thanks
    thanks = THANKS.findall(body)
    if not thanks:
        fails.append("no thanks. Say thank you plainly, for the specific act")
    else:
        if len(thanks) > 2:
            warns.append(f"thanks said {len(thanks)} times. Twice: in the first paragraph and in the last")
        if paras and not THANKS.search(paras[0]):
            warns.append("the thanks is not in the first paragraph. Name the act and say thank you first")
        if len(paras) > 1 and not THANKS.search(paras[-1]):
            warns.append("the last paragraph carries no second thanks")
    for sn in sentences(paras[-1:]) if len(paras) > 1 else []:
        if THANKS.search(sn) and sn.count(",") >= 2 and re.search(r",? and ", sn):
            warns.append("the second thanks recaps a list. Say one plain sentence about the whole")
            break
    if len(paras) > 1 and len(sentences(paras[-1:])) < 2:
        warns.append("the last paragraph is one sentence. Give it two or three: what it made possible, and the thanks")
    if not YOU_DID.search(body):
        if YOU_START.search(body):
            warns.append("could not confirm a sentence with 'you' as the subject of a past tense act. Read for one")
        else:
            fails.append("no sentence names what the person did with 'you' as the subject and a past tense verb "
                         "(you opened, you trained, you brought)")
    if not counts(body):
        if no_count:
            warns.append("no count, run with --no-count: the user gave no number. Say so in the reply")
        else:
            fails.append("no count. A date, a time, or a year is not a count. Give the effect with a number the user "
                         "gave (how many, how long), or run with --no-count when the user gave none")
    if not WHEN.search(body):
        warns.append("no day or date. Say when the act happened")

    # labels in the heading
    for where, line in must:
        if line and not LABEL.search(line):
            fails.append(f"the {where} carries no label: {line!r}. The person is a label until substitute.py")

    # facts against the sources
    if sources:
        src = clean("\n".join(open(s, encoding="utf-8").read() for s in sources))
        src_nums, src_md = norm_numbers(src), months_days(src)
        unsure, approx = source_marks(src)
        for n in sorted(norm_numbers(body) - src_nums, key=lambda x: float(x)):
            fails.append(f"the number {n} is not in the notes. Use only the user's numbers, never an estimate")
        for n in sorted((norm_numbers(body) & unsure), key=lambda x: float(x)):
            fails.append(f"the notes give {n} only as uncertain. Ask the user, add the answer to the notes, or cut it")
        for n in sorted(approx, key=lambda x: float(x)):
            for m in re.finditer(r"(?<![\d.])" + re.escape(n) + r"(?![\d])", body):
                before = body[max(0, m.start() - 25):m.start()].lower()
                if not re.search(rf"\b{APPROX}\s*$", before):
                    fails.append(f"the notes give {n} as approximate and the {form} states it exactly. Keep 'about'")
                    break
        for md in sorted(months_days(body) - src_md):
            fails.append(f"{md} is not in the notes. Every month and weekday comes from the user")
        seen = set()
        for t in caps_terms(paras + other):
            if t not in seen and not re.search(r"(?<![A-Za-z])" + re.escape(t.lower()) + r"(?![A-Za-z])", src.lower()):
                seen.add(t)
                fails.append(f"'{t}' is not in the sources. A name of a place, group, or event comes from the user")
    else:
        warns.append("no --source given. Numbers, dates, and names were not checked against the notes")

    # the words
    for w in STRIKE:
        if re.search(r"(?<![A-Za-z])" + re.escape(w.lower()) + r"(?![A-Za-z])", low):
            warns.append(f"inflated or generic word '{w}'. Name what the person did instead")
    for w in STOCK:
        if w in low:
            warns.append(f"stock line '{w}'. It fits any person. Say what this one did")
    m = TRAIT.search(body)
    if m:
        fails.append(f"praises a trait, not the act: '{m.group(0)}'. Name what the person did")
    for w in ASK:
        if re.search(r"\b" + re.escape(w) + r"\b", low):
            warns.append(f"'{w}': a thank-you asks for nothing. Cut it")
    for w in HEDGE:
        if w in low:
            warns.append(f"hedge or throat clearing '{w}'. Say thank you directly")
    for w in APOLOGY:
        if w in low:
            warns.append(f"apology '{w}'. Leave it out and send it")
    me = len(re.findall(r"\b(?:i|me|my|mine|myself)\b", low))
    you = len(re.findall(r"\b(?:you|your|yours|yourself)\b", low))
    if me > you:
        warns.append(f"reads as about the writer ({me} I, me, or my against {you} you or your). Praise what the person did")
    m = SERVICE.search(body)
    if m:
        warns.append(f"'{m.group(0)}' reads as a period of service. A thank-you names one event")
    m = PERSONAL.search(body)
    if m:
        warns.append(f"health, family, or money detail ('{m.group(0)}'). Cut it unless it is the act itself")
    for b in BRITISH:
        if re.search(rf"\b{b}\b", low):
            warns.append(f"British spelling '{b}'")

    # typography and labels
    if re.search("[–—]", whole) or re.search(r"\s-\s|--", body):
        fails.append("a dash. Rewrite the sentence, do not swap in a colon")
    for x in sorted(set(re.findall(r"<[^<>\s][^<>]*>", whole)) - set(LABEL.findall(whole))):
        fails.append(f"label {x} is not capitals, digits, and underscores inside angle brackets. substitute.py will not find it")
    for x in sorted(set(re.findall(r"\[[^\]]+\]", whole))):
        fails.append(f"bracketed text {x}. A placeholder never ships")

    print(f"THANKS CHECK: {path}  {form}, {len(paras)} body paragraphs, {wc} words")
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
