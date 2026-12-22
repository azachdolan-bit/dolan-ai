#!/usr/bin/env python3
"""Deterministic evals for the email skill. Exit 0 = all graded cases pass.

Fixture: a request for a classroom (inputs/, fictional). The promises under test: the ask and the date come first, every
fact comes from the user's notes, every flag names its rule and prints the rule's own words, and nothing is ever sent.
"""
import glob, os, re, subprocess, sys, tempfile

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "email")
IN = os.path.join(H, "email", "inputs")
T = tempfile.mkdtemp(prefix="email-eval-")
res = []


def read(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def case(name, ok):
    res.append((name, bool(ok)))


def run(*a):
    p = os.path.join(SK, "scripts", "email_check.py")
    if not os.path.exists(p):
        return subprocess.CompletedProcess([], 9, "email_check.py missing", "")
    return subprocess.run([sys.executable, p, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")


def tmp(name, text):
    p = os.path.join(T, name)
    open(p, "w", encoding="utf-8").write(text)
    return p


NOTES, GOOD, TEAMS = (read(os.path.join(IN, f)) for f in ("notes.md", "email_good.md", "teams_good.md"))


def check(text, reader="peer", notes=NOTES, *more):
    return run(tmp("m.md", text), "--reader", reader, "--notes", tmp("n.md", notes), *more)


def swap(a, b, *k):
    assert a in GOOD, a
    return check(GOOD.replace(a, b), *k)


def flags(r, ident, *w):
    return r.returncode == 1 and any("FAIL" in l and f"[{ident}]" in l and all(x.lower() in l.lower() for x in w) for l in r.stdout.splitlines())


def warns(r, ident, *w):
    return any("WARN" in l and f"[{ident}]" in l and all(x.lower() in l.lower() for x in w) for l in r.stdout.splitlines())


# 1. A good message passes
r = check(GOOD)
case("good email passes", r.returncode == 0 and "FAIL" not in r.stdout)
r = check(TEAMS, "peer", NOTES, "--teams")
case("good Teams message passes", r.returncode == 0 and "FAIL" not in r.stdout)
case("the check never says it was sent", "sent" not in r.stdout.lower().replace("never sent", "").replace("not sent", "") or "not sent" in r.stdout.lower())

# 2. The subject line
case("subject: no keyword fails [EM-X1]", flags(swap("REQUEST: Large", "Large"), "EM-X1"))
case("subject: an acronym fails [EM-3]", flags(swap("the records class on", "the SRB class on", "peer", NOTES + " SRB"), "EM-3", "SRB"))
case("subject: missing fails", flags(check(re.sub(r"Subject:.*\n", "", GOOD)), "EM-X1"))
case("subject: a label is not an acronym", "EM-3" not in swap("the records class on", "the <UNIT 1> class on").stdout)
case("subject: a reply keeps the old subject and needs no keyword", "EM-X1" not in check(GOOD.replace("REQUEST: Large", "RE: Large"), "peer", NOTES, "--reply").stdout)
case("subject: urgent in capitals fails [EM-X1]", flags(swap("REQUEST: Large", "URGENT: Large"), "EM-X1"))

# 3. The ask first, and by when
LATE = GOOD.replace("I request the large classroom on 14 January 2027 from 0800 to 1100 for our records class. Can you let me know by 8 January 2027? The instructor has to confirm travel after that.\n\n", "") \
    .replace("If someone else", "I request the large classroom on 14 January 2027 from 0800 to 1100. Can you let me know by 8 January 2027? If someone else")
case("ask: at the bottom fails [EM-1]", flags(check(LATE), "EM-1"))
case("ask: no date fails [EM-2]", flags(check(GOOD.replace(" by 8 January 2027", "").replace("on 14 January 2027 from 0800 to 1100 ", "")), "EM-2"))
for bad in ("as soon as possible", "ASAP", "at your earliest convenience", "when you get a chance"):
    case(f"ask: \"{bad}\" is not a date [EM-2]", flags(swap("by 8 January 2027", bad), "EM-2"))
r = swap("by 8 January 2027", "by [fill in: the day you need the answer]")
case("ask: a marked gap passes with a warning to fill it", r.returncode == 0 and "WARN" in r.stdout and "fill in" in r.stdout)
INFO = "To: Platoon sergeants\nSubject: INFO: Gym closes at 1800 on Friday\n\nGood morning,\n\nThe gym closes at 1800 on Friday for floor work. No reply is needed.\n\nRespectfully,\n<GRADE> <LAST>\n"
IN2 = "gym closes 1800 Friday, floor work"
r = check(INFO, "junior", IN2)
case("INFO: passes when it says nothing is needed", r.returncode == 0)
case("INFO: silent on whether anything is needed fails [EM-X2]", flags(check(INFO.replace(" No reply is needed.", ""), "junior", IN2), "EM-X2"))
case("INFO: with an ask in it fails [EM-X2]", flags(check(INFO.replace("No reply is needed.", "No reply is needed. Please send me your headcount."), "junior", IN2), "EM-X2"))

# 4. Facts
case("facts: a number not in the notes fails [EM-X3]", flags(swap("32 Marines", "34 Marines"), "EM-X3", "34"))
case("facts: a name not in the notes fails [EM-X3]", flags(swap("our records class.", "our records class with Captain Hadley."), "EM-X3", "hadley"))
case("facts: a number left out is a warning", warns(swap(" The library room seats 20, so without the large classroom I would run the class twice.", ""), "EM-X3", "20"))
r = run(tmp("m.md", GOOD), "--reader", "peer")
case("facts: with no notes, it says the facts were not checked", "not checked" in r.stdout.lower())

# 5. The closing, by who reads it
case("closing: Respectfully to a senior fails [EM-4]", flags(check(GOOD, "senior"), "EM-4", "very respectfully"))
S = GOOD.replace("Respectfully,", "Very respectfully,")
case("closing: Very respectfully to a senior passes", check(S, "senior").returncode == 0)
case("closing: V/r on a first email is a warning, because the rule is for formal e-mail [EM-5]", warns(check(GOOD.replace("Respectfully,", "V/r,"), "senior"), "EM-5"))
case("closing: V/r on a reply passes", check(GOOD.replace("Respectfully,", "V/r,").replace("REQUEST: Large", "RE: Large"), "senior", NOTES, "--reply").returncode == 0)
case("closing: Very respectfully to a junior fails [EM-4]", flags(check(S, "junior"), "EM-4"))
case("closing: a civilian gets a civilian closing [EM-4]", flags(check(GOOD, "civilian"), "EM-4", "sincerely"))
case("closing: Sincerely yours to a civilian passes", check(GOOD.replace("Respectfully,", "Sincerely yours,"), "civilian").returncode == 0)
case("closing: missing fails", flags(swap("Respectfully,\n", ""), "EM-4"))
case("sender: nobody named fails [EM-6]", flags(swap("Respectfully,\n<GRADE> <LAST>\n", "Respectfully,\n"), "EM-6"))

# 6. Length and tone
LONG = GOOD.replace("The class has 32 Marines.", "The class has 32 Marines. " + "We hold this class each year and it covers the same things every time for everyone. " * 9)
case("length: past 150 words warns [EM-7]", warns(check(LONG), "EM-7"))
case("length: a long Teams message warns [EM-7]", warns(check(TEAMS + "We hold this class each year and it covers the same things for everyone who comes. " * 4, "peer", NOTES, "--teams"), "EM-7"))
case("Teams: a subject line fails [EM-X4]", flags(check(GOOD, "peer", NOTES, "--teams"), "EM-X4"))
case("tone: a demand to a peer fails [EM-8]", flags(swap("Can you let me know by 8 January 2027?", "You must let me know by 8 January 2027."), "EM-8"))
case("tone: a task to someone who works for the user is fine", "EM-8" not in check(GOOD.replace("REQUEST:", "ACTION:").replace("Can you let me know", "You must let me know"), "junior").stdout)
case("round 1: a demand to a junior who does not work for the user fails [EM-8]", flags(swap("Can you let me know by 8 January 2027?", "You must let me know by 8 January 2027.", "junior"), "EM-8"))
for bad in ("You blew me off.", "You are lazy."):
    case(f"round 1: \"{bad}\" fails [EM-9]", flags(swap("The class has 32 Marines.", "The class has 32 Marines. " + bad), "EM-9"))
case("round 1: a threat to go over someone's head is a warning [EM-9]", warns(swap("The class has 32 Marines.", "The class has 32 Marines. If not, I will take it to your first sergeant."), "EM-9"))
r = swap("If someone else books that room, please point me to them.", "1. The room.\n2. A projector.")
case("round 1: a numbered list is not a new fact", "1 is not in" not in r.stdout and "EM-X3" not in "".join(l for l in r.stdout.splitlines() if "FAIL" in l))
r = check(GOOD, "peer", NOTES.replace(" 2027", ""))
case("round 1: a year added to a date is a warning, not a failure", r.returncode == 0 and warns(r, "EM-X3", "2027"))
r = check(GOOD.replace("REQUEST: Large classroom for the records class", "REQUEST: <COUNT 1> chairs for the records class"), "peer", NOTES + " <COUNT 1> chairs, <COUNT 2> tables")
case("round 1: digits inside a label are not counts", not any("not in the message" in l for l in r.stdout.splitlines()))
r = check(GOOD.replace("The class has 32 Marines.", "1st Platoon has 8 of 11 trucks up."), "peer", NOTES + " 1st Platoon has 8 of 11 trucks up")
case("round 1: real unit details with no label are a warning [EM-X5]", warns(r, "EM-X5", "1st platoon"))
PLUS = lambda x: swap("The class has 32 Marines.", "The class has 32 Marines. " + x)
for x in ("My platoon has 8 trucks out of 11 working.", "We leave for the range on Friday."):
    case(f"round 2: unit detail said another way is a warning: {x}", warns(PLUS(x), "EM-X5"))
for x in ("You have blown off my request.", "This is unprofessional."):
    case(f"round 2: {x} fails [EM-9]", flags(PLUS(x), "EM-9"))
case("round 2: your commander will hear about it is a warning", warns(PLUS("Your company commander will hear about it."), "EM-9"))
KITS = "To: Supply chief\nSubject: REQUEST: Tool kits by 20 January\n\nGood morning,\n\nI need 6 tool kits by 20 January. I asked two times.\n\nRespectfully,\n<GRADE> <LAST>\n"
r = check(KITS, "peer", "need 6 tool kits by 20 January, asked twice")
case("round 2: I need 6 kits is an ask", r.returncode == 0)
r = check(KITS, "peer", "need 6 tool kits by 20 January, asked 3 January and 9 January")
case("round 2: two times is a warning like twice", r.returncode == 0 and warns(r, "EM-X3", "twice"))
r = check(GOOD.replace("Can you let me know by 8 January 2027? The instructor has to confirm travel after that.", ""), "peer", NOTES)
case("round 2: an event date alone is a warning that no answer date is given [EM-2]", warns(r, "EM-2", "event"))
r = check(GOOD, "peer", NOTES + " I run 1st Platoon.")
case("round 2: a unit's number left out is not a dropped fact", not any("not in the message" in l for l in r.stdout.splitlines()))
case("round 1: an ordinary message gets no unit detail warning", "EM-X5" not in check(GOOD).stdout)
for bad in ("You failed to answer me.", "As I already told you, I need the room.", "You still haven't replied."):
    case(f"tone: \"{bad}\" fails [EM-9]", flags(swap("The class has 32 Marines.", "The class has 32 Marines. " + bad), "EM-9"))
case("a dash fails", swap("records class.", "records class \u2014 all of it.").returncode == 1)

# 7. Before it goes out
case("attachment: warns that it must be signed [EM-12]", warns(swap("The class has 32 Marines.", "The class has 32 Marines. The roster format is attached."), "EM-12"))
case("personal data: an ID number fails [EM-11]", flags(swap("The class has 32 Marines.", "The class has 32 Marines. EDIPI 1234567890.", "peer", NOTES + " EDIPI 1234567890"), "EM-11"))
r = swap("The class has 32 Marines.", "The class has 32 Marines. EDIPI 1234567890.", "peer", NOTES + " EDIPI 1234567890")
case("personal data: the number is not printed back", "1234567890" not in r.stdout)
case("personal data: limited duty warns [EM-11]", warns(swap("The class has 32 Marines.", "The class has 32 Marines. One is on limited duty."), "EM-11"))
case("labels: warns to fill them in on a government computer [EM-X5]", warns(swap("for our records class", "for the <UNIT 1> records class"), "EM-X5"))

# 8. The rules, quoted
RULES = read(os.path.join(SK, "references", "rules.md"))
IDS = dict(re.findall(r"^- \*\*\[(EM-X?\d+)\]\*\* ([^\n]*)", RULES, re.M))
case("rules: at least 15 IDs", len(IDS) >= 15)
case("rules: every sourced rule quotes its source, every tool rule says because", IDS and all((('"' in v) if not k.startswith("EM-X") else ("because" in v)) for k, v in IDS.items()))
for q in ("Put the reason for writing, the recommendation, or the conclusion of your research in the first or second sentence.",
          "As precisely as possible, identify what action you need and by when.",
          "In correspondence, do not use acronyms in the subject line.",
          "may be abbreviated in a reply to an initial e-mail",
          "keep it brief, use good taste, and observe traditional customs and courtesies.",
          "Keep e-mails as brief as possible and copy only those that you need to be include.",
          "Ask for information or action, don't command or demand.",
          "Be assertive and firm, but not attacking or blaming",
          "Transmit only from your authorized e-mail address.",
          "All e-mail containing an attachment or embedded active content must be digitally signed.",
          "the e-mail must be digitally signed and encrypted, all recipients must have an official need to know"):
    case(f"rules quote: {q[:52]}...", q in RULES)
case("rules: names each source with its edition and says it was checked word for word", all(x in RULES for x in ("SECNAV M-5216.5 CH-1", "16 MAY 2018", "MCTP 3-30A")) and re.search(r"(?i)checked word for word", RULES))
o = check(LATE).stdout
case("the check prints the words of each rule it flags", IDS.get("EM-1", "x")[:60] in o)
SCRIPT = read(os.path.join(SK, "scripts", "email_check.py"))
t = read(os.path.join(SK, "SKILL.md"))
PAT = read(os.path.join(SK, "references", "patterns.md"))
used = set(re.findall(r"EM-X?\d+", SCRIPT + t + PAT))
case("rules: every ID used exists", used and used <= set(IDS))

for i in ("EM-4", "EM-5", "EM-13", "EM-14"):
    case(f"round 1: {i} says the manual wrote it for formal e-mail", "formal e-mail" in IDS.get(i, ""))

# 9. SKILL.md
fm = yaml.safe_load(t.split("---")[1]) if t else {}
D = fm.get("description", "")
case("frontmatter: name email, version 0.1.0", fm.get("name") == "email" and str(fm.get("metadata", {}).get("version")) == "0.1.0")
case("description: says it only drafts, and sends a finished draft to edit and a mailbox to inbox-triage", all(x in D for x in ("never sends", "use edit", "use inbox-triage")))
case("SKILL.md: never sends, even when asked", re.search(r"(?i)never sends?\b", t) and re.search(r"(?i)even when (the user )?asks?", t))
case("SKILL.md: official mail goes from the user's official account", re.search(r"(?i)authorized e-mail address", t))
case("SKILL.md: a missing date is asked for, never made up", "[fill in:" in t and re.search(r"(?i)never (make|made) up", t))
case("SKILL.md: asks at most two questions before drafting", re.search(r"(?i)at most two", t) or re.search(r"(?i)two at most", t))
case("SKILL.md: unit details become labels, with a key", "`<UNIT 1>`" in t and re.search(r"(?i)label key", t) and "OPSEC-1" in t)
case("SKILL.md: says what is not a unit detail, so ordinary mail is not labeled", re.search(r"(?i)ordinary", t) and re.search(r"(?i)no label", t))
case("SKILL.md: CUI and personal records go to privacy-check first", "privacy-check" in t and re.search(r"\bCUI\b", t))
case("SKILL.md: says when a call beats an email", re.search(r"(?i)call|walk over", t) and "EM-10" in t)
case("SKILL.md: the message comes first in the reply", re.search(r"(?i)the message(,)? first", t))
case("SKILL.md: a rule told to the user is quoted with source and page", re.search(r"(?i)word for word", t))
case("SKILL.md: formal correspondence goes to naval-letter", "naval-letter" in t)
case("SKILL.md: the unit's custom wins", "Overrides/email.md" in t)
case("round 1: no file, no path, and no notes file in the reply unless asked", re.search(r"(?i)no file path", t))
case("round 2: the notes under a message stay shorter than the message", re.search(r"(?i)shorter than the message", t))
case("round 2: one thing the reader will ask next, one at most", re.search(r"(?i)reader will ask next", t) and re.search(r"(?i)one at most", t))
case("round 2: a unit detail the reader does not need is left out, not labeled", re.search(r"(?i)leave out", t) and re.search(r"(?i)fewest labels", t))
case("round 2: warm, with a greeting", re.search(r"(?i)\bwarm", t) and PAT.count("Good morning, Sir,") + PAT.count("Good afternoon, Sir,") >= 2)
case("round 2: a late answer goes to the person, not a group channel", re.search(r"(?i)group channel", t + PAT))
case("round 1: an open blank holds the debrief offer", re.search(r"(?i)no debrief offer", t))
case("round 1: reading more into the user's words is flagged", re.search(r"(?i)read more into", t))
case("round 1: asks whether an event date is the day the thing is needed", re.search(r"(?i)event date", t))
case("round 1: a formal e-mail rule is never quoted at an ordinary email as if it bound it", re.search(r"(?i)formal e-?mail", t))
case("round 1: patterns promise nothing the user did not offer", "I will get it to you" not in PAT and "stop by your office" not in PAT)
case("SKILL.md: debrief offer and standards", "STANDARDS.md" in t and "debrief offer" in t)
case("SKILL.md: 150 lines or fewer", t and t.count("\n") <= 150)
case("patterns: request, task, info, follow up, bad news, reply, Teams", all(re.search(rf"(?im)^## .*{w}", PAT) for w in ("request", "task", "info", "follow", "bad news", "reply", "teams")))
for blk in re.findall(r"```\n(Subject:.*?)```", PAT, re.S):
    kind = re.search(r"Subject: (\S+)", blk).group(1)
    who = "senior" if "Very respectfully" in blk or "V/r" in blk else "junior"
    r = run(tmp("p.md", blk), "--reader", who, *(["--reply"] if kind == "RE:" else []))
    case(f"patterns: the {kind} example passes the check", r.returncode == 0)
case("patterns: at least five examples", len(re.findall(r"```\n(Subject:.*?)```", PAT, re.S)) >= 5)
CARD = read(os.path.join(SK, "..", "privacy-check", "references", "marine-card.md"))
case("Marine card: email is named beside edit", "`email`" in CARD)
for f in glob.glob(os.path.join(SK, "**", "*.*"), recursive=True):
    if f.endswith((".md", ".py")):
        case(f"no dash in {os.path.basename(f)}", not re.search("[\u2013\u2014]", read(f)))

bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
