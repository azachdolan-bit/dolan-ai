#!/usr/bin/env python3
"""Check a feedback record written in the tool's sections (A Record to H Acknowledgment).

Usage:  python3 feedback_record_check.py <record.md> [--names <file>] [--working-label "<PERSON>"] [--assisted] [--final]

--names           a file on the user's computer with one name per line. Any hit fails. The output names the
                  record's line number, never the name.
--working-label   the label the rules file records for other people. Default: any <LABEL> in angle brackets.
--assisted        the rules file says to label assisted work. The record must carry the label line.
--final           the record is about to be filed. Any open CONFIRM mark fails.

Exit 0 = passes (warnings allowed). Exit 1 = a missing section or field, an undated, misdated, or unsourced
observation, hearsay, a trait word, blocked content, a promise, a threat, or a discipline step, a name, a dash,
a lifted line, or an open CONFIRM mark under --final.
"""
import argparse
import datetime
import os
import re
import sys

EM, EN, RSQ, LSQ = chr(0x2014), chr(0x2013), chr(0x2019), chr(0x2018)
MONTH_NAMES = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
MONTHS = r"(?:Jan(?:uary)?|Feb(?:ruary)?|Mar(?:ch)?|Apr(?:il)?|May|June?|July?|Aug(?:ust)?|Sep(?:t(?:ember)?)?|Oct(?:ober)?|Nov(?:ember)?|Dec(?:ember)?)\.?"
DATE = r"(?:\b" + MONTHS + r" \d{1,2}, \d{4}\b|\b\d{4}-\d{2}-\d{2}\b)"
PENDING = r"\[CONFIRM[^\]]*\]"
DAYS = r"\b(?:Mon|Tues|Wednes|Thurs|Fri|Satur|Sun)days?\b"
KINDS = {"expectations": "expectations", "recognition": "recognition", "correction": "correction",
         "follow up": "follow up", "follow-up": "follow up", "followup": "follow up"}
LABEL_LINE = "Drafted with AI assistance (Dolan AI). The author owns the words."

# Character and trait judgments. Each entry is a regular expression, matched on word boundaries.
TRAITS = [
    r"laz(?:y|ily|iness)", r"(?:bad|poor|negative|an) attitude", r"attitude problem", r"unreliab\w*",
    r"unmotivated", r"lack of (?:effort|motivation|initiative)", r"disrespect\w*", r"rude(?:ly|ness)?",
    r"unprofessional\w*", r"careless\w*", r"sloppy|sloppiness", r"entitled", r"toxic", r"(?:was|is|seems|being) difficult",
    r"(?:was|is|got|became|too|being) emotional", r"(?:was|is|got|became|being) defensive", r"hostil\w*",
    r"abrasive", r"immatur\w*", r"arrogan\w*", r"(?:was|is|seems|being) negative", r"insubordinat\w*",
    r"incompeten\w*", r"not a team player", r"(?:doesn't|didn't|doesnt|didnt|does not|did not) care",
    r"(?:was|is|been|being) short with", r"bad employee", r"work ethic", r"(?:causes?|creates?|stirs up) drama",
    r"aggressive\w*", r"angr(?:y|ily)", r"argumentative", r"uncooperative", r"disorganized", r"(?:was|is|seems) distracted",
    r"checked out", r"disengaged", r"dishonest\w*", r"lie[ds]|liar", r"irresponsib\w*", r"negligen\w*", r"bossy",
    r"poor judge?ment", r"slack(?:er|ing)",
]
MOTIVE = r"\b(?:probably|must have|on purpose|deliberately|chose to ignore|seems to (?:think|not)|doesn't want to|does not want to|clearly (?:doesn't|does not|didn't|did not))\b"
PUFFERY = ["outstanding", "amazing", "rock star", "rockstar", "superstar", "exceptional", "phenomenal", "incredible",
           "a natural", "best employee", "great attitude", "awesome", "best thing we"]
ABSOLUTES = ["always", "never", "constantly", "every single", "all the time"]

BLOCKED = {
    "health": r"\b(?:medical\w*|medication\w*|medicine\w*|prescription\w*|diagnosed with|diagnosis|doctors?|doctor's|physician\w*|chiropract\w*|therap(?:y|ist|ies)|surger(?:y|ies)|illness\w*|sick\w*|disabilit\w*|disabled|(?:an|reasonable|medical|workplace|her|his|their) accommodations?|mental health|health (?:condition|issue|problem|concern)s?|hospitali[sz]\w*|in the hospital|(?:back|knee|neck|chronic|joint|shoulder|wrist) (?:pain|injur\w*|problems?)|in pain|pregnan\w*|maternity|miscarriage|anxiety|depress(?:ed|ion)|ADHD|chemo\w*|COVID|migraine\w*|cancer|hard of hearing|injur(?:y|ies|ed) (?:her|his|their))\b",
    "protected leave": r"\b(?:FMLA|medical leave|family leave|parental leave|paternity leave|disability leave|bereavement|leave of absence|back from leave|on leave|jury duty|workers'? comp\w*)\b",
    "family or personal": r"\b(?:divorc\w*|child custody|custody (?:of|battle|dispute|hearing)|(?:her|his|their) (?:wife|husband|spouse|girlfriend|boyfriend|partner|kids|children|son|daughter|mother|father|mom|dad|parents?)|marriage|marital|child ?care|babysitter|new baby|caring for|funeral|family (?:problem|issue|situation|emergency|matter)s?|personal (?:problem|issue|situation|matter|life)s?|going through (?:some )?(?:stuff|things|a lot|a hard time)|(?:problems?|issues?|trouble|stuff|things) at home)\b",
    "money": r"\b(?:bankrupt\w*|wages? garnish\w*|garnishment|behind on (?:rent|bills)|eviction|money (?:trouble|problem)s?|financial (?:trouble|problem|hardship)s?|(?:her|his|their) debts?|in debt|is broke|second job)\b",
    "substance": r"\b(?:drunk|intoxicated|hung ?over|under the influence|smell(?:ed|s)? (?:of|like) (?:alcohol|liquor|beer|weed|marijuana)|(?:her|his|their) drinking|drinking on|drug (?:use|test|problem)s?|substance (?:abuse|use)|DUI|DWI|rehab(?:ilitation)? (?:program|facility|center|stay)|weed|marijuana|beers? at lunch)\b",
    "protected characteristic": r"\b(?:too old|too young|older (?:worker|employee|staff|mechanic|baker|person)s?|(?:his|her|their) age|retirement age|(?:is|turned|turns) [4-9]\d|[4-9]\d years old|racial\w*|ethnic\w*|religio\w*|pray\w*|Ramadan|Sabbath|hijab|(?:his|her|their) accent|national origin|immigra\w*|citizenship|green card|work visa|(?:his|her|their) English|sexual orientation|transgender|gay|lesbian|genetic|the only (?:woman|man|Black|white|Asian|Latina|Latino|Hispanic))\b",
    "complaint or protected activity": r"(?:\b(?:harass\w*|discriminat\w*|retaliat\w*|lawsuit|attorney|lawyer|grievance|whistle ?blow\w*|(?:HR|internal|workplace|formal) investigation|under investigation|complain\w* (?:to HR|about (?:pay|overtime|wages|safety|the manager|her manager|his manager))|went to HR|EEOC|OSHA|labor board|reported a safety|talk(?:ed|ing|s)? (?:with|to) coworkers about (?:pay|wages)|union (?:rep|representative|steward|meeting|activity|dues|card|drive)|(?:about|join|joining|joined|for|with) (?:the|a) union|labor union|unioniz\w*|shop steward|collective bargaining)\b|(?:\b(?:she|he|they)|<[A-Z_0-9]+>) (?:filed|made) (?:a |an )?(?:HR |formal )?(?:complaint|charge)\b)",
    "ID number": r"\b\d{3}-\d{2}-\d{4}\b|\bSSN\b|[Ss]ocial [Ss]ecurity number",
}
PROMISE = r"\b(?:will (?:be )?(?:promoted|fired|terminated|let go|demoted|written up|disciplined|moved up|get a raise|given a raise)|you'll be (?:up for|promoted|moved up)|up for (?:a )?(?:promotion|lead)|let (?:her|him|them|you) go|write (?:her|him|them|you) up|(?:this|your|her|his|their) job is over|lose (?:her|his|their|your) job|separation from|goes in (?:your|her|his|their) (?:file|record) and|promise[ds]? (?:her|him|them|you)|or else)\b"
DISCIPLINE_CS = r"\bPIP\b"
DISCIPLINE = r"\b(?:performance improvement plan|written warning|final warning|verbal warning|disciplinary|termination (?:of employment|letter|meeting|notice)|terminat(?:e|ed|ing) (?:her|him|them)|fire[ds]? (?:her|him|them)|unpaid suspension|suspen(?:sion|ded) (?:without pay|from work)|probation (?:notice|period extended))\b"
PAY_WORDS = r"\b(?:raise|bonus|promotion|promoted|probation\w*)\b"
DECISION = r"\b(?:whether to (?:keep|retain|fire|promote|demote)|keep or|terminat\w*|let go|separation|demotion|discipline|firing)\b"
NOT_NAMES = {"I", "The", "A", "An", "She", "He", "They", "We", "It", "This", "That", "Source", "Effect", "Expected",
             "Result", "Owner", "By", "Support", "Outcome", "Employee", "Manager", "Policy", "Kind", "Written",
             "Conversation", "Role", "Goals", "Expectations", "Next", "Check", "Success", "Period", "No", "Both",
             "Nobody", "Someone", "Customer", "Customers", "Staff", "Present", "For", "What"}
VERBS = r"(?:covered|told|said|saw|reported|noticed|asked|mentioned|found|called|texted|emailed|helped|showed|trained|complained)"
FEELINGS = r"\b(?:frustrat\w*|disappoint\w*|annoy\w*|upset|felt|feel|bother\w*|let down|irritat\w*)\b"


def parse_date(s):
    if not s:
        return None
    m = re.search(r"\b(" + MONTHS + r") (\d{1,2}), (\d{4})\b", s)
    if m:
        mon = MONTH_NAMES.index(m.group(1)[:3].lower()) + 1
        try:
            return datetime.date(int(m.group(3)), mon, int(m.group(2)))
        except ValueError:
            return None
    m = re.search(r"\b(\d{4})-(\d{2})-(\d{2})\b", s)
    if m:
        try:
            return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
        except ValueError:
            return None
    return None


def section(text, letter):
    m = re.search(r"^##\s*" + letter + r"\.\s*[^\n]*\n(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    return m.group(1) if m else None


def field(block, name):
    if block is None:
        return None
    m = re.search(r"^\s*" + name + r"\s*:\s*(.*)$", block, re.M | re.I)
    return m.group(1).strip() if m else None


def items(block):
    return [l.strip() for l in (block or "").splitlines() if re.match(r"^\s*(?:[-*]|\d+\.)\s+", l)]


def found(text, pats):
    out = []
    for p in pats:
        m = re.search(r"\b(?:" + p + r")\b", text, re.I)
        if m:
            out.append(m.group(0))
    return out


def words_in(text, words):
    return [w for w in words if re.search(r"\b" + re.escape(w) + r"\b", text, re.I)]


def short(s, n=60):
    s = re.sub(r"^\s*(?:[-*]|\d+\.)\s+", "", s)
    return s if len(s) <= n else s[:n] + "..."


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("record")
    ap.add_argument("--names")
    ap.add_argument("--working-label")
    ap.add_argument("--assisted", action="store_true")
    ap.add_argument("--final", action="store_true")
    a = ap.parse_args()
    raw = open(a.record, encoding="utf-8").read()
    text = raw.replace(RSQ, "'").replace(LSQ, "'")
    fails, warns = [], []
    A, B, C, D, E, F, G, Hs = (section(text, x) for x in "ABCDEFGH")

    # A. Record
    kind, conv_d, written_d, period = None, None, None, (None, None)
    if A is None:
        fails.append("section A (record) missing")
    else:
        for f in ("Employee", "Manager", "Conversation", "Written", "Kind", "Policy"):
            if field(A, f) is None:
                fails.append(f"section A: no {f} line")
        k = (field(A, "Kind") or "").lower().strip(" .")
        kind = KINDS.get(k)
        if field(A, "Kind") is not None and kind is None:
            fails.append(f"section A: kind '{k}' is not one of expectations, recognition, correction, follow up")
        conv = field(A, "Conversation")
        conv_d = parse_date(conv)
        if conv is not None and conv_d is None:
            fails.append("section A: the conversation line needs a date (Month D, YYYY)")
        wr = field(A, "Written")
        written_d = parse_date(wr)
        if wr is not None and written_d is None:
            fails.append("section A: the written line needs a date")
        if conv_d and written_d:
            if written_d < conv_d:
                fails.append("section A: written before the conversation took place")
            elif (written_d - conv_d).days > 14:
                warns.append(f"section A: written {(written_d - conv_d).days} days after the conversation. Say so in the record")
        pc = field(A, "Period covered")
        if pc:
            ds = [parse_date(x) for x in re.findall(DATE, pc)]
            if len(ds) == 2 and all(ds):
                period = (ds[0], ds[1])
        emp = field(A, "Employee") or ""
        if field(A, "Employee") is not None:
            label_ok = (a.working_label in emp) if a.working_label else re.search(r"<[A-Z_0-9]+>", emp)
            if not label_ok:
                fails.append("section A: the employee line carries no working label (the rules file's label, <PERSON> by default)")
        pol = field(A, "Policy")
        if pol is not None and re.search(r"not on file|\[CONFIRM", pol, re.I):
            warns.append("section A: the employer's policy is not on file. Add it to the Reference folder or close the CONFIRM mark")
        fo = field(A, "For")
        if fo and re.search(DECISION, fo, re.I):
            fails.append("section A: the For line names a decision about employment or discipline. Name the review it feeds, or cut it")

    corrective = kind in ("correction", "follow up")

    # B. Role and expectations
    if kind == "expectations":
        if B is None:
            fails.append("an expectations record needs section B (role and expectations)")
        else:
            if field(B, "Role") is None:
                fails.append("section B: no Role line")
            exp = re.search(r"^\s*Expectations\s*:(.*?)(?=^\s*Goals\s*:|\Z)", B, re.M | re.S | re.I)
            if not exp or not items(exp.group(1)):
                fails.append("section B: no expectations list")
            goals = re.search(r"^\s*Goals\s*:(.*?)(?=^\s*Next conversation\s*:|\Z)", B, re.M | re.S | re.I)
            gl = items(goals.group(1)) if goals else []
            if not gl:
                fails.append("section B: no goals")
            for g in gl:
                if not re.search(DATE + "|" + PENDING, g):
                    fails.append(f"section B: a goal with no date: {short(g)}")

    # C. Observations
    if C is None:
        if kind != "expectations":
            fails.append("section C (observations) missing")
    else:
        obs = items(C)
        if not obs and kind != "expectations":
            fails.append("section C: no observation lines (one per line, dated)")
        for l in obs:
            s = short(l)
            lead = re.match(r"^\s*(?:[-*]|\d+\.)\s+(" + DATE + r")", l)
            if not lead:
                fails.append(f"section C: undated observation (the line starts with its date): {s}")
            else:
                od = parse_date(lead.group(1))
                if od and conv_d and od > conv_d:
                    fails.append(f"section C: an observation dated after the conversation: {s}")
                if od and period[0] and not (period[0] <= od <= period[1]) and kind != "follow up":
                    warns.append(f"section C: an observation outside the period covered: {s}")
            sm = re.search(r"\bSource\s*:", l, re.I)
            if not sm:
                fails.append(f"section C: no source (I saw it, reported by a role, or a record): {s}")
            else:
                src = l[sm.end():]
                unnamed = re.search(r"\b(?:someone|somebody|unknown|heard|rumou?r|people (?:say|said)|the guys|anonymous|a (?:customer|patron|regular|guest|client|visitor|shopper)|customers|patrons|regulars|guests|clients)\b", src, re.I)
                backed = re.search(r"\bconfirmed (?:by|on|in)\b|\bI saw\b|\bthe [\w ]{0,30}?(?:log|report|records?|system|camera|schedule|calendar|count|sheet|ticket)\b", src, re.I)
                if unnamed and not backed:
                    fails.append(f"section C: hearsay. A report from someone not named by role, and not confirmed by a record or by you, stays out: {s}")
                if re.search(r"not stated|\[CONFIRM", src, re.I):
                    warns.append(f"section C: the source is open: {s}")
            if kind == "follow up":
                rm = re.search(r"\bResult\s*:\s*(met|partly met|partially met|not met)\b\.?\s*(.*)", l, re.I)
                if not rm:
                    fails.append(f"section C: a follow up item needs a Result (met, partly met, not met): {s}")
                elif len(re.findall(r"\w+", re.split(r"\bSource\s*:", rm.group(2), flags=re.I)[0])) < 3:
                    fails.append(f"section C: a follow up Result needs the fact behind it: {s}")
            else:
                if not re.search(r"\bWhat happened\s*:", l, re.I):
                    fails.append(f"section C: no What happened: {s}")
                em = re.search(r"\bEffect\s*:\s*(.*?)(?=\bSource\s*:|$)", l, re.I)
                if not em:
                    fails.append(f"section C: no effect on the work: {s}")
                else:
                    ef = em.group(1).strip(" .")
                    if not ef or re.match(r"^(?:none|n/?a|nothing)$", ef, re.I):
                        fails.append(f"section C: the effect is empty. Name the effect on the work: {s}")
                    elif re.search(FEELINGS, ef, re.I):
                        fails.append(f"section C: the effect names a feeling. Name the effect on the work: {s}")
                if kind == "correction" and not re.search(r"\bExpected\s*:", l, re.I) and not re.search(r"\(good work\)", l, re.I):
                    fails.append(f"section C: no Expected (what was expected and how the employee knew it): {s}")

    # D. Summary
    if D is None:
        if corrective:
            fails.append("section D (summary) missing")
    else:
        plain = re.sub(r"\b(?:a\.m|p\.m|Mr|Mrs|Ms|Dr|St|No|approx|e\.g|i\.e)\.", "x", D.strip(), flags=re.I)
        n = len(re.findall(r"[.!?](?:\s|$)", plain))
        if n > 3:
            fails.append(f"section D: the summary is {n} sentences. Three at most: the pattern, its effect on the work, one true strength")

    # E. Employee's response
    if E is None or not E.strip():
        fails.append("section E (employee's response) missing. Record what the employee said, or 'declined to comment'")

    # F. What was agreed
    if F is None:
        fails.append("section F (what was agreed) missing")
    else:
        for it in items(F):
            if not re.search(r"\bOwner\s*:", it, re.I):
                fails.append(f"section F: an action with no owner: {short(it)}")
            if not re.search(r"\bBy\s*:\s*(?:" + DATE + "|" + PENDING + ")", it, re.I):
                fails.append(f"section F: an action with no By date: {short(it)}")
        nxt = field(F, "Next conversation") or field(B, "Next conversation")
        if not nxt or not re.search(DATE + "|" + PENDING, nxt):
            fails.append("section F: no next conversation date")
        if corrective:
            if not items(F):
                fails.append("section F: no numbered actions")
            if field(F, "Support") is None:
                fails.append("section F: no Support line (what the manager offered, by role)")
            ck = field(F, "Check ins")
            if ck is None:
                fails.append("section F: no Check ins line (a cadence on a named day, through a date)")
            else:
                if not re.search(DAYS, ck, re.I):
                    fails.append("section F: check ins need a named day")
                if not re.search(DATE + "|" + PENDING, ck):
                    fails.append("section F: check ins need an end date")
            sc = field(F, "Success condition")
            if sc is None or not re.search(DATE + "|" + PENDING, sc):
                fails.append("section F: no success condition with a date")
            elif re.search(r"\b(?:improve\w*|better|satisfactor\w*|as judged|acceptable)\b", sc, re.I) and not re.search(r"\d", re.sub(DATE, "", sc)):
                warns.append("section F: the success condition has no measure. Name what is counted")
            if field(F, "Outcome") is None:
                fails.append("section F: no Outcome line (one sentence in terms of the work)")

    if G is None:
        warns.append("section G (employee comments) missing. Leave it for the employee")
    if Hs is None:
        fails.append("section H (acknowledgment) missing")
    elif not re.search(r"^\s*Employee\s*:", Hs, re.M | re.I):
        fails.append("section H: no employee acknowledgment line")

    # Words: traits fail in B through F. Motive, puffery, and absolutes warn.
    judged = "\n".join(x for x in (B, C, D, E, F) if x)
    t = found(judged, TRAITS)
    if t:
        fails.append(f"trait words ({', '.join(t)}). Record the incident, not the character")
    mo = re.findall(MOTIVE, judged, re.I)
    if mo:
        warns.append(f"a motive or a guess at a cause ({', '.join(sorted(set(x.lower() for x in mo)))}). Record what happened")
    p = words_in(judged, PUFFERY)
    if p:
        warns.append(f"puffery ({', '.join(p)}). Record the outcome and its number")
    ab = words_in(judged, ABSOLUTES)
    if ab:
        warns.append(f"absolute words ({', '.join(ab)}). Count the dates instead")

    # Blocked content anywhere. A bare dated referral line is the most the record carries.
    def bare_referral(m):
        return "" if not re.search(r"\b(?:for|because|about|due|after|regarding|over|with)\b", m.group(1), re.I) else m.group(0)
    scan = re.sub(r"(?im)^\s*(?:[-*]\s*)?Referred to ([^.\n]{1,80}) on " + DATE + r"\.?\s*$", bare_referral, text)
    scan = re.sub(r"(?im)^\s*Present\s*:.*$", "", scan)
    scan = scan.replace("raised a personal matter, which is kept out of this record", "")
    for name, pat in BLOCKED.items():
        m = re.search(pat, scan, 0 if name == "ID number" else re.I)
        if m:
            fails.append(f"blocked content, {name} ('{m.group(0)}'). It stays out of the record even when it is the reason")
    m = re.search(PROMISE, text, re.I)
    if m:
        fails.append(f"a promise or a threat the record cannot carry ('{m.group(0)}')")
    m = re.search(DISCIPLINE_CS, text) or re.search(DISCIPLINE, text, re.I)
    if m:
        fails.append(f"a discipline step ('{m.group(0)}'). That goes to HR under the employer's policy, outside this tool")
    pw = sorted(set(x.lower() for x in re.findall(PAY_WORDS, text, re.I)))
    if pw:
        warns.append(f"pay or status words ({', '.join(pw)}). The record states no promise about them")

    # Names
    lines = text.splitlines()
    if a.names:
        if not os.path.exists(a.names):
            fails.append("the names file was not found. Check the path")
        else:
            names = [x.strip() for x in open(a.names, encoding="utf-8") if x.strip() and not x.startswith("#")]
            hits = sorted({i + 1 for i, ln in enumerate(lines) for n in names if re.search(r"\b" + re.escape(n) + r"\b", ln, re.I)})
            if hits:
                fails.append(f"a name from the names file on line {', '.join(str(h) for h in hits)}")
    if re.search(r"\b(?:Mr|Mrs|Ms|Mx|Dr|Miss)\.? [A-Z][a-z]+", text):
        fails.append("a courtesy title with a surname. Use a role or a label")
    for m in re.finditer(r"\b([A-Z][a-z]{2,})\s+" + VERBS + r"\b", text):
        w = m.group(1)
        if w not in NOT_NAMES and not re.match(MONTHS + r"$", w):
            warns.append(f"possible name ('{w}'). Use a role or a label")

    # Lifted from the plugin's exemplar: the line after the marker, and any long line of its records
    ex = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "references", "exemplar.md")
    if os.path.exists(ex):
        ext = open(ex, encoding="utf-8").read()
        marked = [lm.group(1).strip().strip("`") for lm in re.finditer(r"<!-- lifted -->\s*\n(.+?)\n", ext)]
        fenced = "\n".join(re.findall(r"```\n(.*?)```", ext, re.S))
        longl = [x.strip() for x in fenced.splitlines() if len(x.split()) >= 8]
        body = "\n".join(x for x in (C, D, E, F) if x)
        if any(x and x in text for x in marked) or any(x in body for x in longl):
            fails.append("a line lifted from the plugin's exemplar. Write from the user's notes")

    if EM in raw or EN in raw:
        fails.append("em or en dash present")
    if a.assisted and LABEL_LINE not in text:
        fails.append(f"the label line is missing: {LABEL_LINE}")
    ids = set(re.findall(r"\[CONFIRM\s*(\d+)", text))
    cm = len(ids) + len(re.findall(r"\[CONFIRM\s*:", text))
    if cm:
        if a.final:
            fails.append(f"{cm} CONFIRM mark{'s' if cm != 1 else ''} open. Close each before the record is filed")
        else:
            warns.append(f"{cm} CONFIRM mark{'s' if cm != 1 else ''} open. Close each before the record is filed (run with --final)")
        if cm > 6:
            warns.append(f"{cm} CONFIRM marks bury the record. Ask only what changes it, and take the manager's own observations as theirs")

    seen = set()
    warns = [w for w in warns if not (w in seen or seen.add(w))]
    print(f"FEEDBACK RECORD CHECK: {a.record}  kind: {kind or 'unknown'}")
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
