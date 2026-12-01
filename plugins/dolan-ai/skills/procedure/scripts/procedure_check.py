#!/usr/bin/env python3
"""Check a procedure against the procedure standard (references/standard.md).

The header and the parts come from EPA QA/G-6 (2.3, 2.5, 3.1, 4.1, 4.2). The step rules come from the
Sandia Technical Procedures Writer's Guide, SAND2021-0153 (3.1.3, 4.1, 4.2, 4.12, 4.13, Appendix C), and
the Federal Plain Language Guidelines (II.a, III.a.1.iv, III.a.3.vi, III.b.4).

It fails a missing or malformed header line (ID, revision, date, kind, owner, approved by), a standing
procedure with no Review by date or one past 24 months, a temporary procedure with no Expires line, a
required part missing or a part out of order, steps not numbered 1, 2, 3, a step that is not an
imperative, two actions in one step, a condition after its action, "unless" or "except" in a step, an IF
with no THEN, AND mixed with OR, a vague or judgment word in a step or in Done when, a semicolon in a step,
"and/or", "should" or "shall" in a step, a role prefix not in Responsibilities, a reference to a step that
does not exist, a check step with no path for when it fails, a WARNING, CAUTION, or NOTE that gives an
order or that has no step after it, a NOTE ahead of a WARNING or CAUTION, a reference listed and not
cited or cited and not listed, another person's name, a code or password, an SSN shaped number, an em or
en dash, and a step lifted from the exemplar. It warns on "make sure", a step with no stated standard,
lowercase logic words, a negative condition, Records with no retention, a Purpose that opens with
background, a Scope that does not say when, and open CONFIRM marks. It also fails a phone number, a name
used as a role, approval claimed while questions are open, and "unless" or a judgment word in If something
goes wrong or Done when. A check is answered only by an IF line right after it or one about the same thing. A [CONFIRM n] mark points to
question n in the Open questions part, and fails when that question is not there.

Usage:  python3 procedure_check.py procedure.md
        python3 procedure_check.py procedure.md --readings    prints every step as a worksheet for the
                                                              most inconvenient compliant reading pass
Exit 0 = passes (warnings allowed). 1 = a failure.
"""
import re
import sys

MONTHS = ["January", "February", "March", "April", "May", "June", "July", "August", "September", "October",
          "November", "December"]
MON_RE = "|".join(MONTHS)
CIVIL_DATE = re.compile(r"^(" + MON_RE + r") (\d{1,2}), (\d{4})$")
MONTH_YEAR = re.compile(r"^(" + MON_RE + r")(?: \d{1,2},)? (\d{4})$")
ORDER = ["purpose", "scope", "responsibilities", "definitions", "what you need", "before you start", "safety",
         "steps", "if something goes wrong", "done when", "records", "references", "revision history", "open questions"]
REQUIRED = ["purpose", "scope", "responsibilities", "what you need", "steps", "done when", "records"]
DISPLAY = {"procedure id": "Procedure ID", "revision": "Revision", "date": "Date", "kind": "Kind",
           "review by": "Review by", "expires": "Expires", "owner": "Owner", "approved by": "Approved by"}
HEADER_KEYS = ["procedure id", "revision", "date", "kind", "review by", "expires", "owner", "approved by"]
GENERIC_TITLES = {"sop", "procedure", "procedures", "standard operating procedure", "checklist", "steps",
                  "instructions", "how to", "process", "opening", "closing", "pool", "shop", "laptop"}

# Imperative verbs a step can open with. Not complete: a step that opens with another word warns, never fails.
VERBS = set("""
add adjust align answer apply arrange ask attach back bag box bring brush call carry change charge check
choose clean clear close collect compare complete confirm connect copy count cover cut date deliver dial
disconnect drain draw drop dry dump empty enter fill file find flip flush fold follow give go hand hang
hold initial insert inspect keep label lay leave lend let lift lock log look lower make mark measure mop
move note notify open pack pay pick place plug post pour press print prop pull pump push put raise read
record refill remove repeat replace report reset restock return rinse roll run scan secure select send
set shake shred shut sign skim soak sort spray stack start stop store sweep switch take tape tell test
text throw tie tighten tip total touch tuck turn type unlock unplug unroll update use verify wait walk
wash water wear weigh wipe write zero backflush brush hose stir latch lean slide seal sanitize scrape scrub
dip blow hook fit fasten park ring sweep stand load unload beep ask
""".split())
PAIRS = {("press", "hold"), ("sign", "date"), ("hold", "turn"), ("push", "turn"),
         ("press", "release"), ("pull", "release")}
FLOW = re.compile(r"\b(GO TO|RETURN TO|STOP)\b")
BAD_START = {"the", "a", "an", "you", "your", "we", "they", "it", "this", "that", "these", "those", "there",
             "staff", "employees", "everyone", "someone", "all", "each", "every", "please", "i", "our"}
MODAL = re.compile(r"\b(should|shall|needs? to|has to|have to|is to be|are to be|must be \w+ed|will be \w+ed|is \w+ed by|are \w+ed by)\b", re.I)
VAGUE = ["approximately", "roughly", "about right", "slowly", "quickly", "gradually", "often", "frequently",
         "occasionally", "periodically", "regularly", "as needed", "if needed", "as required", "if required",
         "as applicable", "if applicable", "as necessary", "if necessary", "as desired", "if desired",
         "as appropriate", "when appropriate", "if appropriate", "as soon as possible", "asap", "properly",
         "thoroughly", "adequately", "adequate", "sufficient", "sufficiently", "enough", "a few", "a bit",
         "a little", "several", "some", "briefly", "a while", "good condition", "reasonable", "reasonably",
         "etc", "and so on", "tidy", "neat", "neatly"]
VAGUE_RE = re.compile(r"\b(" + "|".join(re.escape(v) for v in VAGUE) + r")\b", re.I)
COND_AFTER = re.compile(r"\b(if|when|whenever|in case|as long as|provided that)\b", re.I)
EXCEPTION = re.compile(r"\b(unless|except|other than|but only)\b", re.I)
CHECK_VERBS = {"check", "verify", "confirm", "count", "test", "inspect", "read", "compare", "measure", "weigh", "look"}
STANDARD_VERBS = {"clean", "wipe", "tidy", "check", "inspect", "test", "verify", "prepare", "secure", "restock",
                  "clear", "scrub", "sanitize", "wash", "look"}
STANDARD_WORDS = re.compile(r"\d|\buntil\b|:|\b(reads?|shows?|matches|equals|at least|no more than|below|above|"
                            r"for (?:cracks|leaks|damage|stains|crumbs|spills)|against|with the|with a|using)\b", re.I)
CALLOUT = re.compile(r"^\s*(?:[-*]\s+)?\**\s*(WARNING|CAUTION|NOTE|Warning|Caution|Note)\s*\**\s*:\s*\**\s*(.*)$")
CALLOUT_ORDER = re.compile(r"^(?:do not|don't|never|always|be sure|make sure|remember to|please)\b", re.I)
CONSEQUENCE = re.compile(r"\b(can|could|will|may|causes?|burns?|damages?|injur\w*|spoils?|ruins?|breaks?|cracks?|"
                         r"shocks?|fire|cuts?|slips?|falls?)\b", re.I)
STEP = re.compile(r"^(\d+)\.\s+(.*)$")
SUBSTEP = re.compile(r"^\s+([a-z])\.\s+(.*)$")
ROLE_PREFIX = re.compile(r"^([A-Z][A-Za-z' ]{1,40}?):\s+(.*)$")
COURTESY = re.compile(r"\b(?:Mr|Ms|Mrs|Miss|Mx|Dr)\.?\s+[A-Z][a-z]+")
SSN = re.compile(r"\b\d{3}-\d{2}-\d{4}\b")
SECRET_WORD = re.compile(r"\b(?:password|passcode|passphrase|wi-?fi key)\b(?:\s*(?:is|:)\s*\S|(?:\s+\S+){0,2}?\s+\S*\d\S*)", re.I)
SECRET_PLACE = re.compile(r"\b(?:alarm|keypad|safe|lockbox|lock box|combination|door code|gate code)\b|\bPIN\b|"
                          r"(?<!zip )(?<!bar )(?<!area )(?<!QR )(?<!dress )\bcode\b", re.I)
DIGITS = re.compile(r"\b\d(?:[\s-]?\d){2,}\b")
PHONE = re.compile(r"\(?\b\d{3}\)?[-.\s]\d{3}[-.\s]\d{4}\b")
PLACE_NEXT = re.compile(r"^\s+(?:Street|St|Road|Rd|Avenue|Ave|Lane|Ln|Drive|Dr|Park|Hall|Center|Library|School|County|"
                        r"Way|Boulevard|Blvd|Room|Building|green|blue|red|gray|grey|yellow)\b")
STOP = {"with", "that", "this", "from", "into", "onto", "than", "then", "each", "every", "your", "their", "there",
        "check", "verify", "confirm", "count", "test", "inspect", "read", "compare", "measure", "weigh", "look"}
# Common first names that are not also ordinary words. A capitalized one is read as a person.
FIRST_NAMES = set("""
Aaron Abby Adam Aiden Alex Alexis Alice Allison Amanda Amber Amy Andrea Andrew Angela Anna Anthony Ashley
Austin Barbara Ben Benjamin Beth Brandon Brian Brittany Caleb Carlos Carol Caroline Casey Catherine Chris
Christina Christopher Cindy Claire Cody Connor Courtney Daniel Danielle Dana David Deborah Denise Derek
Diana Donna Dylan Elena Elizabeth Emily Emma Eric Erica Ethan Evan Gabriel Grace Hannah Heather Isaac
Jacob James Jamie Jared Jason Jeff Jeffrey Jenna Jennifer Jeremy Jessica Jesse Jordan Jose Joseph Joshua
Juan Julia Julie Justin Karen Katie Kayla Keith Kelly Kevin Kim Kimberly Kyle Laura Lauren Linda Lisa
Logan Luis Luke Madison Maria Marie Matthew Megan Melissa Michael Michelle Mike Morgan Nathan Nicole Noah
Olivia Patrick Paul Priya Rachel Rebecca Riley Robert Ryan Samantha Sam Sara Sarah Scott Sean Sophia
Stephanie Steven Susan Taylor Thomas Tiffany Tyler Vanessa Victoria William Zachary Zoe Omar Wei Mei Raj
Marcus Tanisha Deshawn Jamal Aisha Malik Keisha Andre Darnell Latoya Hector Miguel Sofia Isabella Mia Ava Liam
Lucas Mason Elijah Owen Henry Ella Chloe Nora Ana Carmen Diego Ali Fatima Ahmed Mohammed Yusuf Hiroshi Kenji
Yuki Anh Linh Arjun Ravi Deepa Ananya Tamika Terrence Shanice Rashad Imani Kendra Brianna Jasmine Javier
""".split())
ROLE_WORDS = re.compile(r"\b(manager|supervisor|lead|coordinator|clerk|attendant|lifeguard|owner|board|director|"
                        r"volunteer|staff|desk|head|shift|barista|closer|opener|treasurer|chair|"
                        r"librarian|assistant|member|committee|team|crew|keyholder|on duty|cashier|server|cook|host|"
                        r"dishwasher|custodian|janitor|guard|driver|aide|technician|tech|worker|employee|intern|trainer|"
                        r"instructor|teacher|receptionist|porter|bartender|baker|runner|greeter|usher|monitor|parent|"
                        r"coach|secretary|president|organizer|leader|partner|helper|operator|associate)s?\b", re.I)
BACKGROUND_OPEN = re.compile(r"^(?:background\b|history\b|as (?:you )?(?:know|are aware)\b|over the (?:past|last)\b|"
                             r"for (?:the past|the last|many|several|some) \w+\b|historically\b|in the past\b|"
                             r"in recent \w+\b|recently\b|last (?:year|summer|month|week)\b)", re.I)
RETENTION = re.compile(r"\b(for (?:\d+|one|two|three|four|five|six|twelve|a) (?:days?|weeks?|months?|years?|season)|until|"
                       r"\d+ (?:days?|weeks?|months?|years?)|(?:shred|discard|destroy)\w* (?:after|at|when|on)|CONFIRM)\b", re.I)
DONE_VAGUE = re.compile(r"\b(clean|cleaned|put away|looks?|everything|ready|good|fine|okay)\b", re.I)
WHEN_WORDS = re.compile(r"\b(when|whenever|each|every|daily|weekly|before|after|at \d|at (?:open|close|closing|opening)|"
                        r"on (?:" + "|".join(["monday", "tuesday", "wednesday", "thursday", "friday", "saturday", "sunday"]) +
                        r")s?|any time|each time)\b", re.I)
# Steps from references/exemplar.md. The exemplar teaches shape. Its facts are never carried into a procedure.
LIFTED = [
    "Hang the rope line across the deep end at the 5 foot mark",
    "Dip the test strip in the water at the shallow end steps",
    "The deep end drops from 5 feet to 9 feet",
]


STEP_REF = re.compile(r"\bsteps? (\d+)((?:\s*(?:,|and|or|to|through|thru|-)\s*\d+)*)", re.I)
FACILITY = r"(?:shop|store|site|building|office|pool|shed|center|facility|business|range|lab|kitchen|library|counter|gym|hall)"
ENDS = re.compile(r"^(?:close (?:up|out)\b|close the " + FACILITY + r"(?: for the (?:day|night))?\s*(?:[.,]|$|AND\b)"
                  r"|lock up\b|lock (?:the \w+ )+and leave\b|leave the (?:building|site|premises|shop|store|area)\b"
                  r"|end (?:the|this) (?:procedure|shift)\b)", re.I)


def ref_nums(text):
    """Every step number a text refers to: 'step 4', 'steps 3 to 11', 'steps 1, 2, and 5'."""
    out = []
    for m in STEP_REF.finditer(text):
        out.append(int(m.group(1)))
        out += [int(x) for x in re.findall(r"\d+", m.group(2))]
    return out


def norm(s):
    return re.sub(r"\s+", " ", s.strip())


def parse(raw):
    lines = raw.replace("\t", "    ").splitlines()
    title, header, sections, order, cur = None, {}, {}, [], None
    for ln in lines:
        m = re.match(r"^#\s+(.+?)\s*$", ln)
        if m and title is None:
            title = m.group(1).strip()
            continue
        m = re.match(r"^##\s+(.+?)\s*$", ln)
        if m:
            cur = m.group(1).strip().lower()
            order.append(cur)
            sections.setdefault(cur, [])
            continue
        if cur is None:
            hm = re.match(r"^\s*\**([A-Za-z ]+?)\**\s*:\s*(.*)$", ln)
            if hm and hm.group(1).strip().lower() in HEADER_KEYS:
                header[hm.group(1).strip().lower()] = hm.group(2).strip()
            continue
        sections[cur].append(ln)
    return title, header, sections, order


def parse_steps(lines):
    """Items in order: dicts with kind step, substep, or callout."""
    items = []
    for ln in lines:
        if not ln.strip():
            continue
        if ln.strip().startswith("|"):
            if re.fullmatch(r"[\s|:\-]+", ln.strip()):
                continue
            if items and items[-1]["kind"] == "table":
                items[-1]["text"] += " " + norm(ln)
            else:
                items.append({"kind": "table", "text": norm(ln)})
            continue
        cm = CALLOUT.match(ln)
        if cm:
            items.append({"kind": "callout", "type": cm.group(1).upper(), "text": norm(cm.group(2).strip("* "))})
            continue
        sm = STEP.match(ln.strip()) if not ln.startswith(" ") else None
        if sm:
            items.append({"kind": "step", "num": int(sm.group(1)), "text": norm(sm.group(2))})
            continue
        ss = SUBSTEP.match(ln)
        if ss:
            items.append({"kind": "substep", "num": ss.group(1), "text": norm(ss.group(2))})
            continue
        if items:
            items[-1]["text"] += " " + norm(ln)
    for it in items:
        t = re.sub(r"^\[\s?\]\s*", "", it["text"])
        t = re.sub(r"\s*_{3,}.*$", "", t)
        it["text"] = t
    return items


def first_word(s):
    m = re.match(r"^[\"'(]*([A-Za-z']+)", s)
    return m.group(1) if m else ""


def split_condition(text):
    """Return (role, condition or None, action, logic_case) for a step's text."""
    role = None
    rm = ROLE_PREFIX.match(text)
    if rm and rm.group(1).upper() not in ("IF", "WHEN", "WARNING", "CAUTION", "NOTE") \
            and first_word(rm.group(1)).lower() not in VERBS and len(rm.group(1).split()) <= 4:
        role, text = rm.group(1).strip(), rm.group(2)
    m = re.match(r"^(IF|WHEN)\b(.*)$", text)
    if m:
        rest = m.group(2)
        tm = re.search(r"\bTHEN\b", rest)
        if not tm:
            return role, rest, None, "upper"
        return role, rest[:tm.start()].strip(" ,"), rest[tm.end():].strip(" ,"), "upper"
    m = re.match(r"^(If|When)\b(.*)$", text)
    if m:
        rest = m.group(2)
        tm = re.search(r"\b(?:then|THEN)\b", rest)
        if tm:
            return role, rest[:tm.start()].strip(" ,"), rest[tm.end():].strip(" ,"), "lower"
        cm = re.match(r"^([^,]+),\s*(.*)$", rest)
        if cm:
            return role, cm.group(1).strip(), cm.group(2).strip(), "lower-nothen"
        return role, rest, None, "lower-nothen"
    return role, None, text, None


def vague_hits(text):
    """Judgment words, outside quoted label text and capitalized label words mid sentence."""
    t = re.sub(r"\"[^\"]*\"|'[^']*'", "", text)
    out = []
    for m in VAGUE_RE.finditer(t):
        if m.group(0)[0].isupper() and m.start() > 0 and not re.search(r"[.!?:]\s*$", t[:m.start()]):
            continue
        out.append(m.group(0))
    return out


def content_words(s):
    return {w for w in re.findall(r"[a-z]{4,}", s.lower()) if w not in STOP}


def name_like_role(role):
    """A role prefix or a Responsibilities entry that reads as a person's name."""
    bare = role.strip()
    if ROLE_WORDS.search(bare):
        return None
    if re.match(r"^[A-Z][a-z]+(?:\s+[A-Z]\.)?\s+[A-Z][a-z'\-]+$", bare) or bare.split()[0] in FIRST_NAMES:
        return "fail"
    if re.match(r"^[A-Z][a-z]+$", bare):
        return "warn"
    return None


def check_action(label, action, fails, warns, raw_text):
    if not action:
        return
    a = re.sub(r"\([^)]*\)", "", action)
    a = re.sub(r"\"[^\"]*\"", "\"\"", a)
    flowless = FLOW.split(a)[0].strip(" ,")
    if not flowless and FLOW.search(a):
        return
    fw = first_word(flowless)
    low = fw.lower()
    words = flowless.split()
    second = words[1].lower().strip(",.") if len(words) > 1 else ""
    if low in BAD_START or MODAL.search(flowless) or (
            low not in VERBS and second in ("will", "should", "must", "shall", "can", "needs", "is", "are", "off", "on")) or (
            low not in VERBS and len(words) <= 5 and words[-1].lower().strip(",.!") in
            ("off", "on", "done", "closed", "locked", "open", "complete", "clean", "empty", "out")):
        fails.append(f"{label} is not an imperative ('{action[:50]}'). Open with the action verb (SAND2021-0153 3.1.3 and 4.1, EPA QA/G-6 1.4)")
    elif low not in VERBS and low not in ("do", "don't"):
        warns.append(f"{label} opens with '{fw}', which is not on the action verb list. Check that it is an imperative")
    # One action per step
    sents = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", flowless) if s.strip()]
    if len(sents) > 1 and first_word(sents[1]).lower() in VERBS:
        fails.append(f"{label} has two actions in one step ('{sents[1][:40]}'). One action per step (SAND2021-0153 Appendix C)")
    else:
        for m in re.finditer(r"(?:,\s*|\s)(?:and then|then|and)\s+([a-z]+)\b", flowless):
            v = m.group(1)
            if v in VERBS and (low, v) not in PAIRS:
                prev = flowless[:m.start()].split()
                if prev and prev[-1].lower() in ("to", "the", "a", "an"):
                    continue
                fails.append(f"{label} has two actions in one step ('{low} ... {v}'). Split it into two steps (SAND2021-0153 Appendix C)")
                break
    m = None
    for c in COND_AFTER.finditer(flowless):
        prev = flowless[:c.start()].split()
        if c.start() > 0 and not (c.group(0).lower() == "when" and prev and prev[-1].lower() in ("time", "date", "day", "hour", "moment")):
            m = c
            break
    if m:
        fails.append(f"{label} puts a condition after its action ('{m.group(0)} ...'). Put the condition first: IF ..., THEN ... (SAND2021-0153 4.3, Plain Language Guidelines III.b.4)")
    if low in ("make",) and flowless.lower().startswith("make sure") or re.search(r"\b(make sure|ensure|be sure)\b", flowless, re.I):
        warns.append(f"{label} says to make sure without saying what to do or check ('{action[:50]}'). Name the action and the result")
    elif low in STANDARD_VERBS and not STANDARD_WORDS.search(raw_text):
        warns.append(f"{label} states no standard ('{action[:50]}'). Say what counts as done: a number, a reading, or until what")


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    readings = "--readings" in sys.argv
    path = args[0]
    raw = open(path, encoding="utf-8").read()
    title, header, sections, order = parse(raw)
    items = parse_steps(sections.get("steps", []))
    steps = [it for it in items if it["kind"] == "step"]

    if readings:
        print(f"READINGS: {path}  {len(steps)} steps")
        print("For each step, write the most inconvenient reading that still complies. Close it in the step when it would leave the work undone.")
        top = 0
        for it in items:
            if it["kind"] == "step":
                top = it["num"]
                print(f"\nstep {top}: {it['text']}\n  inconvenient reading:\n  closed by:")
            elif it["kind"] == "substep":
                print(f"\nstep {top}{it['num']}: {it['text']}\n  inconvenient reading:\n  closed by:")
        dw = " ".join(l.strip() for l in sections.get("done when", []) if l.strip())
        if dw:
            print(f"\nDone when: {dw}\n  inconvenient reading:\n  closed by:")
        return 0

    fails, warns = [], []
    kind = header.get("kind", "").strip().lower()

    # Header (EPA QA/G-6 2.5 and 3.1)
    if not title:
        fails.append("no title. The first line is '# <what the procedure does>' (EPA QA/G-6 3.1)")
    elif title.strip().lower() in GENERIC_TITLES or len(title.split()) < 3:
        fails.append(f"the title '{title}' is too generic to file. Name the activity, such as 'Closing the Shop at Night' (EPA QA/G-6 3.1)")
    for key in ("procedure id", "revision", "date", "kind", "owner", "approved by"):
        if not header.get(key):
            fails.append(f"header line '{DISPLAY[key]}:' missing (EPA QA/G-6 2.5 and 3.1)")
    date = header.get("date", "")
    dm = CIVIL_DATE.match(date)
    if date and not dm:
        fails.append(f"the date '{date}' is not the month spelled out, the day, and the year, such as December 3, 2026")
    if kind and kind not in ("standing", "temporary"):
        fails.append(f"Kind: '{kind}' is not standing or temporary. Standing is recurring work, temporary ends on a date or an event (EPA QA/G-6 1.2)")
    if kind == "standing":
        rb = header.get("review by", "")
        if not rb:
            fails.append("a standing procedure has no 'Review by:' line. EPA QA/G-6 2.3 reviews SOPs every 1 to 2 years")
        else:
            rm = MONTH_YEAR.match(rb)
            if not rm:
                fails.append(f"Review by '{rb}' is not a month and year, such as December 2027")
            elif dm:
                months = (int(rm.group(2)) - int(dm.group(3))) * 12 + MONTHS.index(rm.group(1)) - MONTHS.index(dm.group(1))
                if months > 24:
                    fails.append(f"Review by {rb} is {months} months after the date, past 24 months. EPA QA/G-6 2.3: every 1 to 2 years")
                elif months < 1:
                    fails.append(f"Review by {rb} is not after the date {date}")
    if kind == "temporary" and not header.get("expires"):
        fails.append("a temporary procedure has no 'Expires:' line with the date or the event that ends it")
    for key in ("owner", "approved by"):
        v = header.get(key, "")
        bare = re.sub(r"\(.*?\)", "", v).strip(" ,")
        if bare and not ROLE_WORDS.search(bare) and re.match(r"^[A-Z][a-z]+(?:(?:\s+[A-Z]\.)?\s+[A-Z][a-z'\-]+)?$", bare):
            fails.append(f"'{DISPLAY[key]}: {bare}' reads as a person's name. Write the role, such as 'Shift lead'")

    # Parts and their order (EPA QA/G-6 4.1 and 4.2)
    for req in REQUIRED:
        if req not in sections:
            fails.append(f"part '## {req.capitalize()}' missing. The standard requires it (standard.md, The parts and their order)")
    known = [s for s in order if s in ORDER]
    for s in order:
        if s not in ORDER:
            warns.append(f"part '## {s}' is not one of the standard's parts. Check that it belongs")
    idx = [ORDER.index(s) for s in known]
    if idx != sorted(idx):
        fails.append(f"parts out of order: {', '.join(known)}. The order is {', '.join(o for o in ORDER if o in known)}")

    # Purpose and Scope
    purpose = " ".join(l.strip() for l in sections.get("purpose", []) if l.strip())
    if purpose and BACKGROUND_OPEN.match(purpose):
        warns.append("Purpose opens with background. State what the procedure gets done (Plain Language Guidelines II)")
    scope = " ".join(l.strip() for l in sections.get("scope", []) if l.strip())
    if scope and not WHEN_WORDS.search(scope):
        warns.append("Scope does not say when the procedure is used (EPA QA/G-6 4.2 b)")

    # Steps
    if len(steps) < 2:
        fails.append(f"{len(steps)} numbered steps. A procedure has at least two")
    nums = [s["num"] for s in steps]
    if nums and nums != list(range(1, len(nums) + 1)):
        fails.append(f"steps are numbered {', '.join(map(str, nums))}, out of sequence. Number them 1, 2, 3 in the order done (Plain Language Guidelines III.d.2)")
    resp = " ".join(sections.get("responsibilities", [])).lower()
    n_steps = len(steps)
    top = 0
    for l in sections.get("responsibilities", []):
        m = re.match(r"^\s*[-*]\s+([^:]{1,40}):", l)
        if m:
            for par in re.findall(r"\(([^)]*)\)", m.group(1)):
                if re.search(r"\b[A-Z][a-z]+\b", par) and not ROLE_WORDS.search(par):
                    fails.append(f"Responsibilities names '{par}' beside a role, which reads as a person's name. Write the role only")
            nl = name_like_role(re.sub(r"\(.*?\)", "", m.group(1)).strip() or "x")
            if nl == "fail":
                fails.append(f"Responsibilities names '{m.group(1).strip()}', which reads as a person's name. Write the role")
            elif nl == "warn":
                warns.append(f"Responsibilities names '{m.group(1).strip()}'. Check that it is a role, not a person's name")
    isgw = [l for l in sections.get("if something goes wrong", []) if re.search(r"\b(IF|WHEN|If|When)\b", l)]
    for i, it in enumerate(items):
        if it["kind"] in ("callout", "table"):
            continue
        if it["kind"] == "step":
            top = it["num"]
            label = f"step {top}"
        else:
            label = f"step {top}{it['num']}"
        text = it["text"]
        role, cond, action, case = split_condition(text)
        if role and role.lower() not in resp:
            fails.append(f"{label} names the role '{role}', which is not in Responsibilities")
        if role:
            nl = name_like_role(role)
            if nl == "fail":
                fails.append(f"{label} names '{role}', which reads as a person's name. Write the role")
            elif nl == "warn":
                warns.append(f"{label} names '{role}'. Check that it is a role, not a person's name")
        if EXCEPTION.search(text):
            fails.append(f"{label} uses '{EXCEPTION.search(text).group(0)}' for a condition. Write IF ... THEN ... (SAND2021-0153 4.3)")
        if cond is not None:
            if case == "upper" and action is None:
                fails.append(f"{label} has an IF or WHEN with no THEN. Write IF <condition>, THEN <action> (SAND2021-0153 4.3)")
            if case in ("lower", "lower-nothen"):
                warns.append(f"{label} writes its logic words in lowercase. Use capitals for IF, WHEN, THEN (SAND2021-0153 4.3)")
            if re.search(r"\bAND\b", cond) and re.search(r"\bOR\b", cond):
                fails.append(f"{label} mixes AND with OR in one condition. Split it or use an if-then table (SAND2021-0153 4.3)")
            if re.search(r"\bNOT\b|\bnot\b", cond) and not re.search(r"\bno\b", cond):
                warns.append(f"{label} states its condition in the negative. Use the positive where one exists (Plain Language Guidelines III.b.3)")
        check_action(label, action, fails, warns, text)
        for v in vague_hits(text):
            fails.append(f"{label} uses '{v}', a judgment word. State the number, the rate, or the condition (SAND2021-0153 3.1.3)")
        if ";" in text:
            fails.append(f"{label} has a semicolon. A semicolon joins actions that belong in separate steps (SAND2021-0153 3.1.3)")
        if re.search(r"\band/or\b", text, re.I):
            fails.append(f"{label} uses 'and/or'. Decide which you mean (Plain Language Guidelines III.a.3.vi)")
        for n in sorted(set(ref_nums(text))):
            if n > n_steps or n < 1:
                fails.append(f"{label} refers to step {n}, which does not exist")
            elif n == top:
                fails.append(f"{label} refers to itself (step {n}). Name the step the reader goes to next")
        # A check step says what to do when the check fails (SAND2021-0153 4.12)
        fw = first_word(action or "").lower()
        acts = (action or "").lower()
        is_check = fw in CHECK_VERBS or re.search(r"\b(?:and|then) (?:check|verify|confirm|test)\b", acts)
        if is_check:
            mine = content_words(action or "")
            later = [x for x in items[i + 1:i + 8] if x["kind"] != "callout"]
            tops, found = 0, False
            for k, x in enumerate(later):
                if x["kind"] == "step":
                    tops += 1
                    if tops > 2:
                        break
                has_if = re.match(r"^(?:[A-Z][A-Za-z' ]{1,40}:\s+)?(IF|WHEN|If|When)\b", x["text"]) or (
                    x["kind"] == "table" and re.search(r"\b(IF|If|THEN|Then)\b", x["text"]))
                if has_if and (k == 0 or mine & content_words(x["text"])):
                    found = True
                    break
            if not found and any(mine & content_words(l) for l in isgw):
                found = True
            if not found:
                fails.append(f"{label} is a check with no path for when it fails. Add an IF line under it, or an 'If something goes wrong' entry about the same thing (SAND2021-0153 4.12)")

    # Step references outside the steps, the steps each role is given, and steps after the one that ends it
    for part in ("scope", "responsibilities", "what you need", "before you start", "safety", "if something goes wrong", "done when"):
        ptext = " ".join(sections.get(part, []))
        for n in sorted(set(ref_nums(ptext))):
            if n > n_steps or n < 1:
                fails.append(f"{part.capitalize()} refers to step {n}, which does not exist")
    given = {}
    for l in sections.get("responsibilities", []):
        m = re.match(r"^\s*[-*]\s+([^:]{1,40}):\s*(.*)$", l)
        if m and re.search(r"\bsteps?\b", m.group(2), re.I):
            nums = set()
            for a, b in re.findall(r"\b(\d+)(?:\s*(?:to|through|thru|-)\s*(\d+))?", m.group(2)):
                nums |= set(range(int(a), int(b) + 1)) if b and int(b) >= int(a) else {int(a)}
            if nums:
                given.setdefault(re.sub(r"\(.*?\)", "", m.group(1)).strip().lower(), set()).update(nums)
    ender = None
    for it in items:
        if it["kind"] != "step":
            continue
        role, cond, action, _ = split_condition(it["text"])
        if role and role.lower() in given and it["num"] not in given[role.lower()]:
            warns.append(f"step {it['num']} is done by the {role}, and Responsibilities gives the {role} step {', '.join(map(str, sorted(given[role.lower()])))}. Make the numbers match")
        if ender is not None:
            n, conditional = ender
            if conditional:
                warns.append(f"step {n} ends the procedure on a condition, and steps follow it. Add STOP or GO TO so the reader knows where that path ends")
            else:
                warns.append(f"step {it['num']} comes after step {n}, which ends the procedure. Move it before step {n}, or cut it")
            ender = None if conditional else ender
            if not conditional:
                break
        if action and ENDS.match(action.strip()) and not FLOW.search(action):
            ender = (it["num"], cond is not None)

    # Callouts (SAND2021-0153 4.13)
    for i, it in enumerate(items):
        if it["kind"] != "callout":
            continue
        t = it["text"]
        fw = first_word(t).lower()
        if fw in VERBS or CALLOUT_ORDER.match(t) or re.search(r"\b(should|must|need to|needs to|have to|has to)\b", t, re.I):
            fails.append(f"{it['type']} gives an order ('{t[:50]}'). Write it as a statement of the hazard and put the action in a step (SAND2021-0153 4.13)")
        if not any(x["kind"] != "callout" for x in items[i + 1:]):
            fails.append(f"{it['type']} ('{t[:40]}') has no step after it. A callout comes before the step it applies to (SAND2021-0153 4.13)")
        if it["type"] in ("WARNING", "CAUTION") and not CONSEQUENCE.search(t):
            warns.append(f"{it['type']} ('{t[:40]}') states no consequence. Say what happens (SAND2021-0153 4.13.1)")
        if it["type"] == "NOTE":
            j = i + 1
            while j < len(items) and items[j]["kind"] == "callout":
                if items[j]["type"] in ("WARNING", "CAUTION"):
                    fails.append(f"a NOTE comes ahead of a {items[j]['type']} at the same point. Warnings and cautions go first (SAND2021-0153 4.13.2)")
                    break
                j += 1

    # Done when, If something goes wrong, Records
    dw = " ".join(l.strip() for l in sections.get("done when", []) if l.strip())
    if "done when" in sections and not dw:
        fails.append("Done when is empty. State the end state the user can see or count")
    for v in vague_hits(dw) + [m.group(0) for m in DONE_VAGUE.finditer(re.sub(r"\"[^\"]*\"", "", dw))]:
        fails.append(f"Done when uses '{v}', a judgment word. State what the user can see or count")
    isgw_text = " ".join(sections.get("if something goes wrong", []))
    for v in vague_hits(isgw_text):
        fails.append(f"If something goes wrong uses '{v}', a judgment word")
    if EXCEPTION.search(isgw_text):
        fails.append(f"If something goes wrong uses '{EXCEPTION.search(isgw_text).group(0)}' for a condition. Write IF ... THEN ... (SAND2021-0153 4.3)")
    for part in ("if something goes wrong", "done when"):
        ptext = " ".join(sections.get(part, []))
        if ";" in ptext:
            fails.append(f"{part.capitalize()} has a semicolon. Split the line")
        if re.search(r"\b(should|shall)\b", ptext, re.I):
            fails.append(f"{part.capitalize()} uses 'should' or 'shall'. Write the action or the state")
    rec = " ".join(l.strip() for l in sections.get("records", []) if l.strip())
    if rec and not RETENTION.search(rec):
        warns.append("Records does not say how long each record is kept (EPA QA/G-6 4.2 h)")

    # References both ways (EPA QA/G-6 4.2, section 5)
    listed = set()
    for l in sections.get("references", []):
        m = re.match(r"^\s*[-*]?\s*\[(\d+)\]\s+\S", l)
        if m:
            listed.add(m.group(1))
    cited = set()
    for s, ls in sections.items():
        if s == "references":
            continue
        cited |= set(re.findall(r"\[(\d+)\]", " ".join(ls)))
    for c in sorted(cited - listed):
        fails.append(f"[{c}] is cited and not listed under References (EPA QA/G-6 4.2, section 5)")
    for c in sorted(listed - cited):
        fails.append(f"[{c}] is listed under References and never cited in the text (EPA QA/G-6 4.2, section 5)")

    # People, secrets, dashes, lifted lines
    body = raw
    for m in COURTESY.finditer(body):
        fails.append(f"a person's name ('{m.group(0)}'). Write the role, or {'<PERSON>'} where a person must be told apart")
    for m in re.finditer(r"\b([A-Z][a-z]+)\b", body):
        if m.group(1) in FIRST_NAMES and not PLACE_NEXT.match(body[m.end():]):
            fails.append(f"a person's name ('{m.group(1)}'). Write the role, such as 'the shift lead'")
            break
    if SSN.search(body):
        fails.append("an SSN shaped number. Never put an ID number in a procedure")
    if PHONE.search(body):
        fails.append(f"a phone number ('{PHONE.search(body).group(0)}'). Name the role and where the number is posted")
    for sent in re.split(r"(?<=[.!?])\s+|\n", body):
        if SECRET_WORD.search(sent) or (SECRET_PLACE.search(sent) and DIGITS.search(PHONE.sub("", SSN.sub("", sent)))
                                         and not re.search(r"\b(?:step|steps|room|door|suite|page|shelf|aisle)\s+\d", sent, re.I)):
            fails.append(f"a code or password in the text ('{sent.strip()[:50]}'). Say where the user gets it, never the code")
            break
    if chr(0x2014) in body or chr(0x2013) in body:
        fails.append("an em or en dash. Rewrite the sentence")
    if re.search(r"\w -- \w|\w--\w", body):
        warns.append("a double hyphen used as a dash. Rewrite the sentence")
    appr = header.get("approved by", "")
    appr_bare = re.sub(r"\(.*?\)", "", appr).strip(" ,").lower()
    if appr and appr_bare in ("", "yes", "no", "approved", "n/a", "na", "none"):
        fails.append(f"'Approved by: {appr}' names no approver. Write the approver's role and '(not yet approved)'")
    if re.search(r"\bapproved\b", appr, re.I) and not re.search(r"\bnot yet approved\b", appr, re.I) and (
            re.search(r"\[CONFIRM", body) or sections.get("open questions")):
        fails.append("Approved by claims approval while CONFIRM marks or open questions remain. A draft reads '(not yet approved)'")
    low_body = body.lower()
    for phrase in LIFTED:
        if phrase.lower() in low_body:
            fails.append(f"a step lifted from the exemplar ('{phrase[:40]}'). The exemplar teaches shape, never content")
    shall = len(re.findall(r"\bshall\b", body, re.I))
    if shall:
        warns.append(f"'shall' {shall} times. Use 'must' (Plain Language Guidelines III.a.1.iv)")
    inline = re.findall(r"\[CONFIRM:[^\]]*\]", body)
    oq = [m.group(1) for l in sections.get("open questions", []) for m in [re.match(r"^\s*(\d+)\.\s+\S", l)] if m]
    for m in re.finditer(r"\[CONFIRM (\d+)\]", body):
        if m.group(1) not in oq:
            fails.append(f"[CONFIRM {m.group(1)}] points to an open question that is not in the Open questions list")
    n_open = len(inline) + len(oq)
    if n_open:
        warns.append(f"{n_open} CONFIRM mark{'s' if n_open != 1 else ''} open. The user closes each one before the procedure is approved")
    if len(inline) > 5:
        warns.append(f"{len(inline)} inline CONFIRM marks. Number the questions once in an Open questions part at the end and mark each step [CONFIRM n]")

    print(f"PROCEDURE CHECK: {path}  {kind or 'kind not stated'}, {len(steps)} steps")
    seen = set()
    for w in warns:
        if w not in seen:
            print(f"  WARN  {w}")
            seen.add(w)
    seen = set()
    for f in fails:
        if f not in seen:
            print(f"  FAIL  {f}")
            seen.add(f)
    if not fails and not warns:
        print("  clean")
    print(f"  -> {len(set(fails))} failures, {len(set(warns))} warnings")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
