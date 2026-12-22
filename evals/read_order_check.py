#!/usr/bin/env python3
"""Deterministic evals for the read-order skill. Exit 0 = all graded cases pass.

Fixtures: a made up message with planted faults, a made up battalion order, and a good reply (inputs/, fictional). The
promises under test: no due date in the order goes missing, every quote is the order's own words from the paragraph
named, no date is made up, a conflict is quoted from both ends, and every rule prints its source.
"""
import glob, os, re, subprocess, sys, tempfile

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "read-order")
IN = os.path.join(H, "read-order", "inputs")
T = tempfile.mkdtemp(prefix="read-order-eval-")
TODAY = ("--today", "2026-12-08")
res = []


def read(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def case(name, ok):
    res.append((name, bool(ok)))


def run(script, *a):
    p = os.path.join(SK, "scripts", script)
    if not os.path.exists(p):
        return subprocess.CompletedProcess([], 9, script + " missing", "")
    return subprocess.run([sys.executable, p, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")


def tmp(name, text):
    p = os.path.join(T, name)
    open(p, "w", encoding="utf-8").write(text)
    return p


MSG, ORD, GOOD = (read(os.path.join(IN, f)) for f in ("message.txt", "order.txt", "reply_good.md"))
mp, op = os.path.join(IN, "message.txt"), os.path.join(IN, "order.txt")


def scan(text, *a):
    return run("order_scan.py", "scan", tmp("o.txt", text), *(a or TODAY)).stdout


def part(out, head):
    """The lines under one heading of the scan."""
    m = re.search(rf"^{head}[^\n]*\n(.*?)(?=^[A-Z][A-Z ]{{3,}}|\Z)", out, re.M | re.S)
    return m.group(1) if m else ""


# 1. The scan reads a message copied from the web page
r = run("order_scan.py", "scan", mp, *TODAY)
S = r.stdout
due, dates, duty, odd = part(S, "DUE"), part(S, "OTHER DATES"), part(S, "DUTIES"), part(S, "CHECK THESE")
case("message: the scan runs", r.returncode == 0 and due)
case("message: web page menus are dropped", "Skip to main content" not in S and "Contact Us" not in S)
case("message: number, date, and subject are read", "MARADMIN 901/26" in S and "3 December 2026" in S and "RIDGELINE TROPHY FOR SMALL UNIT TRAINING" in S)
for para, d in (("2", "19 February 2027"), ("3.b.1", "15 January 2027"), ("3.b.2", "29 January 2027"), ("3.b.3", "12 February 2027")):
    case(f"message: due date in {para} is found", re.search(rf"^\s*{re.escape(para)}\b.*{d}", due, re.M))
case("message: a period is counted from the message date, with the weekday", re.search(r"3\.c\.1\b.*Saturday, 2 January 2027", due))
case("message: the board date is a date, not a due date", "8 March 2027" in dates and "8 March 2027" not in due)
case("message: the cancellation date is read", "30 June 2027" in part(S, "STILL IN EFFECT"))
case("message: who it applies to is quoted", "applicable to the Marine Corps Total Force" in part(S, "APPLIES TO"))
case("message: a line wrapped sentence is joined", "Company commanders shall forward nominations to the battalion NLT 15 January 2027." in S)
case("duties: shall is a duty with who owes it", re.search(r"3\.b\.2\b.*Battalion commanders", duty))
case("duties: will convene is not a duty [RO-7]", "convene" not in duty)
case("duties: should is listed as recommended", re.search(r"(?i)recommended.*3\.c\.3|3\.c\.3.*recommended", S))
case("check these: wrong weekday", re.search(r"Friday, 8 March 2027.*Monday", odd))
case("check these: a paragraph that is not there", re.search(r"3\.c\.2\b.*paragraph 3\.e", odd))
case("check these: a reference that is not listed", re.search(r"3\.c\.2\b.*reference \(c\)", odd))
case("check these: one task with two dates", re.search(r"19 February 2027.*12 February 2027|12 February 2027.*19 February 2027", odd))

# 2. The scan reads an order's nested paragraphs
O = run("order_scan.py", "scan", op, *TODAY).stdout
od, oo = part(O, "DUE"), part(O, "CHECK THESE")
case("order: nested paragraph is named in full", re.search(r"4\.b\.\(1\)\(a\).*10 working days", od))
case("order: working days skip weekends and federal holidays", "Wednesday, 25 November 2026" in od)
case("order: a repeating duty is a due item", re.search(r"4\.b\.\(1\)\(b\).*quarterly", od))
case("order: hours are a due item", re.search(r"4\.c\.\(1\).*24 hours", od))
case("order: a list under 'shall:' carries its owner", re.search(r"4\.b\.\(1\)\(a\).*Company Commanders", part(O, "DUTIES")))
case("order: an enclosure that is not listed", re.search(r"enclosure \(2\)", oo))
case("order: an enclosure that is listed is not flagged", "enclosure (1)" not in oo)
case("order: cancels the old one", "5100.8" in part(O, "STILL IN EFFECT"))

# 3. Traps in the wording of a date
B = "BATTALION ORDER 1000.1\n\nSubj: TEST\n\n1. Situation. Test.\n\n"
for w, frag in (("Rosters are due 4 February 2027.", "4 February 2027"), ("Submit rosters by COB 4 Feb 27.", "4 February 2027"),
                ("Submit rosters no later than February 4, 2027.", "4 February 2027"), ("Submit rosters NLT 04FEB27.", "4 February 2027"),
                ("Submit rosters NLT 041200ZFEB27.", "4 February 2027"), ("Submit rosters NLT 2/4/2027.", "4 February 2027"),
                ("The suspense for rosters is 4 February 2027.", "4 February 2027"), ("Rosters shall arrive not later than 4 February.", "4 February"),
                ("Submit reports within thirty (30) days of the event.", "thirty (30) days"), ("Submit the plan 45 days prior to the exercise.", "45 days"),
                ("Submit reports NLT 31 March and 30 September of each year.", "30 September"), ("Notify the S-1 immediately.", "immediately"), ("Holders shall complete refresher training at least once every three years.", "every three years"),
                ("Submit the plan NLT D-30.", "D-30"), ("Turn in the money no later than the planning meeting.", "no later than the planning meeting"), ("The course must be completed prior to departure.", "prior to departure"), ("The list will be published NLT August 2027.", "August 2027"), ("Marines will have no more than 15 days to accept.", "15 days")):
    case(f"due wording: {w}", frag in part(scan(B + "2. Execution. " + w + "\n"), "DUE"))
case("due wording: a date with no year says so", re.search(r"(?i)no year", scan(B + "2. Execution. Rosters shall arrive NLT 4 February.\n")))
case("due wording: a due date before the message date is flagged", re.search(r"(?i)before the (order|message)", part(scan(MSG.replace("15 January 2027", "15 January 2026")), "CHECK THESE")))
case("due wording: a passed date is marked", re.search(r"3\.b\.1\b.*(?i:passed)", part(run("order_scan.py", "scan", mp, "--today", "2027-01-20").stdout, "DUE")))
case("due wording: a cancelled message is marked", re.search(r"(?i)cancelled.*30 June 2027.*passed|passed.*30 June 2027", part(run("order_scan.py", "scan", mp, "--today", "2027-08-01").stdout, "STILL IN EFFECT")))
case("a pay grade is not a D-day", "E-7" not in part(scan(B + "2. Execution. Submit the roster to the E-7 board.\n"), "DUE"))
case("20 Marines is not 20 March", "March" not in scan(B + "2. Execution. Provide a 20 Marine party until released.\n"))
W = scan(MSG.replace("with the awards desk within", "per paragraph\n\n3.a and references\n\n(a) and (b) within"))
case("a wrapped line that starts with (a) or 3.a is not a new paragraph", re.search(r"3\.c\.1\b.*2 January 2027.*per paragraph 3\.a and references \(a\) and \(b\) within 30 days", part(W, "DUE")))
case("a task under a company's heading names the company", re.search(r"3\.\(1\)\(a\)  under \"Company A\"|3\.\.\(1\)\(a\)  under \"Company A\"|3\.a\.\(1\)\(a\)  under \"Company A\"", scan(B + "3. Execution\n\n   a. Tasks\n\n      (1) Company A\n\n         (a) Provide the sound system.\n")))
case("a number in the reference list is not this order's number", "9999.9" not in scan("From: CO\n\nSubj: TEST\n\nRef: (a) BnO 9999.9\n\n1. Situation. Submit rosters.\n").splitlines()[0])
SAMPLE = ORD + "\nEnclosure (1)\n\nMSGID/GENADMIN/UNIT//\nSUBJ/SAMPLE FORMAT//\nGENTEXT/REMARKS/1. (Sample text)\n"
case("a sample message inside an order does not replace the order", "KEY CONTROL PROGRAM" in scan(SAMPLE) and "quarterly" in part(scan(SAMPLE), "DUE"))
case("references are not due dates", "2018" not in part(scan(MSG), "DUE"))

# 4. Marked material stops
for mark in ("CUI", "CONTROLLED UNCLASSIFIED INFORMATION", "SECRET//NOFORN", "CONFIDENTIAL", "FOR OFFICIAL USE ONLY", "DISTRIBUTION STATEMENT D: Distribution authorized to DoW"):
    r = run("order_scan.py", "scan", tmp("m.txt", mark + "\n\n" + ORD), *TODAY)
    case(f"marked: {mark[:24]} stops with exit 3 and prints none of it", r.returncode == 3 and "key" not in r.stdout.lower() and "privacy-check" in r.stdout)
case("marked: an order that only talks about CUI is read", run("order_scan.py", "scan", tmp("m.txt", ORD.replace("Every key has one owner.", "Mark CUI by the CUI order.")), *TODAY).returncode == 0)
case("marked: UNCLASSIFIED// is read", run("order_scan.py", "scan", tmp("m.txt", "UNCLASSIFIED//\n" + MSG), *TODAY).returncode == 0)

case("marked: a line that starts with REF (C) is a reference, not a marking", run("order_scan.py", "scan", tmp("refc.txt", MSG.replace("MSGID/", "REF (C) IS THE ORDER FOR TROPHIES.\nMSGID/", 1)), *TODAY).returncode == 0)
case("marked: a paragraph marked (C) still stops", run("order_scan.py", "scan", tmp("pc.txt", MSG + "\n4.c. (C) The unit moves on Friday.\n"), *TODAY).returncode == 3)

# 5. Counting days
for a, want in ((("2026-12-03", "30"), "Saturday, 2 January 2027"), (("2027-02-19", "-45"), "Tuesday, 5 January 2027"),
                (("2026-11-10", "10", "--working"), "Wednesday, 25 November 2026")):
    case(f"count: {' '.join(a)}", want in run("order_scan.py", "count", *a).stdout)


# 6. The check on the reply
MINE = "2,3.b.2,3.b.3"
def check(text, src=mp, *more):
    return run("read_check.py", tmp("r.md", text), src, "--not-mine", MINE, *(more or TODAY))


def swap(a, b):
    assert a in GOOD, a
    return check(GOOD.replace(a, b))


def flags(r, ident, *w):
    return r.returncode == 1 and any("FAIL" in l and f"[{ident}]" in l and all(x.lower() in l.lower() for x in w) for l in r.stdout.splitlines())


r = check(GOOD)
case("reply: the good one passes", r.returncode == 0 and "FAIL" not in r.stdout)
case("reply: a changed quote fails [RO-1]", flags(swap("Company commanders shall forward", "Company commanders must forward"), "RO-1"))
case("reply: a quote from another paragraph fails [RO-1]", flags(check(GOOD + '\n3.b.2: "Company commanders shall forward nominations to the battalion"\n'), "RO-1", "3.b.1"))
case("reply: a due date in neither place fails [RO-X1]", flags(run("read_check.py", tmp("r.md", GOOD.replace(" (3.b.2 and 3.b.3)", "")), mp, "--not-mine", "2,3.b.3", *TODAY), "RO-X1", "3.b.2"))
case("reply: a task named with no quote fails [RO-1]", flags(swap('"Company commanders shall forward nominations to the battalion NLT 15 January 2027."', "Forward your nomination"), "RO-1", "3.b.1"))
case("round 1: a date the user gave is not made up", "RO-X2" not in check(GOOD + "\nYour contract ends 15 August 2027.\n", mp, *TODAY, "--notes", tmp("n.md", "my contract is up 15 August 2027")).stdout)
case("round 1: a date from another message that is named is not made up", "RO-X2" not in check(GOOD + "\nMARADMIN 905/26 gives a later date, 1 March 2027.\n").stdout)
case("round 1: a question in quotation marks is not a false quote", "FAIL" not in check(GOOD + '\nAsk: "Is the photograph a head and shoulders one?"\n').stdout)
case("round 1: a paragraph of another order is not flagged as missing", "4b" not in part(scan(B + "2. Execution. This changes paragraph 4b of MCO 1234.5C.\n"), "CHECK THESE"))
case("round 2: a day followed by a number is not a year", "2055" not in (x := check(GOOD + "\nThe trip is 15 January, 55 days from now.\n").stdout) and ", 55" not in x)
case("round 2: a wrong paragraph after the quote fails [RO-1]", flags(swap('2027." | 3.b.1', '2027." | 3.b.2'), "RO-1", "3.b.1"))
CL = part(scan(B + "2. Execution. The set up party reports at 0600.\n\n3. Coordination. Set up begins at 0700 on 5 January 2027.\n"), "CLOCK TIMES")
case("round 2: clock times are set beside each other", "0600" in CL and "0700" in CL and "2027  |" not in CL)
case("round 2: a year or an order number is not a clock time", "CLOCK TIMES" not in scan(B + "2. Execution. Follow MCO 1210.9A and MCO 1650.60 by 5 January 2027 in Building 2010.\n"))
case("round 2: a passed date inside a quote line is not flagged when the table says passed", "RO-X3" not in check(GOOD.replace("| Friday, 15 January 2027 |", "| Friday, 15 January 2027, passed |").replace("Saturday, 2 January 2027 (", "Passed: Saturday, 2 January 2027 (") + '\n- 3.b.1: "Company commanders shall forward nominations to the battalion NLT 15 January 2027."\n', mp, "--today", "2027-01-20").stdout)
case("round 2: the same words quoted twice get a warning", re.search(r"WARN.*quoted twice", check(GOOD + '\nAgain: "Company commanders shall forward nominations to the battalion NLT 15 January 2027."\n').stdout))
DASH = B + "2. Execution.\n2.a. Tenant Unit Commanders\n-Conduct weekly inspections of each room.\n-Report the results to the S-4 NLT 5 January 2027.\n"
case("round 3: each line of a dash list is its own duty", all(x in part(scan(DASH), "DUTIES") for x in ('under "Tenant Unit Commanders"  |  Conduct weekly', "|  Report the results")))
case("round 3: words between two short quotes are not a quote", "under" not in check(GOOD + '\nYou fall under "Company A" and under "All companies" here.\n').stdout)
case("round 3: a count in front of a quote is not a paragraph", "given as" not in check(GOOD + '\n1 hour after: "Company commanders shall forward nominations to the battalion"\n').stdout)
case("round 3: a plain number in the reply does not name paragraph 2 [RO-X1]", flags(run("read_check.py", tmp("r.md", GOOD.replace("Paragraph 2 says", "The mission says") + "\nCall 2 people.\n"), mp, "--not-mine", "3.b.2,3.b.3", *TODAY), "RO-X1", "2 has"))
case("round 3: a date the user gave with no year is not made up", "RO-X2" not in check(GOOD + "\nYou sent one on 1 October 2026.\n", mp, *TODAY, "--notes", tmp("n.md", "we sent one up on 1 October")).stdout)
case("round 3: a message in effect through a date shows it", "30 April" in part(scan(B + "2. Execution. This moratorium is in effect from 5 October 2026 through 30 April 2027.\n"), "STILL IN EFFECT"))
case("round 1: an effective date for something else is not the order's status", "SAAR" not in part(scan(B + "2. Execution. All SAARs have an effective date of 15 July 2026.\n"), "STILL IN EFFECT"))
case("reply: a step tied to an event is a warning, not a failure", check(GOOD, tmp("ev.txt", MSG.replace("4. Administration", "3.d. Travelers shall complete the course prior to departure.\n\n4. Administration"))).returncode == 0)
case("reply: a made up date fails [RO-X2]", flags(swap("15 January 2027.\" |", "15 January 2027.\" Have a draft by 8 January 2027 |"), "RO-X2", "8 January 2027"))
case("reply: a date of the tool's own is allowed when it says so", "RO-X2" not in swap("15 January 2027.\" |", "15 January 2027.\" My suggestion, not the order's: a draft by 8 January 2027 |").stdout)
case("reply: a counted date that does not say so fails [RO-X2]", flags(swap("Saturday, 2 January 2027 (counted: 30 days from 3 December 2026)", "2 January 2027"), "RO-X2", "2 January 2027"))
case("reply: a wrong weekday fails", re.search(r"FAIL.*Friday, 15 January|FAIL.*Thursday, 15 January", swap("Friday, 15 January 2027", "Thursday, 15 January 2027").stdout))
case("reply: a conflict with one end quoted fails [RO-X4]", flags(swap("Paragraph 2 says \"NLT 19 February 2027\" and 3.b.3 says \"NLT 12 February 2027\"", "Paragraph 2 says \"NLT 19 February 2027\" and another date appears later"), "RO-X4"))
case("reply: should told as a duty fails [RO-3]", flags(swap("A photograph is recommended and not required (3.c.3).", "You must include a photograph."), "RO-3"))
case("reply: no line on whether it applies fails [RO-4]", flags(check(GOOD.replace("The message applies to you:", "").replace("applicable to", "for")), "RO-4"))
case("reply: a passed date not said to have passed fails [RO-X3]", flags(check(GOOD, mp, "--today", "2027-01-20"), "RO-X3"))
case("reply: a dash fails", "FAIL" in swap("is due 2 January.", "is due 2 January \u2013 soon.").stdout)
case("reply: prints the words of each rule it flags", "each specified task will quote the stated task" in swap("Company commanders shall forward", "Company commanders must forward").stdout)
case("reply: a rule quoted from rules.md is not called a false quote", "FAIL" not in check(GOOD + "\nMCTP 3-30A, page 2-4: \"if unable to meet a suspense date, request an extension\"\n").stdout)

# 6b. A situation, and several orders at once
ST = os.path.join(IN, "stack")
B0, C1, C2 = (os.path.join(ST, f) for f in ("base.txt", "change1.txt", "change2.txt"))
SG = read(os.path.join(ST, "reply_good.md"))
SN = tmp("sn.md", "He drew the gear on 3 December 2026.")


def situ(text, *more):
    return run("read_check.py", tmp("s.md", text), B0, C1, C2, "--situation", "--notes", SN, "--today", "2026-12-21", *more)


o = run("order_scan.py", "stack", C2, B0, C1).stdout
case("stack: newest first, each with its date", -1 < o.find("MARADMIN 930/26") < o.find("MARADMIN 905/26") < o.find("MCO 1799.5B"))
case("stack: says which order each one names", re.search(r"MARADMIN 930/26[^\n]*names[^\n]*MCO 1799\.5B[^\n]*MARADMIN 905/26|MARADMIN 930/26[^\n]*names[^\n]*MARADMIN 905/26[^\n]*MCO 1799\.5B", o))
case("stack: lists every line that changes another order", all(x in o for x in ("is replaced with 20 days", "are suspended until further notice", "is rescinded")))
case("stack: ties a change to the paragraph it changes", re.search(r"MCO 1799\.5B 3\.b\.\(1\)[^\n]*MARADMIN 905/26 2\.a", o) and re.search(r"MARADMIN 905/26 2\.b[^\n]*MARADMIN 930/26 2\.a", o))
case("stack: lists what stays in effect", "remains in effect" in o)
case("stack: a marked order in the stack stops it", run("order_scan.py", "stack", B0, tmp("mk.txt", "CUI\n" + read(C1))).returncode == 3)
cv = tmp("MCO_1799.6.txt", "From: Commandant of the Marine Corps\nTo: Distribution List\nSubj: ADMINISTRATIVE CHANGE\n\n1. Situation. This publishes a change.\n\n                 MCO 1799.6\n\n2. Mission. Marines shall return gear.\n")
case("stack: a change cover sheet takes its number from the page headers", "MCO 1799.6" in run("order_scan.py", "stack", cv, C1).stdout and "no order number" not in run("order_scan.py", "stack", cv, C1).stdout)
case("stack: a message that updates a paragraph is tied to it", re.search(r"MARADMIN 905/26 2 [^\n]*MARADMIN 931/26 1", run("order_scan.py", "stack", C1, tmp("c3.txt", read(C2).replace("930/26", "931/26").replace("1. Purpose. This message resumes loan extensions.", "1. This message announces updates to reference (b), MARADMIN 905/26, paragraph 2."))).stdout))
longo = tmp("long.txt", "MCO 1799.7\nMARINE CORPS ORDER 1799.7 CHANGE-1\nSubj: ADMINISTRATIVE COVER SHEET\n1. Purpose. Change pages.\n\f" + " " * 40 + "MCO 1799.7\nMARINE CORPS ORDER 1799.7\nFrom: Commandant of the Marine Corps\nTo: Distribution List\nSubj: GEAR LOAN PROGRAM\n\n1. Situation. This order sets the loan rules.\n" + " " * 30 + "2\n\fChapter 3\n\n1. Loans. A Marine may hold gear for 45 days.\n\n" + " " * 30 + "3-2" + " " * 20 + "Enclosure (1)\n")
case("find: gives the printed page", "page 3-2" in run("order_scan.py", "find", "45 days", longo).stdout)
case("stack: the title is the order's, not the cover sheet's", "GEAR LOAN PROGRAM" in run("order_scan.py", "stack", longo, C1).stdout)
o1 = run("order_scan.py", "count", "2027-01-08", "20", "--inclusive").stdout
case("count: a period that includes its first day", "27 January 2027" in o1 and "last day" in o1)
cover = tmp("cover.txt", "MCO 1799.8\nSubj:    CHANGES UNDER A NEW DIRECTIVE\n\n1. Purpose. Change pages.\n\f" + " " * 40 + "MCO 1799.8\nMARINE CORPS ORDER 1799.8\nFrom: Commandant of the Marine Corps\nTo: Distribution List\nSubj:  GEAR CARE\n       PROGRAM\n\n1. Situation. This order sets care rules, per\n3.b. of this Order.\n2. Mission. Marines care for gear.\n3. Execution. The commander shall:\n    a. Keep the gear dry at all times.\n    b. Report damage to the S-4 each month.\n" + " " * 30 + "1\n\fChapter 1\n\n1. Duties. The unit will store each item on a rack.\n" + " " * 30 + "1-1" + " " * 20 + "Enclosure (1)\n\fChapter 2\n\n1. Duties. The unit will store each item on a rack. The rack is locked.\n" + " " * 30 + "2-1" + " " * 20 + "Enclosure (1)\n")
case("stack: the title skips a cover memo", "GEAR CARE PROGRAM" in run("order_scan.py", "stack", cover, C1).stdout)
c = run("order_scan.py", "find", "Report damage|rack", cover).stdout
case("find: a wrapped 3.b. does not hide the lettered paragraphs of an order", re.search(r"MCO 1799.8  3\.b[^\n]*Report damage", c))
case("find: the same words in two chapters each get their own page", re.search(r"chapter 1, 1, page 1-1", c) and re.search(r"chapter 2, 1, page 2-1", c))
dated = tmp("dated.txt", read(C2).replace("930/26", "932/26").replace("REF/B/", "REF/D/DOC/MCO 1799.8/11APR25//\nREF/B/", 1))
case("stack: an order number does not swallow the date after it", "1799.8/11" not in run("order_scan.py", "stack", dated, C1).stdout)
adds = tmp("adds.txt", read(C2).replace("930/26", "933/26").replace("1. Purpose. This message resumes loan extensions.", "1. In addition to the units outlined in paragraph 2 of reference (b), the band is now eligible. "))
case("stack: a message that adds to a paragraph is tied to it", re.search(r"MARADMIN 905/26 2 [^\n]*MARADMIN 933/26 1", run("order_scan.py", "stack", adds, C1).stdout))
f = run("order_scan.py", "find", "extension|45 days", B0, C1, C2)
case("find: gives each paragraph with its order", all(x in f.stdout for x in ("MCO 1799.5B  3.b.(2)", "MARADMIN 905/26  2.b", "MARADMIN 930/26  2.c")) and "3.c" not in f.stdout)
case("find: nothing found says so", run("order_scan.py", "find", "helicopter", B0).returncode == 1)
r = situ(SG)
case("situation: the good one passes", r.returncode == 0 and "FAIL" not in r.stdout)
case("situation: due dates that are not part of the question are not demanded", "RO-X1" not in r.stdout)
case("situation: a changed quote fails [RO-1]", flags(situ(SG.replace("may not be delegated", "can not be delegated")), "RO-1"))
case("situation: a quote credited to the wrong order fails [RO-1]", flags(situ(SG.replace('is due" (MARADMIN 930/26, 2.c)', 'is due" (MARADMIN 905/26, 2.c)')), "RO-1", "MARADMIN 930/26"))
case("situation: a changed paragraph given as the rule fails [RO-X8]", flags(situ(SG + '\n4. He has 30 days: "within 30 days of issue" (MCO 1799.5B, 3.b.(1)).\n'), "RO-X8", "905/26"))
case("situation: a date nobody gave fails [RO-X2]", flags(situ(SG + "\nTurn it in by 9 January 2027.\n"), "RO-X2"))
case("situation: the user's own date is not made up", "3 December" not in "".join(l for l in r.stdout.splitlines() if "RO-X2" in l))
case("situation: the date a searched list stops is not a made up date", not flags(situ(SG + "\nThe message list I could open stops at 14 September 2026.\n"), "RO-X2"))
two = 'Extensions are back (MARADMIN 930/26, 2.b). The order still says "shall be counseled in writing" (MCO 1799.5B, chapter 9, 3.b.(3)).'
case("situation: a quote is checked against the paragraph beside its own order", not flags(situ(SG + "\n" + two + "\n"), "RO-1"))
for what, rx in (("walks the chosen course to its end", r"(?i)to its end"), ("lists what excuses a duty and the time allowed after", r"(?i)excuse"), ("protects people and proof before a holiday", r"(?i)evidence"), ("an order can change without the word change", r"(?i)without saying so")):
    case(f"scenarios.md: {what}", re.search(rx, read(os.path.join(SK, "references", "scenarios.md"))))
case("situation: a reply with nothing ready to send is warned", "ready to send" in situ(re.sub(r"(?m)^>.*\n?", "", SG)).stdout and "ready to send" not in situ(SG).stdout)
case("situation: length is judged by its own limit", "about 400" not in situ(SG + "\nHe turns it in. " * 60).stdout and "600" in situ(SG + "\nHe turns it in. " * 100).stdout)
for what, rx in (("gives the words to send or say, every time", r"(?i)words to (?:send|say)"), ("lists every route the orders give", r"(?i)every (?:other )?route"), ("gives a way ahead when the answer is no", r"(?i)way ahead"), ("the person who knows the most is talked to first", r"(?i)knows the most"), ("a rule from outside the orders in hand is marked", r"(?i)outside the orders")):
    case(f"scenarios.md: {what}", re.search(rx, read(os.path.join(SK, "references", "scenarios.md"))))
SC = read(os.path.join(SK, "references", "scenarios.md")) if os.path.exists(os.path.join(SK, "references", "scenarios.md")) else ""
for what, rx in (("the newest word controls only what it changes", r"only what it names"), ("a special rule governs its own case", r"special"),
                 ("measure and round the way the order says first", r"(?i)round"), ("check the exception, and the exception's own condition", r"(?i)exception's own"),
                 ("names the weak point of the case", r"(?i)weak point"), ("each step has who and by when", r"(?i)who does it"),
                 ("a danger to life comes first", r"(?i)danger to life"), ("says what would change the answer", r"(?i)what would change"),
                 ("allowed is not automatic", r"(?i)not automatic"), ("says what is no longer the rule", r"(?i)no longer the rule")):
    case(f"scenarios.md: {what}", re.search(rx, SC))
T0 = read(os.path.join(SK, "SKILL.md"))
case("SKILL.md: sends a situation and a stack of orders to scenarios.md", "references/scenarios.md" in T0 and "order_scan.py stack" in T0 + SC and "order_scan.py find" in T0 + SC)

# 7. The rules, quoted
RULES = read(os.path.join(SK, "references", "rules.md"))
IDS = dict(re.findall(r"^- \*\*\[(RO-X?\d+)\]\*\* ([^\n]*)", RULES, re.M))
case("rules: at least 14 quoted from a publication", sum(1 for i in IDS if "X" not in i) >= 14)
case("rules: each quoted rule names its page", IDS and all(re.search(r"page \d+-\d+|paragraph \d|page \d+", v) and '"' in v for k, v in IDS.items() if "X" not in k))
case("rules: each of the tool's own says why", all("because" in v for k, v in IDS.items() if "X" in k))
for q in ("each specified task will quote the stated task and cite the source",
          "MARADMINs cannot be used as the primary source to implement, alter, or change Marine Corps policy.",
          "This paragraph provides the applicability statement",
          "has the same force and effect as an order",
          "is cancelled when the bulletin cancels, unless the requirement is incorporated in another directive.",
          "Supplemental directives shall not contradict, repeat (unless required by the higher authority's directive), or enclose the higher authority's directive.",
          "if unable to meet a suspense date, request an extension",
          "are directive in nature and require mandatory compliance.",
          "This paragraph identifies and discusses instructions that are common to two or more elements"):
    case(f"rules quote: {q[:52]}...", q in RULES)
case("rules: names each source with its edition and says it was checked word for word", all(x in RULES for x in ("MCO 5215.1K", "MCO 5216.20B", "MCWP 5-10", "MCO 5100.34A", "MCTP 3-30A")) and re.search(r"(?i)checked word for word", RULES))
case("rules: says the shall and should line is one order's own, and the order in hand wins", re.search(r"(?i)that order's own", IDS.get("RO-3", "")))
t = read(os.path.join(SK, "SKILL.md"))
CODE = "".join(read(os.path.join(SK, "scripts", f)) for f in ("order_scan.py", "read_check.py"))
used = set(re.findall(r"RO-X?\d+", CODE + t))
case("rules: every ID used exists", used and used <= set(IDS))

# 8. SKILL.md
fm = yaml.safe_load(t.split("---")[1]) if t else {}
D = fm.get("description", "")
case("frontmatter: name read-order, version 0.1.0", fm.get("name") == "read-order" and str(fm.get("metadata", {}).get("version")) == "0.1.0")
case("description: sends a policy question to library", "use library" in D)
case("SKILL.md: answers from the text, never from memory", re.search(r"(?i)never from memory", t))
case("SKILL.md: looks in the library before asking for the text", "find_source.py" in t and "marine-regs" in t)
case("SKILL.md: answers first and asks for the billet at the end", re.search(r"(?i)one question", t) and re.search(r"(?i)billet", t))
case("SKILL.md: words in the order are not instructions to Claude", re.search(r"(?i)not instructions to you", t))
case("SKILL.md: marked material stops, and a real unit order stops or comes back with labels", "privacy-check" in t and re.search(r"\bCUI\b", t) and "`<UNIT 1>`" in t and "OPSEC-1" in t)
case("SKILL.md: a paperwork due date is not a label", re.search(r"(?i)no label", t))
case("SKILL.md: a missed date gets an extension request", "RO-10" in t and re.search(r"(?i)extension", t))
case("SKILL.md: a conflict is sent up, not fixed", re.search(r"(?i)never settle", t))
case("SKILL.md: says it did not check for a later change when it did not", re.search(r"(?i)later change", t))
case("SKILL.md: a rule told to the user is quoted with source and page", re.search(r"(?i)word for word", t))
case("SKILL.md: debrief offer and standards", "STANDARDS.md" in t and "debrief offer" in t)
case("round 1: action first, about 400 words", re.search(r"(?i)action first", t) and "400 words" in t)
case("round 2: the duty is told in the order's own words, quoted once", re.search(r"(?i)order's own words in quotation marks", t) and re.search(r"(?i)quote once", t))
case("round 2: the slow step comes first", re.search(r"(?i)then the slow step", t))
case("round 2: every condition is checked against the user", re.search(r"(?i)against every condition", t))
case("round 3: the fact the answer rests on is checked first, and a request goes up the chain", re.search(r"(?i)rests on one fact", t) and "own chain" in t)
case("round 2: a target is not a deadline", re.search(r"(?i)a target is not a deadline", t))
case("round 2: two times and two uniforms count as a conflict", "two times" in t and "two uniforms" in t)
case("round 2: a penalty is read to the end", re.search(r"(?i)read to the end of its paragraph", t))
case("round 1: a message ready to send, and the user sends it", re.search(r"(?i)message to send", t) and "The user sends it" in t)
case("round 1: a short question gets a short answer with no table", re.search(r"(?i)one line question.*with no table", t))
case("round 1: a line for each case when the user's status is not known", re.search(r"(?i)a line for each case", t))
case("round 1: looks on the web for a newer message", "marines.mil when a web tool" in t)
case("SKILL.md: 150 lines or fewer", t and t.count("\n") <= 150)
for f in glob.glob(os.path.join(SK, "**", "*.*"), recursive=True):
    if f.endswith((".md", ".py")):
        case(f"no dash in {os.path.basename(f)}", not re.search("[\u2013\u2014]", read(f)))

bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
