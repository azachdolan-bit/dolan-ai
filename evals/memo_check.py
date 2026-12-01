#!/usr/bin/env python3
"""Deterministic evals for the memo skill: the memo checker on golden and broken memos of each kind, and the
skill's wiring (the standard, the plain language extract, the house steps). Exit 0 = all pass.
Written before the skill."""
import glob, os, re, subprocess, sys, tempfile

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "memo")
CHECK = os.path.join(SK, "scripts", "memo_check.py")
IN = os.path.join(H, "memo", "inputs")
res = []


def run(path, *a):
    if not os.path.exists(CHECK):
        return subprocess.CompletedProcess([], 9, "memo_check.py missing", "")
    return subprocess.run([sys.executable, CHECK, path, *a], capture_output=True, text=True)


def body(text, *a):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(text)
    r = run(f.name, *a)
    os.unlink(f.name)
    return r


def has(r, *needles):
    out = r.stdout.lower()
    missing = [n for n in needles if n.lower() not in out]
    if missing:
        print("  not found:", missing)
    return not missing


def read(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


# 1. Golden memos pass, one of each kind, and the checker names the kind it read
for name, kind in (("memo_good", "memo"), ("action_good", "action memo"), ("info_good", "information memo"), ("file_good", "memo to file")):
    r = run(os.path.join(IN, name + ".md"))
    res.append((f"{name} passes as {kind}", r.returncode == 0 and f" {kind} " in r.stdout.lower()))

# 2. Broken memos fail for the stated reasons
r = run(os.path.join(IN, "memo_background_first.md"))
res.append(("background first fails: opener, date format, vague subject, FROM without a title", r.returncode == 1 and has(r, "background", "month spelled out", "subject", "from line")))
res.append(("background first warns: shall, filler, attachment line missing", has(r, "shall", "in order to", "attachment")))
r = run(os.path.join(IN, "action_bad.md"))
res.append(("action memo fails: no ACTION BY, no CONS, issue without the recommendation, options for a recommendation, no Disapprove, contact without phone or email",
            r.returncode == 1 and has(r, "action by", "cons", "issue", "recommendation", "disapprove", "contact")))
r = run(os.path.join(IN, "info_bad.md"))
res.append(("information memo fails: a decision block, no CONTACT, purpose opens with background", r.returncode == 1 and has(r, "decision", "contact", "background")))
r = run(os.path.join(IN, "file_bad.md"))
res.append(("memo to file fails: argues, no date in the record, asks for approval", r.returncode == 1 and has(r, "argue", "date", "approv")))
r = run(os.path.join(IN, "names_bad.md"))
res.append(("names and dashes fail", r.returncode == 1 and has(r, "name", "dash")))

# 3. Single rules on small memos
HEAD = "December 3, 2026\n\nMEMORANDUM FOR: Permits Team\n\nFROM: <AUTHOR>, Team Lead, Permits Team\n\nSUBJECT: Front Counter Coverage During the Holiday Week\n\n"
ok_body = "Starting December 21, 2026, the front counter opens at 9 a.m. instead of 8 a.m. for one week.\n"
res.append(("a minimal memo passes", body(HEAD + ok_body).returncode == 0))
long_para = "Starting December 21, 2026, the counter opens at 9 a.m. " + " ".join(["The team covers the counter in pairs each morning."] * 28) + "\n"
r = body(HEAD + long_para)
res.append(("a paragraph over 250 words fails", r.returncode == 1 and has(r, "250")))
mid_para = "Starting December 21, 2026, the counter opens at 9 a.m. " + " ".join(["The team covers the counter in pairs each morning."] * 18) + "\n"
r = body(HEAD + mid_para)
res.append(("a paragraph over 150 words warns and passes", r.returncode == 0 and has(r, "150")))
r = body(HEAD + ok_body + "\nPlease see the attached schedule.\n")
res.append(("an attachment mentioned with no Attachment line fails", r.returncode == 1 and has(r, "attachment")))
r = body(HEAD + ok_body + "\ncc:\n")
res.append(("an empty cc line fails", r.returncode == 1 and has(r, "cc")))
r = body(HEAD + "I request your approval to open at 9 a.m. the week of December 21, 2026.\n\n____  ____  ____\nApprove  Date\n")
res.append(("an approval block without Disapprove fails", r.returncode == 1 and has(r, "disapprove")))
r = body(HEAD + "The counter has been busy this year.\n\nI request your approval to open at 9 a.m. the week of December 21, 2026.\n\n____  ____  ____\nApprove  Disapprove  Date\n")
res.append(("an approval block whose ask comes after the first paragraph fails", r.returncode == 1 and has(r, "approv")))
r = body(HEAD.replace("December 3, 2026", "3 Dec 26") + ok_body)
res.append(("a date not in month day, year form fails", r.returncode == 1 and has(r, "month spelled out")))
r = body(HEAD.replace("MEMORANDUM FOR: Permits Team\n\n", "") + ok_body)
res.append(("a memo with no addressee fails", r.returncode == 1 and has(r, "memorandum for")))
r = body(HEAD + "Starting December 21, 2026, the front counter opens at 9 a.m., per Mr. Lastname.\n")
res.append(("a courtesy title and surname fails", r.returncode == 1 and has(r, "name")))
res.append(("SSN shaped number fails", body(HEAD + ok_body + "Use 123-45-6789 on the form.\n").returncode == 1))
r = body(HEAD + ok_body + "\nWe will touch base going forward to leverage the schedule.\n")
res.append(("strike words warn", r.returncode == 0 and has(r, "touch base", "going forward", "leverage")))
OQ = "\nOPEN QUESTIONS (delete before sending)\n\n1. [CONFIRM: the start date with the front desk, governs the sentence \"Starting December 21\"]\n"
r = body(HEAD + "Starting December 21, 2026, the counter opens at 9 a.m. [CONFIRM: hours]\n" + OQ)
res.append(("open CONFIRM marks warn, and one inside the text says to move it", r.returncode == 0 and has(r, "2 confirm mark", "inside the memo text")))
r = body("[CONFIRM: the start date with the front desk]\n\n" + HEAD + ok_body)
res.append(("a CONFIRM line above the memo fails: open questions go in one numbered part at the end", r.returncode == 1 and has(r, "above the memo", "open questions")))
r = body(HEAD + ok_body + OQ)
res.append(("open questions in one numbered part at the end pass a draft check and are not read as memo text", r.returncode == 0 and "inside the memo text" not in r.stdout.lower() and "attachment" not in r.stdout.lower()))
r = body(HEAD + ok_body + "\nOPEN QUESTIONS (delete before sending)\n\n[CONFIRM: the start date]\n")
res.append(("an open questions part whose questions are not numbered fails", r.returncode == 1 and has(r, "number")))
# A value the notes give is never replaced by a placeholder
CONTACT_MEMO = HEAD + ok_body + "\nFor questions, contact <AUTHOR> at ext. <EXT> or <EMAIL>.\n"


def notes(text):
    f = tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8")
    f.write(text)
    f.close()
    return f.name


n1 = notes("Counter opens late the week of Dec 21. My extension is 4417. Ask the front desk.\n")
r = body(CONTACT_MEMO, "--notes", n1)
res.append(("--notes: a placeholder whose value the notes give fails (an extension)", r.returncode == 1 and has(r, "<ext>", "4417")))
n2 = notes("Counter opens late the week of Dec 21. Reach me at counter.lead@example.org or ext. 4417.\n")
r = body(CONTACT_MEMO, "--notes", n2)
res.append(("--notes: an email placeholder fails when the notes give the address", r.returncode == 1 and has(r, "<email>", "counter.lead@example.org")))
n3 = notes("Counter opens late the week of Dec 21.\n")
res.append(("--notes: placeholders for values the notes leave out pass", body(CONTACT_MEMO, "--notes", n3).returncode == 0))
res.append(("without --notes the placeholder check does not run", body(CONTACT_MEMO).returncode == 0))
res.append(("--notes: the value written in passes", body(CONTACT_MEMO.replace("ext. <EXT>", "ext. 4417"), "--notes", n1).returncode == 0))
for n in (n1, n2, n3):
    os.unlink(n)

# 3b. Regressions from the red team review
AHEAD = "December 7, 2026\n\nMEMORANDUM FOR: <SUPERVISOR>, Section Chief, Permits Section\n\nFROM: <AUTHOR>, Permit Technician, Permits Section\n\n"
ACT = AHEAD + ("SUBJECT: ACTION: Approve Weekend Hours for the Permit Counter in January\n\nACTION BY: December 14, 2026\n\n"
       "ISSUE:\n\nShould the counter open Saturdays in January? I recommend you approve it. The schedule posts December 15.\n\n"
       "FACTS:\n\nThe counter served 212 people on weekdays last January. If you disapprove, the counter stays closed Saturdays.\n\n"
       "RECOMMENDATION:\n\nApprove Saturday hours, 9 a.m. to noon, in January 2027.\n\n"
       "PROS:\n\nWorking residents can come in without leave.\n\nCONS:\n\nIt costs 12 hours of overtime a week.\n\n"
       "CONTACT:\n\nFor further information, contact <AUTHOR>, Permits Section, at ext. <EXT>, or <EMAIL>.\n\n"
       "DECISION:\n\n____  ____  ____\nApprove  Disapprove  Date\n")
res.append(("a sound action memo passes", body(ACT).returncode == 0))
res.append(("a recommendation joined by 'or' fails", body(ACT.replace("in January 2027.", "in January 2027, or hire a temporary clerk.")).returncode == 1))
res.append(("'option year' in a recommendation is not read as options", body(ACT.replace("in January 2027.", "in January 2027, under the contract option year.")).returncode == 0))
res.append(("CONS that deny any downside fail", body(ACT.replace("It costs 12 hours of overtime a week.", "There are no downsides.")).returncode == 1))
res.append(("ACTION BY before the memo's date fails", body(ACT.replace("ACTION BY: December 14, 2026", "ACTION BY: January 5, 2025")).returncode == 1))
res.append(("a DECISION heading with no block fails", body(ACT.replace("____  ____  ____\nApprove  Disapprove  Date\n", "Let me know.\n")).returncode == 1))
res.append(("an ISSUE that opens with long running background fails", body(ACT.replace("Should the counter open Saturdays in January?", "Weekend hours have been discussed for months.")).returncode == 1))
res.append(("an ISSUE that points to the recommendation below fails", body(ACT.replace("I recommend you approve it.", "The recommendation section below covers it.")).returncode == 1))
res.append(("FROM with an office and no title fails", body(ACT.replace("<AUTHOR>, Permit Technician, Permits Section", "<AUTHOR>, Permits Section")).returncode == 1))
r = body(ACT.replace("SUBJECT: ACTION:", "SUBJECT: Action Memorandum:"))
res.append(("a variant ACTION prefix is still read as an action memo", " action memo " in r.stdout.lower() and "prefix" in r.stdout.lower()))
MEMO = AHEAD + "SUBJECT: Front Counter Hours for the Holiday Week\n\n"
res.append(("a memo that asks for approval with no block fails", body(MEMO + "Please approve opening the counter at 9 a.m. the week of December 21, 2026.\n").returncode == 1))
res.append(("a heading with no body fails", body(MEMO).returncode == 1))
res.append(("a vague first sentence with the ask in paragraph two fails", body(MEMO + "We will always try our best for the public.\n\nPlease approve the new hours.\n\n____  ____  ____\nApprove  Disapprove  Date\nComments\n").returncode == 1))
res.append(("'Please read this memo' is not a bottom line", body(MEMO + "Please read this memo. It is about the counter.\n").returncode == 1))
res.append(("good news first passes", body(MEMO + "In November the team cleared 128 permits, the most this year. Thank you.\n").returncode == 0))
res.append(("a hyphen used as a dash fails", body(MEMO + "Starting December 21, 2026, the counter opens at 9 a.m. - a sign goes up Friday.\n").returncode == 1))
r = body(MEMO + "Starting December 21, 2026, the counter opens at 9 a.m. to publicise the organisation's hours.\n")
res.append(("British spelling warns", r.returncode == 0 and has(r, "british")))
res.append(("'Dr. King Avenue' is a place, not a name", body(MEMO + "Starting December 21, 2026, the counter opens at 9 a.m. at the Dr. King Avenue entrance.\n").returncode == 0))
INFO = AHEAD + "SUBJECT: INFORMATION: Counter Hours for the Holiday Week\n\nPURPOSE:\n\nPlease approve 40 hours of overtime.\n\nFACTS:\n\nThe counter served 212 people.\n\nCONTACT:\n\nContact <AUTHOR> at ext. <EXT> or <EMAIL>.\n"
res.append(("an information memo that asks for approval fails", body(INFO).returncode == 1))
FILE = "December 7, 2026\n\nMEMORANDUM FOR RECORD\n\nFROM: <AUTHOR>, Permit Technician, Permits Section\n\nSUBJECT: Call With the Sign Vendor on the Counter Sign\n\n"
r = body(FILE + "On December 4, 2026, the sign vendor's manager and I agreed the counter sign arrives December 18. I will hang it that day.\n")
res.append(("'MEMORANDUM FOR RECORD' is read as a memo to file and passes", r.returncode == 0 and " memo to file " in r.stdout.lower()))
res.append(("a memo to file that argues fails", body(FILE + "On December 4, 2026, the sign vendor called. The vendor is unreliable and management needs to act.\n").returncode == 1))
res.append(("a memo to file whose first sentence has no date fails", body(FILE + "The sign vendor called about the sign. That was on December 4, 2026. I will hang it December 18.\n").returncode == 1))
res.append(("personal data beside a name shaped pair fails", body(FILE + "On December 4, 2026, I spoke with Firstname Lastname about a doctor's note. I will file it.\n").returncode == 1))
OPEN = "<DATE>\n\n" + AHEAD.split("\n\n", 1)[1] + "SUBJECT: Front Counter Hours for the Holiday Week\n\nStarting December 21, 2026, the counter opens at 9 a.m.\n" + OQ
res.append(("open CONFIRM lines and a placeholder date pass a draft check", body(OPEN).returncode == 0))
r = body(OPEN, "--final")
res.append(("--final fails an open CONFIRM line and a placeholder date", r.returncode == 1 and has(r, "confirm", "placeholder")))

ex = read(os.path.join(SK, "references", "exemplar.md"))
lifted = re.search(r"<!-- lifted -->\s*\n(.+?)\n", ex)
if lifted:
    r = body(HEAD + lifted.group(1).strip() + "\n")
    res.append(("a phrase lifted from the exemplar fails", r.returncode == 1 and has(r, "lifted")))
    r = body(HEAD + lifted.group(1).strip().replace("agreed", "settled") + "\n")
    res.append(("a lightly reworded exemplar line still fails as lifted", r.returncode == 1 and has(r, "lifted")))
else:
    res.append(("the exemplar marks a line the checker treats as lifted", False))
# No semicolons in user facing output, across every run above and a broken file
r = run(os.path.join(IN, "action_bad.md"))
out_lines = [l for l in r.stdout.splitlines() if l.strip()]
res.append(("checker output carries no semicolons", out_lines and not any(";" in l for l in out_lines)))

# 4. The skill's wiring
sk = read(os.path.join(SK, "SKILL.md"))
fm = yaml.safe_load(sk.split("---")[1]) if sk.startswith("---") else {}
meta = (fm or {}).get("metadata", {}) or {}
res.append(("frontmatter: name memo, version 0.2.0, signed tier", (fm or {}).get("name") == "memo" and str(meta.get("version")) == "0.2.0" and meta.get("tier") == "signed"))
res.append(("SKILL.md under 500 lines", 0 < len(sk.splitlines()) < 500))
for h in ("## Standards", "## Your own material", "## What the method stands on", "## Before you draft", "## Workflow", "## Rules", "## Scripts", "## Sources"):
    res.append((f"SKILL.md has {h}", h in sk))
res.append(("standards paragraph points to STANDARDS.md and thirteen standards", "../../STANDARDS.md" in sk and "thirteen standards" in sk))
res.append(("reads Overrides/memo.md first and says what it changed", "Overrides/memo.md" in sk and "one line" in sk))
res.append(("reads Reference/Exemplars/memo/ before the plugin's exemplar", "Reference/Exemplars/memo/" in sk))
res.append(("searches INDEX.md first", "INDEX.md" in sk))
res.append(("checks the AI policy line", "AI policy" in sk))
res.append(("save gate: 00 Inbox and save_product.py --move", "00 Inbox" in sk and "save_product.py" in sk and "--move" in sk and "_archive" in sk))
res.append(("labeling line", "Drafted with AI assistance (Dolan AI). The author owns the words." in sk and "ask before each product" in sk.lower()))
res.append(("script calls are paths from the skill folder with python3", "python3 <this skill's folder>/scripts/memo_check.py" in sk and not re.search(r"(?<![\w/])python (?!3)", sk)))
res.append(("runs the precision check from think", "../think/scripts/precision_check.py" in sk))
res.append(("four rules: assume it already failed, red team", "Assume it already failed" in sk and "red-team" in sk))
res.append(("another person is a label, never a name", "<PERSON>" in sk and "substitute.py" in sk))
own = sk.split("## Your own material", 1)[-1].split("\n## ", 1)[0]
res.append(("Your own material: the exemplar is located first and read only after the fact list is confirmed", re.search(r"(?i)located first", own) is not None and re.search(r"(?i)read only after the (numbered )?fact list is confirmed", own) is not None))
wf = sk.split("## Workflow", 1)[-1].split("\n## ", 1)[0]
steps = re.findall(r"^- \[ \] (\d+)\. (.+)$", wf, re.M)
conf = next((int(n) for n, t in steps if re.search(r"(?i)fact list", t) and re.search(r"(?i)confirms", t)), None)
exr = next((int(n) for n, t in steps if re.match(r"(?i)read the exemplar", t)), None)
res.append(("workflow: reading the exemplar is its own numbered step, right after the fact list is confirmed", conf is not None and exr == conf + 1 and not any(re.search(r"(?i)exemplar", t) for n, t in steps if int(n) == conf)))
res.append(("workflow: no step before the fact confirmation reads the exemplar", conf is not None and not any(re.search(r"(?i)read.*exemplar", t) for n, t in steps if int(n) < conf)))
res.append(("open questions go in one numbered part at the end, never above the memo", re.search(r"(?i)one numbered part at the end", sk) is not None and re.search(r"(?i)never above the memo", sk) is not None))
res.append(("a value the notes give is never replaced by a placeholder, and the check takes --notes", re.search(r"(?i)never replaced by a placeholder", sk) is not None and "--notes" in sk))
res.append(("answer first is the rule", re.search(r"answer first|bottom line", sk, re.I) is not None))

std = read(os.path.join(SK, "references", "standard.md"))
res.append(("standard has the finding table", "| Finding | Source | What the tool does |" in std))
res.append(("standard says what the research changed", "## What the research changed" in std))
res.append(("standard is numbered and sourced with URLs", re.search(r"^1\. ", std, re.M) is not None and len(re.findall(r"https?://", std)) >= 4))
res.append(("standard was chosen while the user was away, for review", "while" in std and "away" in std and "review" in std))
res.append(("standard stands on the plain language guidelines and a published memo format", "Federal Plain Language Guidelines" in std and "2221.1" in std))
res.append(("a reference over 100 lines carries contents", all(("## Contents" in read(p)) for p in glob.glob(os.path.join(SK, "references", "*.md")) if len(read(p).splitlines()) > 100)))
pl = read(os.path.join(SK, "references", "plain-language.md"))
res.append(("plain language extract ships verbatim with its public domain basis", "Start by stating the document's purpose and its bottom line." in pl and "public domain" in pl.lower()))
for p in glob.glob(os.path.join(SK, "**", "*.*"), recursive=True):
    t = read(p)
    rel = os.path.relpath(p, SK)
    if "—" in t or "–" in t:
        res.append((f"no em or en dash in {rel}", False))
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
