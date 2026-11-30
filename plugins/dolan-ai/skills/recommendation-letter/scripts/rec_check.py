#!/usr/bin/env python3
"""Content gate for a recommendation letter spec (the letter skill's JSON spec plus a "rec" block).

Usage:  python3 rec_check.py spec.json --notes notes.md [--notes more.md]...
Notes may be .md, .txt, .docx, or .pdf. Exit 0 = passes (warnings allowed), 1 = a structural, trace,
or blocked content failure.

The "rec" block:
  "rec": {
    "candidate": "<PERSON>",                  the working label, never a name
    "pronouns": "she" | "he" | "they",
    "opportunity": "exact name of the role or award",
    "strength": "without reservation",        the writer's own words for how strongly, or "" for a plain recommendation
    "criteria": [{"name": "what the reader scores", "terms": ["words that show it"], "skip": "reason, optional"}],
    "education_record_consent": false,       true only for the student's written consent naming these records,
                                             the purpose, and this recipient
    "circumstances_from_candidate": false,   true only when the candidate asked for this context in writing
                                             for this letter and the reader asks for context
    "allow": [{"text": "Medical Scholars Program", "reason": "the award's name"}]   optional
  }

Checks (references/standard.md):
  paragraph 1   recommends in the recorded strength, never negated, names the opportunity, carries the
                candidate label and the period of observation as a month and year
  ranking       best of how many (a count that is not a year) in paragraph 1 or 2. "Among the best" fails anywhere
  evidence      at least three numbers in the middle paragraphs, a number beside each criterion (warn), a scene
                dated to the day (warn)
  criteria      each criterion's terms appear in the body, or it carries a skip reason (warn)
  trace         every numeral, number word, and quotation in the body is in the notes. The notes' number words
                count as their numerals. The pairing of a number with its noun is the evidence reviewer's job
  contact       the last paragraph carries a phone or an email
  stays out     health, disability, family, protected traits, age or appearance, education records without
                consent, hardship the candidate did not ask for, identifiers. An "allow" entry the user approved
                is downgraded to a warning
  names         the candidate label in the subject line fails (the file title keeps it after substitute.py)
  language      effort, warmth, and standout words with no fact beside them (a year or a date is not a fact),
                hedges, faint praise, negative turns, cliches, pronouns, length (all warnings)
"""
import json
import os
import re
import sys

LABEL = re.compile(r"<[A-Z][A-Z0-9_']*>")
MONTHS = r"(?:January|February|March|April|May|June|July|August|September|October|November|December)"
PHONE = re.compile(r"\(?\b\d{3}\)?[ .-]?\d{3}[ .-]\d{4}\b|\b\d{3}[ .-]\d{4}\b")
EMAIL = re.compile(r"\b[\w.+-]+@[\w-]+\.[\w.]+\b")
NUM = re.compile(r"(?<![\w<_])\$?\d[\d,]*(?:\.\d+)?(?:st|nd|rd|th)?(?![\w>])")
YEAR = re.compile(r"(?:19|20)\d\d")
UNITS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9}
TEENS = {"ten": 10, "eleven": 11, "twelve": 12, "thirteen": 13, "fourteen": 14, "fifteen": 15, "sixteen": 16,
         "seventeen": 17, "eighteen": 18, "nineteen": 19}
TENS = {"twenty": 20, "thirty": 30, "forty": 40, "fifty": 50, "sixty": 60, "seventy": 70, "eighty": 80, "ninety": 90}
NUMWORD = re.compile(r"\b(?:(" + "|".join(TENS) + r")(?:[- ](" + "|".join(UNITS) + r"|one))?|(" + "|".join(list(TEENS) + list(UNITS)) + r")|(hundred))\b", re.I)
DASH = re.compile("[" + chr(0x2013) + chr(0x2014) + r"]|\s-\s|--")
QUOTE = re.compile("[\"" + chr(0x201c) + "]([^\"" + chr(0x201d) + "]+)[\"" + chr(0x201d) + "]")

BLOCKED = {
    "health": r"\b(?:health|medical|illness|ill|sick|sickness|diagnos\w*|surgery|surgeries|injur\w*|pregnan\w*|maternity|paternity|therap\w*|medication|cancer|hospital\w*|recover(?:y|ed|ing) from)\b",
    "disability": r"\b(?:disabilit\w*|disabled|wheelchair|deaf|hard of hearing|blind(?:ness)? (?:student|candidate|employee)|autis\w*|ADHD|dyslexi\w*|chronic (?:condition|illness|pain))\b",
    "family": r"\b(?:his|her|their|my|a|an)\s+(?:\w+\s+)?(?:mother|father|mom|dad|parents?|son|daughter|children|child|kids|husband|wife|spouse|partner|boyfriend|girlfriend|grandmother|grandfather|grandparents?|siblings?|brother|sister|family)\b|\b(?:married|marriage|divorc\w*|single (?:mother|father|parent)|family (?:situation|emergency|problems?|issues?|reasons|leave|life|matters?)|at home)\b",
    "protected trait": r"\b(?:religio\w*|church|mosque|synagogue|temple|faith|christian|muslim|jewish|hindu|racial|ethnic\w*|national origin|immigra\w*|nationality|gay|lesbian|bisexual|transgender|sexual orientation|gender identity|genetic|latin[aox]|hispanic|african american|asian american|native american|indigenous)\b|\b(?:his|her|their) race\b|\bBlack (?:man|woman|student|employee|candidate)\b|\bbeing Black\b",
    "age or appearance": r"\bage (?:of )?\d+\b|\bat \d{2},|\b(?:at|for) (?:his|her|their) age\b|\b\d+ years? old\b|\byear old\b|\byoung (?:man|woman|lady|men|women)\b|\b(?:youngest|oldest|youthful|elderly|older worker|attractive|beautiful|handsome|lovely|petite|slim|well dressed)\b",
    "identifier": r"\b\d{3}-\d{2}-\d{4}\b|\b(?:employee|student|badge|account) (?:id|number|no\.?)\b",
}
EDUCATION = r"\b(?:GPA|grade point|class rank|transcripts?|test scores?|honor roll|dean'?s list|valedictorian|salutatorian|straight A'?s|final grades?|(?:his|her|their) grades|grades (?:in|rose|of)|earned an? [A-F][+-]?(?=[\s.,])|\d\.\d+ average|average of \d)"
CIRCUMSTANCES = r"\b(?:hardship|overc(?:ame|ome|oming)|adversity|struggl\w*|low income|financial need|first generation|homeless\w*|difficult (?:situation|time|year|circumstances)|through a lot)\b"
NEGATED = r"\b(?:cannot|can ?not|do not|don't|would not|will not|am unable to|unable to|hesitate to|not) (?:\w+ )?recommend"

EFFORT = ["hardworking", "hard-working", "hard working", "diligent", "diligently", "dedicated", "dedication", "reliable",
          "dependable", "conscientious", "meticulous", "punctual", "tireless", "tirelessly", "committed", "thorough"]
WARMTH = ["caring", "kind", "cheerful", "pleasant", "helpful", "warm", "nice", "friendly", "compassionate", "sweet",
          "nurturing", "delightful", "easy to get along with", "gets along", "get along", "personable", "bubbly",
          "feel at home"]
STANDOUT = ["excellent", "exceptional", "exceptionally", "outstanding", "superb", "remarkable", "extraordinary",
            "brilliant", "stellar", "phenomenal", "incredible", "amazing", "talented", "gifted", "passionate",
            "unparalleled", "unmatched", "impressive"]
HEDGE = ["seems", "seemed", "seem", "appears to", "appeared to", "might", "perhaps", "somewhat", "fairly", "rather",
         "relatively", "pretty", "probably", "possibly", "a bit", "i think", "i feel", "tries to", "tried to"]
FAINT = ["adequate", "adequately", "satisfactory", "decent", "competent", "acceptable", "okay", "no complaints",
         "gets the job done", "never late", "always on time", "does what is asked", "did what was asked"]
NEGATIVE = ["although", "despite", "however", "not yet", "lacks", "lacked", "weakness", "struggled", "while not"]
CLICHE = ["above and beyond", "heart and soul", "go-to", "go to person", "take charge", "truly", "utmost",
          "without a doubt", "distinct honor", "honor and privilege", "it is my pleasure", "do not hesitate",
          "one of a kind", "rock star", "team player", "wears many hats", "second to none", "pleasure to work with"]
RECIPROCAL = {"she": r"\b(?:he|him|his|himself)\b", "he": r"\b(?:she|her|hers|herself)\b",
              "they": r"\b(?:she|her|hers|herself|he|him|his|himself)\b"}


def flat(p):
    if isinstance(p, str):
        return p
    return " ".join([p.get("text", "")] + list(p.get("bullets") or []))


def sentences(text):
    return [s for s in re.split(r"(?<=[.!?])\s+", text) if s.strip()]


def has(text, word):
    return re.search(r"(?<![\w-])" + re.escape(word) + r"(?![\w-])", text, re.I)


def norm(tok):
    return re.sub(r"(?:st|nd|rd|th)$", "", tok.lstrip("$")).replace(",", "")


def strip_contact(text):
    return EMAIL.sub(" ", PHONE.sub(" ", text))


def strip_dates(text):
    """Remove dates and years, so what is left are counts, amounts, rates, and times."""
    t = re.sub(rf"\b{MONTHS}(?: \d{{1,2}}(?:st|nd|rd|th)?)?(?:,? (?:19|20)\d\d)?\b", " ", strip_contact(text))
    return re.sub(r"\b(?:19|20)\d\d\b", " ", t)


def counts(text):
    return [t for t in NUM.findall(strip_dates(text))]


def word_values(text):
    out = []
    for m in NUMWORD.finditer(text):
        tens, unit, single, hundred = m.groups()
        if tens:
            v = TENS[tens.lower()] + (UNITS.get(unit.lower(), 1) if unit else 0)
        elif single:
            v = UNITS.get(single.lower()) or TEENS[single.lower()]
        else:
            v = 100
        out.append((m.group(0), v))
    return out


def read_source(path):
    ext = os.path.splitext(path)[1].lower()
    if ext == ".pdf":
        try:
            from pypdf import PdfReader
        except ImportError:
            sys.exit("pypdf is required to read a PDF notes file: pip install pypdf")
        return "\n".join(p.extract_text() or "" for p in PdfReader(path).pages)
    if ext == ".docx":
        try:
            import docx
        except ImportError:
            sys.exit("python-docx is required to read a .docx notes file: pip install python-docx")
        d = docx.Document(path)
        return "\n".join([p.text for p in d.paragraphs] + [c.text for t in d.tables for r in t.rows for c in r.cells])
    raw = open(path, "rb").read()
    for enc in ("utf-8", "cp1252"):
        try:
            return raw.decode(enc)
        except UnicodeDecodeError:
            pass
    return raw.decode("utf-8", errors="replace")


def main():
    a = sys.argv[1:]
    if not a or a[0].startswith("-"):
        sys.exit(__doc__)
    path, notes = a[0], []
    i = 1
    while i < len(a):
        if a[i] == "--notes" and i + 1 < len(a):
            notes.append(a[i + 1])
            i += 2
        else:
            i += 1
    spec = json.load(open(path, encoding="utf-8"))
    rec = spec.get("rec") or {}
    paras = [flat(p) for p in spec.get("paragraphs") or []]
    body = "\n".join(paras)
    low = body.lower()
    fails, warns, notes_ok = [], [], []
    src = "\n".join(read_source(n) for n in notes)

    # ---- the rec block and the candidate label ------------------------------------
    cand = rec.get("candidate", "")
    if not rec:
        fails.append("no \"rec\" block in the spec (candidate, pronouns, opportunity, strength, criteria)")
    if not LABEL.fullmatch(cand or ""):
        fails.append(f"candidate {cand!r} is not a working label such as <PERSON>. A name never enters the session")
    opp = (rec.get("opportunity") or "").strip()
    if not opp:
        fails.append("rec.opportunity is empty. Name the role or award exactly")
    if "strength" not in rec:
        fails.append("rec.strength is not recorded. Record the writer's own words for how strongly, or \"\" for a plain recommendation")
    if not notes:
        fails.append("no --notes file given. Every number is traced to the notes")
    if len(paras) < 4:
        fails.append(f"{len(paras)} body paragraphs. The shape is recommendation and standing, ranking, evidence, scene, close, contact")
    if cand and cand in (spec.get("subject") or ""):
        fails.append(f"the subject line carries {cand}. The build writes the subject into the file title, which substitute.py does not rewrite. Name the opportunity only")

    # ---- paragraph 1 ------------------------------------------------------------------
    p1 = paras[0] if paras else ""
    if re.search(NEGATED, p1, re.I):
        fails.append("paragraph 1 negates the recommendation. When the writer cannot recommend, the tool does not draft the letter")
    elif not re.search(r"\brecommend", p1, re.I):
        fails.append("paragraph 1 does not recommend. State the recommendation and its strength first")
    strength = (rec.get("strength") or "").strip()
    if strength and strength.lower() not in p1.lower():
        fails.append(f"paragraph 1 does not carry the strength the writer chose ({strength!r})")
    if opp and opp.lower() not in p1.lower():
        fails.append(f"paragraph 1 does not name the opportunity as given ({opp!r})")
    if cand and cand not in p1:
        fails.append(f"paragraph 1 does not carry the candidate label {cand}")
    if not re.search(rf"\b(?:since|from|in|beginning) {MONTHS} (?:19|20)\d\d\b", p1):
        fails.append("paragraph 1 does not state the period of observation as a month and year (since <Month YYYY>, from <Month YYYY> to <Month YYYY>)")
    if not re.search(r"\b(?:supervis\w*|manag\w*|taught|teach\w*|coach\w*|work(?:ed)? with|have known|led|mentor\w*|advis\w*)\b", p1, re.I):
        warns.append("paragraph 1 does not say what the writer is to the candidate (supervised, managed, taught, coached)")

    # ---- ranking ------------------------------------------------------------------------
    rank = None
    for s in sentences(" ".join(paras[:2])):
        sup = re.search(r"\b(?:best|strongest|finest|most \w+|top (?:\d+|one))\b", s, re.I)
        den = [t for t in re.findall(r"\b(?:of|among) (?:the |all |my |our )?(\d[\d,]*)\b", strip_contact(s), re.I) if not YEAR.fullmatch(t)]
        pct = re.search(r"\btop \d+\s*(?:%|percent)", s, re.I)
        if (sup and den) or pct:
            rank = s
            break
    vague = re.search(r"\b(?:among the (?:best|strongest|finest|most)|one of the (?:best|strongest|finest|most))\b", body, re.I)
    if vague:
        fails.append(f"'{vague.group(0)}' with no denominator. Best of how many, in what respect, over what period")
    if rank:
        notes_ok.append("ranking: " + rank.strip()[:90])
    elif not vague:
        warns.append("no ranking (best of how many, over what period). Weaker without one, and it is the writer's call")

    # ---- evidence and scene ---------------------------------------------------------------
    middle = paras[1:-1] if len(paras) > 2 else []
    count = sum(len(counts(p)) for p in middle)
    if count < 3:
        fails.append(f"the middle paragraphs carry {count} numbers that are not dates. At least three facts with numbers (people, counts, rates, times)")
    if not any(re.search(rf"\b{MONTHS} \d{{1,2}}\b", p) for p in paras[1:-1]):
        warns.append("no scene dated to the day. One thing the writer saw, with its date, in one paragraph")

    # ---- criteria -------------------------------------------------------------------------
    for c in rec.get("criteria") or []:
        name = c.get("name", "?")
        terms = c.get("terms") or []
        hits = [p for p in paras if any(has(p, t) for t in terms)]
        if hits:
            notes_ok.append(f"criterion addressed: {name}")
            if not any(counts(p) for p in hits):
                warns.append(f"criterion '{name}' has no number beside it. Ask the user for the figure, or say in the reply that there is none")
        elif c.get("skip"):
            warns.append(f"criterion skipped: {name} ({c['skip']}). Name it to the user")
        else:
            fails.append(f"the letter never addresses the criterion '{name}'. Address it with evidence, name the gap the reader will see, or record a skip reason and tell the user")

    # ---- trace to the notes ------------------------------------------------------------------
    if notes:
        have = {norm(t) for t in NUM.findall(src)} | {str(v) for _, v in word_values(src)}
        seen, traced = set(), 0
        for t in NUM.findall(strip_contact(body)):
            n = norm(t)
            if n in seen:
                continue
            seen.add(n)
            if n in have:
                traced += 1
            else:
                fails.append(f"number {t} is not in the notes. Use the notes' figure as written, or cut it")
        for w, v in word_values(body):
            if str(v) not in have:
                fails.append(f"number word '{w}' is not in the notes as a word or as {v}")
        notes_ok.append(f"numbers traced: {traced}")
        for q in QUOTE.findall(body):
            if len(q.split()) >= 3 and q.strip(" .,") not in src:
                fails.append(f"quotation not verbatim in the notes: \"{q[:60]}\"")

    # ---- contact ---------------------------------------------------------------------------
    last = paras[-1] if paras else ""
    if not (PHONE.search(last) or EMAIL.search(last)):
        fails.append("the last paragraph has no contact line. Offer to answer questions and give the rules file's phone or email")

    # ---- what stays out -----------------------------------------------------------------------
    allowed = [x.get("text", "") for x in rec.get("allow") or [] if x.get("text") and x.get("reason")] + ([opp] if opp else [])
    scan = body
    for t in allowed:
        if re.search(re.escape(t), scan, re.I):
            scan = re.sub(re.escape(t), " ", scan, flags=re.I)
            if t != opp:
                warns.append(f"allowed by the user: '{t}'. Confirm it is the user's own approved wording")
    for cat, pat in BLOCKED.items():
        m = re.search(pat, scan, re.I)
        if m:
            fails.append(f"{cat} content ('{m.group(0)}'). It stays out of the letter, even when favorable. When it is a term of the opportunity itself, record it under rec.allow with a reason")
    m = re.search(EDUCATION, scan, re.I) or re.search(r"\b(?:SAT|ACT)\b", scan)
    if m:
        if rec.get("education_record_consent"):
            warns.append(f"education record item '{m.group(0)}' with consent recorded. Confirm the consent names these records, the purpose, and this recipient")
        else:
            fails.append(f"education record item '{m.group(0)}' with no written consent recorded (FERPA). Use what the writer observed, or record the student's consent")
    m = re.search(CIRCUMSTANCES, scan, re.I)
    if m:
        if rec.get("circumstances_from_candidate"):
            warns.append(f"circumstances ('{m.group(0)}') the candidate asked for and the reader asks about. Keep the candidate's own words and nothing medical or about family")
        else:
            fails.append(f"circumstances ('{m.group(0)}') with no written request from the candidate and no request from the reader. Cut it")

    # ---- language --------------------------------------------------------------------------------
    for s in sentences(body):
        if counts(s):
            continue
        for kind, words, why in (("effort word", EFFORT, "say what the effort produced, with the number"),
                                 ("warmth word", WARMTH, "say what it produced, or cut it"),
                                 ("standout word", STANDOUT, "put the fact in the same sentence")):
            for w in words:
                if has(s, w):
                    warns.append(f"{kind} '{w}' with no fact beside it. {why.capitalize()}")
    for kind, words in (("hedge", HEDGE), ("faint praise", FAINT), ("negative turn", NEGATIVE), ("cliche", CLICHE)):
        for w in words:
            if has(low, w):
                warns.append(f"{kind} '{w}'. Doubt raisers lower the reader's rating. Cut it unless the reader asked, or it states a gap the reader will see")
    pro = (rec.get("pronouns") or "").lower().split("/")[0]
    if pro in RECIPROCAL:
        m = re.search(RECIPROCAL[pro], body, re.I)
        if m:
            warns.append(f"pronoun '{m.group(0)}' for a candidate recorded as {pro}. Correct it unless it names someone else")
    else:
        warns.append("rec.pronouns not recorded. Ask the user which pronouns the candidate uses")
    sal = spec.get("salutation", "")
    if "<LAST>" in sal:
        fails.append("<LAST> in the salutation. <LAST> is the candidate's surname in this tool. Greet a named reader as Dear <PERSON_B>:")
    labels = set(LABEL.findall(body + " " + " ".join(spec.get("recipient") or []) + " " + " ".join(spec.get("cc") or []) + " " + sal))
    if "<LAST>" in labels and labels - {"<LAST>", cand}:
        warns.append("<LAST> beside a second label. Run the candidate's substitute.py first, so <LAST> takes the candidate's surname")
    if "<LAST>" in labels:
        warns.append("<LAST> takes the last word of the name typed into substitute.py. For a suffix or a surname of more than one word, use the full label instead")
    wc = len(body.split())
    if wc < 200:
        warns.append(f"body is {wc} words. A short letter reads as minimal assurance. Add the evidence the notes hold")
    elif wc > 600:
        warns.append(f"body is {wc} words. Past a page and a half. Cut words, never spacing")
    if DASH.search(body):
        fails.append("dash in the body. Rewrite the sentence, do not swap in a colon")
    if cand and LABEL.fullmatch(cand):
        warns.append(f"working label {cand} left. Run privacy-check/scripts/substitute.py on your own computer as the last step")

    print(f"REC CHECK: {path}  {len(paras)} body paragraphs, {wc} words")
    for n in notes_ok:
        print(f"  ok    {n}")
    for w in warns:
        print(f"  WARN  {w}")
    for f in fails:
        print(f"  FAIL  {f}")
    print(f"  -> {len(fails)} failures, {len(warns)} warnings")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
