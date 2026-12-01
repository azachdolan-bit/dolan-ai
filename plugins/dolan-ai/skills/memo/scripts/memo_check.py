#!/usr/bin/env python3
"""Check a memo against the memo standard (references/standard.md).

The kind is read from the memo itself, as the handbooks mark it:
  SUBJECT: ACTION: ...          action memo        HUD Handbook 2221.1 REV-7, 4-9 and Exhibit 4-8
  SUBJECT: INFORMATION: ...     information memo   HUD 2221.1, 4-10 and Exhibit 4-10
  MEMORANDUM FOR: File          memo to file       State 5 FAH-1 H-312.3
  anything else                 memo               HUD 2221.1 chapter III, State 5 FAH-1 H-312.1

It fails a memo whose bottom line is not first (Federal Plain Language Guidelines, section II), a missing
part, a FROM line without a title, a subject too vague to file, a date not in month day, year form, a
decision block that is missing, incomplete, or on a kind that asks nothing, an ask with no decision block,
a recommendation that offers options, CONS that deny any downside, an ACTION BY date before the memo, a
contact with no way to reach anyone, an attachment mentioned and not listed, a paragraph over 250 words, a
memo to file that argues or is undated, another person's name, a dash, and wording lifted from the
exemplar. It warns on "shall", filler, British spelling, possible names, open CONFIRM marks, and length.
It fails a CONFIRM line above the memo (open questions go in one numbered OPEN QUESTIONS part at the end)
and, with --notes, a placeholder (<EXT>, <PHONE>, <EMAIL>) whose value the notes give.

Usage:  python3 memo_check.py memo.txt [--notes notes.md] [--final]
  --notes   the user's notes: a placeholder whose value the notes give fails.
  --final   the last check before sending: an open CONFIRM mark or a placeholder date fails.
Exit 0 = passes (warnings allowed). 1 = a failure.
"""
import os
import re
import sys

MONTHS = "January|February|March|April|May|June|July|August|September|October|November|December"
MONTH_LIST = MONTHS.split("|")
CIVIL_DATE = r"\b(?:" + MONTHS + r") \d{1,2}, \d{4}\b"
OTHER_DATE = r"\b\d{1,2}/\d{1,2}/\d{2,4}\b|\b\d{4}-\d{2}-\d{2}\b|\b\d{1,2} (?:" + MONTHS + r"|Jan|Feb|Mar|Apr|Jun|Jul|Aug|Sep|Sept|Oct|Nov|Dec)\.? \d{2,4}\b"
DATE_PLACEHOLDER = r"<DATE>|\(Date\)|<Month D, YYYY>"
HEADER = re.compile(r"^(MEMORANDUM FOR|TO|ATTENTION|THROUGH|FROM|SUBJECT|DATE)\s*:\s*(.*)$")
SECTIONS = ["ACTION BY", "ISSUE", "FACTS", "RECOMMENDATION", "PROS", "CONS", "CONTACT", "PURPOSE", "DECISION"]
SECTION_LINE = re.compile(r"^(" + "|".join(SECTIONS) + r")\s*:\s*(.*)$")
NOTATION = re.compile(r"^(Attachments?(?:\s*\(s\))?|Attachment No\.?\s*\d+|cc)\s*:?\s*(.*)$", re.I)
BLOCK_WORDS = {"approve", "disapprove", "date", "comments", "concur", "nonconcur", "other"}
KIND_PREFIX = r"^(ACTION|DECISION|INFORMATION)(?:\s+(?:MEMO|MEMORANDUM))?\s*(?::|--)"
REQUIRED = {
    "memo": [],
    "action memo": ["ACTION BY", "ISSUE", "FACTS", "RECOMMENDATION", "PROS", "CONS", "CONTACT", "DECISION"],
    "information memo": ["PURPOSE", "FACTS", "CONTACT"],
    "memo to file": [],
}
SOURCE = {
    "memo": "HUD 2221.1 chapter III",
    "action memo": "HUD 2221.1 4-9 and Exhibit 4-8",
    "information memo": "HUD 2221.1 4-10 and Exhibit 4-10",
    "memo to file": "State 5 FAH-1 H-312.3",
}
DAYS = "monday|tuesday|wednesday|thursday|friday|saturday|sunday"
BACKGROUND_OPEN = re.compile(
    r"^(?:background\b|history\b|as (?:you )?(?:know|are aware|may know|may recall|discussed)\b|over the (?:past|last)\b|"
    r"for (?:the past|the last|many|several|some|a number of) (?:years?|months?|weeks?)\b|historically\b|in the past\b|"
    r"in recent (?:years|months|weeks)\b|back in\b|some time ago\b|recently\b|i am writing\b|i'm writing\b|i wanted to\b|"
    r"this (?:memo|memorandum) is (?:to|being|written)\b|the purpose of this (?:memo|memorandum) is to provide background\b|"
    r"since (?:" + MONTHS.lower() + r"|last|the)\b)", re.I)
LONG_RUNNING = re.compile(r"\b(?:has|have|had) been\b[^.?!]*\bfor (?:months|years|weeks|some time|a while|a long time)\b", re.I)
PAST_DATE_OPEN = re.compile(r"^(?:on|in|last|since|back in)\s+(?:(?:" + DAYS + r"),?\s+)?(?:" + MONTHS + r"|\d{4}\b|week|month|year|spring|summer|fall|winter)", re.I)
PAST_VERB = re.compile(r"\b(?:was|were|had|has been|have been|\w+ed)\b", re.I)
# A bottom line: an ask, a decision, a change with its date, or news that needs nothing.
ASK = re.compile(
    r"\b(?:request\w*|ask (?:you|that|for)|approv\w*|recommend\w*|decid\w*|decision|need (?:your|you to|a decision)|"
    r"please (?!read|see|note|review|find|refer|be advised)\w+|starting|effective|as of|from now on|no (?:decision|action) is needed|"
    r"deadline|(?:is|are) due|due (?:on|by)|cancel\w*|will (?:start|begin|stop|move|close|open|change|replace|end|be (?:closed|open|moved|replaced|empt\w+)|need|empty|hold|switch|require)|"
    r"must (?:\w+ ){0,3}by|closes?|opens?|moves? to|changes? to|by (?:" + DAYS + "|" + MONTHS + r"))\b", re.I)
QUANTITY = re.compile(r"(?<![\w/,])\$?\d[\d,]*(?:\.\d+)?%?(?! ?(?:a\.m|p\.m))\b(?!,? \d{4})")
SPECULATE = re.compile(r"\b(?:I think|I feel|I believe|probably|it seems|seems like|in my opinion|(?:we|they|you|management|he|she|someone) should|should have|clearly|obviously|"
                       r"unacceptable|unreliable|does not care|doesn't care|needs to act|must act|I recommend|incompetent|lazy)\b", re.I)
OPTIONS = re.compile(r"\b(?:options|alternatives|either|any of (?:these|them|the three|the two)|one of the following|alternatively|or we could)\b"
                     r"|,?\s\bor\s+(?:to\s+)?(?:approve|hire|buy|ask|repair|replace|purchase|use|keep|move|request|fund|contract|delay|wait|"
                     r"rent|lease|order|install|add|cancel|postpone|defer|assign|train|borrow|split|share)\b", re.I)
NO_CONS = re.compile(r"^(?:none|n/?a|not applicable|no cons|nothing)\.?$|\bno (?:real |significant |major )?(?:downsides?|cons|drawbacks|disadvantages|risks?)\b", re.I)
CONTACT_WAY = re.compile(r"\bext\.?\s*\S|@|<EMAIL>|<PHONE>|<EXT>|\b\d{3}[-.\s]\d{4}\b", re.I)
ROLE = re.compile(r"<[A-Z_0-9]+>|\b(?:manager|chief|director|supervisor|lead|coordinator|specialist|analyst|assistant|representative|"
                  r"contractor|vendor|technician|staff|team|clerk|inspector|engineer|counsel|administrator|crew|owner|landlord|agent|I|me)\b", re.I)
TITLE_WORDS = {"team", "staff", "chief", "director", "manager", "supervisor", "lead", "coordinator", "specialist", "analyst",
               "assistant", "deputy", "branch", "division", "section", "office", "program", "committee", "board", "group",
               "administrator", "clerk", "engineer", "technician", "secretary", "counsel", "president", "members", "employees",
               "volunteers", "file", "files", "distribution", "all", "services", "department", "unit", "center", "the",
               "representative", "associate", "head", "panel", "council", "inspector", "contractor", "vendor", "agency",
               "bureau", "service", "operations", "budget", "finance", "human", "resources", "facilities", "desk", "front"}
OFFICE_WORDS = {"section", "branch", "division", "office", "team", "unit", "department", "center", "program", "bureau",
                "group", "services", "service", "agency", "staff", "desk"}
PLACE_WORDS = {"room", "street", "avenue", "road", "boulevard", "drive", "way", "place", "park", "building", "hall", "library",
               "school", "lot", "floor", "conference", "county", "city", "state", "garage", "center", "plaza", "court", "lane",
               "station", "bridge", "river", "lake", "square", "parkway", "highway", "route", "wing", "tower", "annex", "suite"}
CAP_OK = TITLE_WORDS | PLACE_WORDS | {m.lower() for m in MONTH_LIST} | set(DAYS.split("|")) | {
    "building", "services", "grants", "records", "permits", "public", "inquiries", "field", "hdmi", "united", "states",
    "federal", "national", "plain", "language", "guidelines", "fiscal", "year", "action", "information", "memorandum",
    "approve", "disapprove", "date", "contact", "issue", "facts", "recommendation", "pros", "cons", "purpose", "decision",
    "for", "from", "subject", "attachment", "new", "north", "south", "east", "west", "main", "elm", "oak", "first",
    "second", "third", "fourth", "fifth", "christmas", "eve", "thanksgiving", "independence", "labor", "memorial",
    "veterans", "presidents", "juneteenth", "columbus", "election", "holiday", "a", "an", "of", "and", "to", "in", "on", "at", "by", "with", "or", "i"}
PERSON = re.compile(r"^(?:[A-Z][a-z]+\.?\s+)(?:[A-Z]\.\s+)?[A-Z][a-z'\-]+(?:\s+[A-Z][a-z'\-]+)?$|^[A-Z]{2,}(?:\s+[A-Z]\.)?\s+[A-Z]{2,}$")
SURNAME_ONLY = re.compile(r"^[A-Z][a-z'\-]{2,}$")
COURTESY = re.compile(r"\b(?:Mr|Ms|Mrs|Miss|Mx|Dr)\.?\s+[A-Z][a-z]+(?:\s+(\w+))?")
SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
PERSONAL = re.compile(r"\b(?:medical|diagnos\w*|illness|sick|surgery|chemo\w*|cancer|hospital\w*|doctor'?s note|therap\w*|pregnan\w*|"
                      r"disabilit\w*|disciplin\w*|counsel(?:ed|ing|led|ling) (?:an?|the|my|our) (?:employee|staff member|coworker)|"
                      r"performance (?:problem|issue|improvement)|misconduct|under investigation|grievance|divorce\w*|"
                      r"salary of|home address|date of birth|leave without pay|family leave)\b", re.I)
GENERIC = {"update", "updates", "meeting", "information", "info", "fyi", "memo", "memorandum", "request", "follow up",
           "follow-up", "notice", "reminder", "question", "questions", "issue", "issues", "status", "news", "important", "action"}
SMALL = {"a", "an", "the", "and", "but", "or", "nor", "for", "so", "yet", "at", "by", "in", "of", "on", "to", "up", "as",
         "from", "with", "into", "onto", "over", "than", "via", "per", "its", "it", "his", "her", "their", "our", "your"}
# Federal Plain Language Guidelines III.a.3.ii, "Don't say" column.
FPLG_FILLER = ["a number of", "a sufficient number of", "at this point in time", "is able to", "on a monthly basis",
               "on the ground that", "be responsible for", "in order to", "due and payable", "cease and desist",
               "begin and commence"]
# House strike list (not from the guidelines): stock phrases that carry no fact.
HOUSE_FILLER = ["it should be noted that", "as you are aware", "various", "numerous", "leverage", "synergy", "robust",
                "going forward", "touch base", "pursuant to", "per our conversation", "please do not hesitate",
                "at your earliest convenience", "in a timely manner", "as soon as possible"]
# British forms, written as stems plus endings so that this file itself carries none of them.
_UK = ["colo" + "ur", "cent" + "re", "behavio" + "ur", "favo" + "ur", "labo" + "ur", "hono" + "ur", "label" + "led",
       "cancel" + "led", "travel" + "led", "model" + "led", "catalog" + "ue", "defen" + "ce", "licen" + "ce",
       "program" + "me", "cheq" + "ue", "analy" + "se", "analy" + "sed", "analy" + "sing"]
BRITISH = re.compile(r"\b(?:\w+is(?:e|ed|es|ing|ation|ations)|" + "|".join(w + r"\w*" for w in _UK) + r")\b", re.I)
BRITISH_OK = {"advise", "advised", "advising", "revise", "revised", "revises", "revising", "supervise", "supervised",
              "supervises", "supervising", "exercise", "exercised", "exercises", "exercising", "otherwise", "precise",
              "concise", "premise", "premises", "promise", "promised", "promises", "promising", "raise", "raised",
              "raises", "raising", "praise", "praised", "rise", "rises", "arise", "arises", "wise", "noise", "poise",
              "devise", "devised", "comprise", "comprised", "comprises", "surprise", "surprised", "surprises",
              "enterprise", "enterprises", "expertise", "franchise", "merchandise", "disguise", "televise", "improvise",
              "improvised", "compromise", "compromised", "despise", "chastise", "excise", "incise", "demise", "cruise",
              "treatise", "circumcise", "paradise", "turquoise", "tortoise", "porpoise", "mortise", "anise", "valise",
              "concisely", "precisely", "advertise", "advertised", "advertises", "advertising", "apprise", "apprised"}
ORDER = ["ACTION BY", "ISSUE", "FACTS", "RECOMMENDATION", "PROS", "CONS", "CONTACT", "DECISION"]
EXEMPLAR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "exemplar.md")
NGRAM = 7


def words(t):
    return len(re.findall(r"\S+", t))


def sentences(t):
    t = re.sub(r"\b(a\.m|p\.m|e\.g|i\.e|ext|No|Mr|Ms|Mrs|Dr|St|U\.S)\.", lambda m: m.group(0).replace(".", "\u0000"), t)
    return [p.strip().replace("\u0000", ".") for p in re.split(r"(?<=[.?!])\s+(?=[A-Z<$0-9\[])", t) if p.strip()]


def first_two(text):
    return " ".join(sentences(text)[:2])


def parse_date(s):
    m = re.search(CIVIL_DATE, s)
    if not m:
        return None
    mo, rest = m.group(0).split(" ", 1)
    d, y = rest.split(", ")
    return (int(y), MONTH_LIST.index(mo) + 1, int(d))


def is_block_line(line):
    s = line.strip()
    if not s:
        return False
    if re.fullmatch(r"[_\s]+", s):
        return True
    toks = re.findall(r"[A-Za-z]+", s.replace("_", " "))
    return bool(toks) and all(t.lower() in BLOCK_WORDS for t in toks) and ("_" in s or any(t.lower() in ("approve", "disapprove", "concur", "nonconcur") for t in toks))


def parse(raw):
    lines = raw.replace("\t", "    ").splitlines()
    head, subj_end, date_zone = {}, None, []
    i = 0
    while i < len(lines):
        if subj_end is None and re.match(r"^MEMORANDUM FOR (?:THE )?RECORD\s*:?\s*$", lines[i].strip(), re.I):
            head.setdefault("MEMORANDUM FOR", []).append("File")
            i += 1
            continue
        m = HEADER.match(lines[i].strip()) if not lines[i].startswith("  ") else None
        if m and subj_end is None:
            key, val = m.group(1), [m.group(2).strip()] if m.group(2).strip() else []
            j = i + 1
            while j < len(lines) and lines[j].startswith("  ") and lines[j].strip() and not HEADER.match(lines[j].strip()):
                val.append(lines[j].strip())
                j += 1
            head.setdefault(key, []).extend(val)
            if key == "DATE":
                date_zone += val
            if key == "SUBJECT":
                subj_end = j
            i = j
            continue
        if subj_end is None and not lines[i].strip().startswith("[CONFIRM"):
            date_zone.append(lines[i])
        i += 1
    body_lines = lines[subj_end:] if subj_end else []
    sections, cur, notations, block = {}, None, {}, []
    paras, buf = [], []
    note_key = None

    def flush():
        if buf:
            paras.append((cur, " ".join(x.strip() for x in buf)))
            buf.clear()

    for ln in body_lines:
        s = ln.strip()
        if not s:
            flush()
            note_key = None
            continue
        sm = SECTION_LINE.match(s)
        if sm:
            flush()
            note_key = None
            cur = sm.group(1)
            sections.setdefault(cur, [])
            if sm.group(2).strip():
                sections[cur].append(sm.group(2).strip())
            continue
        if is_block_line(s):
            flush()
            block.append(s)
            continue
        nm = NOTATION.match(s)
        if nm and (re.match(r"^cc\s*:", s, re.I) or s.lower().startswith("attachment")):
            flush()
            note_key = "cc" if s.lower().startswith("cc") else "attachment"
            notations.setdefault(note_key, [])
            if nm.group(2).strip():
                notations[note_key].append(nm.group(2).strip())
            continue
        if note_key:
            notations[note_key].append(s)
            continue
        buf.append(s)
        if cur:
            sections[cur].append(s)
    flush()
    return head, "\n".join(date_zone), sections, notations, block, paras


def exemplar_ngrams():
    """Word runs from the exemplar's invented memos, less the heading and contact lines the handbooks fix."""
    if not os.path.exists(EXEMPLAR):
        return set()
    grams = set()
    for ln in open(EXEMPLAR, encoding="utf-8").read().splitlines():
        s = ln.strip()
        if not s or HEADER.match(s) or SECTION_LINE.match(s) or s.startswith(("#", "```", "<!--", "For further information", "What makes it work", "Attachment", "cc:")) or is_block_line(s):
            continue
        toks = re.findall(r"[a-z0-9$]+", s.lower())
        grams |= {" ".join(toks[k:k + NGRAM]) for k in range(len(toks) - NGRAM + 1)}
    return grams


def check_opening(label, text, fails, warns, need_ask=True):
    """Federal Plain Language Guidelines II: start with the purpose and the bottom line."""
    if not text:
        return
    s = text.strip()
    sents = sentences(s)
    first = sents[0] if sents else s
    if BACKGROUND_OPEN.match(s) or LONG_RUNNING.search(first):
        fails.append(f"{label} opens with background ('{s[:50]}'). Plain Language Guidelines II: 'Start by stating the document's purpose and its bottom line.' Put the ask, the decision, or the change first and the background after it")
    elif PAST_DATE_OPEN.match(first) and PAST_VERB.search(first) and not ASK.search(first_two(s)):
        if QUANTITY.search(re.sub(CIVIL_DATE, "", first)) and not need_ask:
            warns.append(f"{label} opens with a past event ('{first[:50]}'). If that result is the news, keep it. If it is history, put the bottom line first")
        elif QUANTITY.search(re.sub(CIVIL_DATE, "", first)):
            warns.append(f"{label} opens with a past event ('{first[:50]}'). If that result is the news, keep it. If it is history, put the bottom line first")
        else:
            fails.append(f"{label} opens with background, a past event ('{first[:50]}'). Put the bottom line first and the history after it (Plain Language Guidelines II)")
    elif need_ask and not ASK.search(first_two(s)) and not QUANTITY.search(re.sub(CIVIL_DATE, "", first_two(s))):
        fails.append(f"the first two sentences of {label} carry no bottom line (no ask, decision, change, date, or result). Plain Language Guidelines II: 'Put the most important information at the beginning'")


OPEN_QUESTIONS = re.compile(r"^\s*OPEN QUESTIONS\b.*$", re.M)
NOTE_VALUES = (
    ("<EXT>", re.compile(r"\b(?:ext\.?|extension)\s*(?:number\s*)?(?:is\s*|:\s*|#\s*)?(\d{3,6})\b", re.I)),
    ("<PHONE>", re.compile(r"(\(?\b\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b)")),
    ("<EMAIL>", re.compile(r"([\w.+-]+@[\w-]+(?:\.[\w-]+)+)")),
)


def check_placeholders(memo, notes, fails):
    """A value the notes give is never replaced by a placeholder."""
    for label, pat in NOTE_VALUES:
        m = pat.search(notes)
        if label in memo and m:
            fails.append(f"{label} stands in for a value the notes give ('{m.group(1)}'). A value the notes give is never replaced by a placeholder. Write it in")


def main():
    argv = sys.argv[1:]
    notes_path = None
    if "--notes" in argv:
        k = argv.index("--notes")
        if k + 1 >= len(argv):
            sys.exit(__doc__)
        notes_path = argv[k + 1]
        del argv[k:k + 2]
    args = [a for a in argv if not a.startswith("--")]
    final = "--final" in argv
    if len(args) != 1:
        sys.exit(__doc__)
    path = args[0]
    whole = open(path, encoding="utf-8").read()
    fails, warns = [], []
    # Open questions: one numbered part at the end of the working file, never above the memo
    oq = OPEN_QUESTIONS.search(whole)
    raw, oq_text = (whole[:oq.start()], whole[oq.start():]) if oq else (whole, "")
    first_head = re.search(r"^\s*(?:MEMORANDUM FOR|TO|FROM|SUBJECT)\b", raw, re.M)
    above = raw[:first_head.start()] if first_head else ""
    if re.search(r"\[CONFIRM\b", above, re.I):
        fails.append("a CONFIRM line above the memo. Open questions go in one numbered part at the end of the working file, under OPEN QUESTIONS (delete before sending), never above the memo, so the ask stays first")
    if oq:
        for ln in oq_text.splitlines()[1:]:
            if re.search(r"\[CONFIRM\b", ln, re.I) and not re.match(r"^\s*\d+\.\s", ln):
                fails.append(f"an open question that is not numbered ('{ln.strip()[:60]}'). Number each one 1, 2, 3 in the OPEN QUESTIONS part")
                break
    head, date_zone, sections, notations, block, paras = parse(raw)
    if notes_path:
        check_placeholders(raw, open(notes_path, encoding="utf-8", errors="ignore").read(), fails)
    to = head.get("MEMORANDUM FOR") or head.get("TO") or []
    subject = " ".join(head.get("SUBJECT", [])).strip()
    prose = [t for _, t in paras]
    prose_text = "\n".join(prose)
    sect_text = " ".join(" ".join(v) for v in sections.values())

    km = re.match(KIND_PREFIX, subject, re.I)
    if re.match(r"^\s*(?:the\s+)?files?\s*$", (to[0] if to else ""), re.I):
        kind = "memo to file"
    elif km and km.group(1).upper() in ("ACTION", "DECISION"):
        kind = "action memo"
    elif km:
        kind = "information memo"
    else:
        kind = "memo"
    if km and not re.match(r"^(ACTION|INFORMATION):", subject):
        warns.append(f"the subject prefix reads '{km.group(0)}'. Write 'ACTION:' or 'INFORMATION:' in capitals, as HUD 4-9 and 4-10 print the word")

    # Heading
    if not to:
        fails.append("no MEMORANDUM FOR or TO line (HUD 2221.1 3-7, State 5 FAH-1 H-325.2)")
    frm = " ".join(head.get("FROM", []))
    segs = [x.strip() for x in frm.split(",") if x.strip()]
    if not frm:
        fails.append("no FROM line (HUD 2221.1 3-10)")
    elif len(segs) < 2 or not re.search(r"[A-Za-z]{3,}", segs[1]) or (len(segs) == 2 and segs[1].split()[-1].lower() in OFFICE_WORDS and not any(w.lower() in TITLE_WORDS - OFFICE_WORDS for w in segs[1].split())):
        fails.append(f"the FROM line carries no title ('{frm}'). HUD 2221.1 3-10: the signer's name, the signer's title, and the office")
    if not subject:
        fails.append("no SUBJECT line (HUD 2221.1 3-11)")
    else:
        core = re.sub(KIND_PREFIX + r"\s*", "", subject, flags=re.I).strip()
        if "--" in subject:
            warns.append("a double hyphen in the subject. HUD prints one after ACTION and INFORMATION. This tool writes a colon, because the house rule bars dashes")
        n = len(re.findall(r"[A-Za-z0-9$]+", core))
        if n < 3 or core.lower().strip(" .") in GENERIC:
            fails.append(f"the subject ('{subject}') is too vague to file. HUD 2221.1 3-11: 'The subject line briefly states the content of the memorandum.' Name the thing and the action or the date")
        low = [w for w in re.findall(r"\b[a-z][a-z']{3,}\b", core) if w not in SMALL]
        if low:
            warns.append(f"subject words not capitalized ({', '.join(low[:4])}). HUD Exhibit 3-1 capitalizes each word except articles, prepositions, and pronouns")
    memo_date = parse_date(date_zone)
    if memo_date:
        pass
    elif re.search(DATE_PLACEHOLDER, date_zone):
        (fails if final else warns).append("the date is a placeholder. Fill it in at signing")
    elif re.search(OTHER_DATE, date_zone):
        fails.append(f"the date '{re.search(OTHER_DATE, date_zone).group(0)}' is not the month spelled out, the day, and the year. State 5 FAH-1 H-325.1: 'Spell out the month and follow with the day and year, in numerals, e.g., January 31, 2003'")
    else:
        fails.append("no date above the heading. Write it as the month spelled out, the day, and the year, e.g., December 3, 2026, or <DATE> to fill in at signing")
    if not prose and not sect_text.strip():
        fails.append("the memo has a heading and no body")

    # Names: another person is a role or a label
    people = []
    for key in ("MEMORANDUM FOR", "TO", "ATTENTION", "THROUGH", "FROM"):
        people += head.get(key, [])
    people += notations.get("cc", [])
    for entry in people:
        seg = entry.split(",")[0].strip()
        if "<" in seg:
            continue
        toks = re.findall(r"[A-Za-z]+", seg)
        named = PERSON.match(seg) and not any(t.lower() in TITLE_WORDS for t in toks)
        bare = SURNAME_ONLY.match(seg) and seg.lower() not in TITLE_WORDS and entry in notations.get("cc", [])
        if named or bare:
            fails.append(f"a person's name in the heading or cc ('{seg}'). Use the role or the working label, such as <PERSON>. The name goes in on the user's computer with privacy-check/scripts/substitute.py")
    for m in COURTESY.finditer(raw):
        nxt = (m.group(1) or "").lower()
        if nxt in PLACE_WORDS or nxt in ("jr", "boulevard", "memorial"):
            continue
        fails.append(f"a person's name in the text ('{m.group(0)}'). Use the role or the working label <PERSON>")
        break
    body_all = prose_text + " " + sect_text
    maybe_name = False
    for sent in sentences(body_all.replace("\n", " ")):
        toks = sent.split()
        for k in range(1, len(toks) - 1):
            a, b = toks[k].strip(",.;:()'\""), toks[k + 1].strip(",.;:()'\"")
            if re.fullmatch(r"[A-Z][a-z]{2,}", a) and re.fullmatch(r"[A-Z][a-z]{2,}", b) and a.lower() not in CAP_OK and b.lower() not in CAP_OK:
                warns.append(f"'{a} {b}' may be a person's name. Use the role or the working label <PERSON>")
                maybe_name = True
                break
        else:
            continue
        break

    # Parts the kind prints
    for part in REQUIRED[kind]:
        if part == "DECISION":
            continue
        if part not in sections or not " ".join(sections[part]).strip():
            fails.append(f"missing part '{part}' ({SOURCE[kind]})")
    if kind == "action memo" and not block:
        fails.append("no decision block. HUD Exhibit 4-8 ends with DECISION and lines for Approve, Disapprove, and Date")

    asks_approval = re.search(r"\b(?:please (?:approve|sign|decide|authorize)|request (?:your )?(?:approval|decision|authorization)|"
                              r"i (?:request|ask) (?:that )?you (?:approve|authorize|decide)|approve or disapprove|for your (?:approval|decision|signature)|"
                              r"need your (?:approval|decision|signature))\b", body_all, re.I)

    # The bottom line first
    if kind == "memo":
        check_opening("the memo", prose[0] if prose else "", fails, warns)
        if asks_approval and not block:
            fails.append("the memo asks for approval and carries no approval block. HUD 2221.1 3-15: Approve, Disapprove, Date, and Comments after the body. Or send an action memo")
        if block and prose and not re.search(r"\b(?:approv\w*|request\w*|sign\w*|decision|concur\w*|authoriz\w*)\b", first_two(prose[0]), re.I):
            fails.append("the memo carries an approval block, and its first two sentences do not ask for approval. The reader learns what to sign only at the end")
    if kind == "action memo":
        issue = " ".join(sections.get("ISSUE", []))
        if issue:
            check_opening("the ISSUE", issue, fails, warns, need_ask=False)
            ft = first_two(issue)
            if not re.search(r"\b(?:I|we) recommend\b|\brecommend(?:s|ed)?\s+(?:that|you|approv\w*|the|a|an|buying|adding|moving|hiring|replacing)\b", ft, re.I) or re.search(r"\b(?:below|later in this|recommendation section)\b", ft, re.I):
                fails.append("the ISSUE does not state the recommendation in its first two sentences. State the decision asked and the answer you recommend first (Plain Language Guidelines II, standard.md item 2)")
        ab = " ".join(sections.get("ACTION BY", []))
        if "ACTION BY" in sections:
            abd = parse_date(ab)
            if not abd:
                fails.append("ACTION BY carries no date. HUD Exhibit 4-8: 'the date by which the action must be completed'")
            elif memo_date and abd < memo_date:
                fails.append(f"ACTION BY ({re.search(CIVIL_DATE, ab).group(0)}) is before the memo's date")
        rec = " ".join(sections.get("RECOMMENDATION", []))
        if rec:
            om = OPTIONS.search(rec)
            if om:
                fails.append(f"the RECOMMENDATION offers options ('{om.group(0).strip()}'). The decision block approves or disapproves one action. Recommend one and put the others in the FACTS or the CONS")
            elif not re.search(r"\b(?:approv\w*|recommend\w*|authoriz\w*|sign\w*)\b", rec, re.I):
                warns.append("the RECOMMENDATION does not read as an action to approve. Start it with the verb, such as 'Approve the purchase of'")
        cons = " ".join(sections.get("CONS", [])).strip()
        if cons and NO_CONS.search(cons):
            fails.append("CONS denies any downside. HUD Exhibit 4-8 asks for 'the arguments against the recommended action'. Name the cost, the risk, or the alternative from the user's notes")
        facts = " ".join(sections.get("FACTS", []))
        if facts and not QUANTITY.search(facts) and not re.search(CIVIL_DATE, facts):
            warns.append("FACTS carries no number and no date. HUD Exhibit 4-8: 'the issue's origin, background, implications, and importance'")
        present = [s for s in ORDER if s in sections]
        if present != sorted(present, key=ORDER.index):
            warns.append(f"the parts are out of HUD's order ({', '.join(present)}). Keep HUD's order unless Overrides/memo.md moves them")
    if kind == "information memo":
        purpose = " ".join(sections.get("PURPOSE", []))
        if purpose:
            check_opening("the PURPOSE", purpose, fails, warns, need_ask=False)
            if re.search(r"\bthe purpose of this (?:memo|memorandum) is to\b", purpose, re.I):
                warns.append("'The purpose of this memorandum is to' restates the heading. Write the point itself")
        if block or "DECISION" in sections or asks_approval:
            fails.append("an information memorandum asks for no decision or approval. HUD 4-10 and Exhibit 4-10 print PURPOSE, FACTS, and CONTACT and no decision block. Use an action memo to get a decision")
    if kind in ("action memo", "information memo"):
        contact = " ".join(sections.get("CONTACT", []))
        if contact and not CONTACT_WAY.search(contact):
            fails.append("CONTACT gives no phone extension or email. HUD Exhibits 4-8 and 4-10 ask for the name, the telephone number with the extension, and the email address of a person who can answer questions")
        elif contact and not (re.search(r"\bext\.?\s*\S|<EXT>|<PHONE>|\d{3}[-.\s]\d{4}", contact, re.I) and re.search(r"@|<EMAIL>", contact)):
            warns.append("CONTACT gives a phone or an email, not both. HUD Exhibits 4-8 and 4-10 ask for both")
    if kind == "memo to file":
        first = sentences(prose[0])[0] if prose and sentences(prose[0]) else ""
        if not re.search(CIVIL_DATE, prose_text):
            fails.append("a memo to file records when: no date in the record. Open with the date, who by role, and what happened")
        elif not re.search(CIVIL_DATE, first):
            fails.append("the record's first sentence carries no date. Open with when, who by role, and what happened (State 5 FAH-1 H-312.3, standard.md item 2)")
        sm = SPECULATE.search(prose_text)
        if sm:
            fails.append(f"a memo to file records, it does not argue: '{sm.group(0)}'. Record what was said, decided, or done")
        if block or "DECISION" in sections or asks_approval:
            fails.append("a memo to file asks for nothing. Remove the approval block or request. Send an action memo to get a decision")
        if not ROLE.search(prose_text):
            warns.append("no one in the record by role or label. Say who was present or on the call")
        if not re.search(r"\baction underway\b|\bnext step\b|\bwill\b|\bby (?:" + MONTHS + r")\b", prose_text, re.I):
            warns.append("no action underway or next step recorded")

    # Decision and concurrence blocks
    bw = {t.lower() for ln in block for t in re.findall(r"[A-Za-z]+", ln)}
    if bw & {"approve", "disapprove"} or (kind == "action memo" and block):
        for w in ("Approve", "Disapprove", "Date"):
            if w.lower() not in bw:
                fails.append(f"the approval block has no '{w}'. HUD 2221.1 3-15 and Exhibit 4-8 print Approve, Disapprove, and Date")
        if kind == "memo" and "comments" not in bw:
            warns.append("the approval block has no Comments line. HUD 2221.1 Figure 3-3 prints one under Approve, Disapprove, and Date")
    if bw & {"concur", "nonconcur"}:
        for w in ("Concur", "Nonconcur", "Date"):
            if w.lower() not in bw:
                fails.append(f"the concurrence block has no '{w}'. HUD 2221.1 3-16 prints Concur, Nonconcur, and Date")

    # Attachments and copies
    att = notations.get("attachment")
    if re.search(r"\battach(?:ed|ment|ments)\b|\benclos(?:ed|ure|ures)\b", body_all, re.I) and att is None:
        fails.append("the text mentions an attachment and no Attachment line follows the body (HUD 2221.1 3-13, State 5 FAH-1 H-325.9)")
    if att is not None:
        if not att:
            fails.append("an Attachment line that names nothing. Describe each attachment by title (State 5 FAH-1 H-325.9)")
        elif not re.search(r"\battach|\benclos", body_all, re.I):
            warns.append("an attachment is listed and the text never mentions it. State 5 FAH-1 H-325.9 lists them 'in the order mentioned in the text'")
        if len(att) > 1 and not all(re.match(r"^(?:\d+\.|No\.\s*\d+|Attachment No\.?\s*\d+)", a) for a in att):
            warns.append("two or more attachments not numbered. State 5 FAH-1 H-325.9: 'Number and describe two or more attachments'")
    if "cc" in notations and not notations["cc"]:
        fails.append("a cc line with no recipient. Name each recipient by role or label, or remove the line (HUD 2221.1 3-14)")

    # Plain language
    for t in prose:
        n = words(t)
        if n > 250:
            fails.append(f"a paragraph of {n} words. Plain Language Guidelines III.c.3: 'Paragraphs should never be longer than 250 words.' Split it")
        elif n > 150:
            warns.append(f"a paragraph of {n} words, over 150. Plain Language Guidelines III.c.3 recommend 'no more than 150 words in three to eight sentences'")
    if re.search(r"\bshall\b", body_all, re.I):
        warns.append("'shall'. Plain Language Guidelines III.a.1.iv: use 'must' for an obligation, 'may' for discretion, 'should' for a recommendation")
    low = body_all.lower()
    for f in FPLG_FILLER:
        if re.search(r"\b" + re.escape(f) + r"\b", low):
            warns.append(f"strike list: '{f}' (Plain Language Guidelines III.a.3.ii, Omit unnecessary words)")
    for f in HOUSE_FILLER:
        if re.search(r"\b" + re.escape(f) + r"\b", low):
            warns.append(f"strike list: '{f}' (house list, a stock phrase with no fact in it)")
    brit = sorted({m.group(0) for m in BRITISH.finditer(raw) if m.group(0).lower() not in BRITISH_OK})
    if brit:
        warns.append(f"British spelling ({', '.join(brit[:4])}). American spelling in every product (standard 9)")
    total = words(prose_text)
    if total > 450:
        warns.append(f"{total} words in the body, past about one page. Cut, or move detail to an attachment")

    # Open questions: one [CONFIRM: ...] line each above the date, deleted before the memo is sent
    marks = re.findall(r"\[CONFIRM\b", whole, re.I)
    if marks:
        (fails if final else warns).append(f"{len(marks)} CONFIRM mark(s) remain. Close each one, correct the sentence it names, and delete its line before the memo is sent")
    if re.search(r"\[CONFIRM\b", body_all, re.I):
        warns.append("a CONFIRM mark inside the memo text. State the fact in plain words in the text and put the question on its own line above the date")

    # Data and policy, dashes, lifted wording
    if SSN.search(raw):
        fails.append("an SSN shaped number. No ID numbers in a memo (standard 13)")
    pm = PERSONAL.search(body_all)
    if pm and maybe_name:
        fails.append(f"'{pm.group(0)}' beside what may be a person's name. Another person's health, conduct, performance, or leave does not go into a session. A memo about it is a personnel record. Stop and follow the agency's own process (standard 13)")
    elif pm:
        warns.append(f"'{pm.group(0)}' may be another person's personal data. A memo about one person's health, conduct, performance, or leave is a personnel record. Stop and follow the agency's own process (standard 13)")
    grams = exemplar_ngrams()
    toks = re.findall(r"[a-z0-9$]+", (prose_text + " " + sect_text).lower())
    hit = next((" ".join(toks[k:k + NGRAM]) for k in range(len(toks) - NGRAM + 1) if " ".join(toks[k:k + NGRAM]) in grams), None)
    if hit:
        fails.append(f"lifted from the exemplar: '{hit}'. The exemplar teaches shape, and the facts come from the user")
    if chr(0x2014) in raw or chr(0x2013) in raw:
        fails.append("em or en dash present. Rewrite the sentence (standard 9)")
    dm = re.search(r"[\w.,)]\s+--?\s+\w|\w--\w", body_all)
    if dm:
        fails.append(f"a hyphen used as a dash ('{dm.group(0)}'). Rewrite the sentence (standard 9)")

    print(f"MEMO CHECK: {path}  {kind}  {words(raw)} words{'  (final)' if final else ''}")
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
