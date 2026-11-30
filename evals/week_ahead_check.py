#!/usr/bin/env python3
"""Deterministic evals for the week-ahead skill: the event check that keeps an invented event out of the brief,
and the wiring the skill must carry (the rules file lines it reads, the sources, the save gate, the house
steps). Exit 0 = all pass."""
import json, os, re, subprocess, sys, tempfile

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "week-ahead")
EC = os.path.join(SK, "scripts", "event_check.py")
IN = os.path.join(H, "week-ahead", "inputs")
SE, SB = os.path.join(IN, "student_events.md"), os.path.join(IN, "student_brief.md")
res, outputs = [], []


def run(brief, events, *a):
    if not os.path.exists(EC):
        return subprocess.CompletedProcess([], 9, "", "event_check.py missing")
    r = subprocess.run([sys.executable, EC, brief, events, *a], capture_output=True, text=True)
    outputs.append(r.stdout)
    return r


def tmp(text):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(text)
    return f.name


def with_brief(text, events=SE):
    p = tmp(text)
    r = run(p, events)
    os.unlink(p)
    return r


sb = open(SB, encoding="utf-8").read()
se = open(SE, encoding="utf-8").read()

# the script
r = run(SB, SE)
res.append(("student brief is clean", r.returncode == 0 and "clean" in r.stdout))
r = run(os.path.join(IN, "employee_brief.md"), os.path.join(IN, "employee_events.md"))
res.append(("employee brief with 24 hour times is clean", r.returncode == 0 and "clean" in r.stdout))
r = run(os.path.join(IN, "student_brief_invented.md"), SE)
res.append(("an invented event fails and is named", r.returncode == 1 and "not in the event list" in r.stdout
            and "Tue 1 Dec 6:00 p.m." in r.stdout))
p = tmp(se + "- Wed 2 Dec | 3:00 p.m. | Study group |\n")
r = run(SB, p)
os.unlink(p)
res.append(("an event with no source fails", r.returncode == 1 and "no source" in r.stdout))
p = tmp(se + "- Wed 2 Dec 3:00 p.m. study group\n")
r = run(SB, p)
os.unlink(p)
res.append(("an event line out of format fails", r.returncode == 1 and "not in the event list format" in r.stdout))
r = with_brief(re.sub(r"## Owed\n(?:- .*\n)+\n", "", sb))
res.append(("a missing section fails", r.returncode == 1 and "missing section: Owed" in r.stdout))
r = with_brief(sb.replace("## Owed", "## Suggested three\n1. X.\n\n## Owed", 1))
res.append(("sections out of order fail", r.returncode == 1 and "out of order" in r.stdout))
r = with_brief(sb.rstrip("\n") + "\n4. Wash the cafe apron.\n")
res.append(("four suggestions fail", r.returncode == 1 and "Suggested three holds 4" in r.stdout))
r = with_brief(sb.replace("## Owed\n", "## Owed\n" + "- Return the library book.\n" * 15))
res.append(("a brief past one screen fails", r.returncode == 1 and "one screen" in r.stdout))
r = with_brief(sb.replace("- Sat 5 Dec: 10:00 a.m. intramural soccer.", "- Sat 5 Dec: nothing scheduled."))
res.append(("a dropped event warns and passes", r.returncode == 0 and "WARN" in r.stdout
            and "not in the brief" in r.stdout and "Intramural soccer game" in r.stdout))
r = with_brief(sb.replace("2. Write the lab 6 methods section.", "2. Write the methods section by 2:00 p.m. Wednesday."))
res.append(("a time outside By day that matches no event fails", r.returncode == 1 and "2:00 p.m." in r.stdout))
r = with_brief(sb.replace("- Mon 30 Nov: 9:00 a.m.", "- Mon 30 Nov: 1:00 p.m."))
res.append(("a real time on the wrong day fails", r.returncode == 1 and "Mon 30 Nov 1:00 p.m." in r.stdout))
r = with_brief(sb.replace("4:00 p.m. to 8:00 p.m. cafe shift", "4 p.m. to 8 p.m. cafe shift"))
res.append(("a time written without minutes matches", r.returncode == 0))
r = with_brief(sb.replace("- Sun 6 Dec: essay draft due.", "- Sun 6 Dec: essay draft due. Dentist appointment."))
res.append(("an untimed invented event fails", r.returncode == 1 and "Sun 6 Dec Dentist appointment" in r.stdout))
r = with_brief(sb.replace("11:00 a.m. writing seminar. Prep: outline", "11:00 a.m. dentist. Prep: outline"))
res.append(("an invented event reusing a real time fails", r.returncode == 1 and "Wed 2 Dec 11:00 a.m. dentist" in r.stdout))
r = with_brief(sb.replace("Lab report 6 is due Thursday at 11:59 p.m.", "The soccer game starts Saturday at 9:00 a.m."))
res.append(("a Bottom line time from another day fails", r.returncode == 1 and "9:00 a.m." in r.stdout))
r = with_brief(sb.replace("Lab report 6 is due Thursday at 11:59 p.m.", "The dentist is Sunday."))
res.append(("a Bottom line event that is not in the list fails", r.returncode == 1 and "dentist" in r.stdout))
r = with_brief(sb.replace("- Sat 5 Dec: 10:00 a.m.", "- Saturday: 10:00 a.m."))
res.append(("a By day line with no readable day fails", r.returncode == 1 and "no readable day" in r.stdout))
r = with_brief(sb.replace("- Mon 30 Nov:", "- Monday, 30 Nov:").replace("- Tue 1 Dec:", "- Tue Dec 1:"))
res.append(("other day forms read", r.returncode == 0 and "clean" in r.stdout))
r = with_brief(sb.replace("4:00 p.m. to 8:00 p.m. cafe shift", "4:00 to 8:00 p.m. cafe shift"))
res.append(("a range with one p.m. reads both ends as p.m.", r.returncode == 0 and "clean" in r.stdout))
DAYF = os.path.join(IN, "student_day.md")
r = run(DAYF, SE, "--daily", "Mon 30 Nov")
res.append(("the daily brief passes the same check", r.returncode == 0 and "clean" in r.stdout))
sd = open(DAYF, encoding="utf-8").read()
p = tmp(sd.replace("## Owed", "- 1:00 p.m. chemistry lab.\n\n## Owed"))
r = run(p, SE, "--daily", "Mon 30 Nov")
os.unlink(p)
res.append(("an event from another day fails the daily brief", r.returncode == 1 and "not in the event list" in r.stdout))
r = run(DAYF, SE)
res.append(("a daily brief checked as a week brief fails", r.returncode == 1 and "missing section: By day" in r.stdout))
p = tmp(se + "- Thu 3 Dec | 10:00 p.m. | Lab report 6 due | calendar\n")
r = run(SB, p)
res.append(("two sources with two times fail until flagged", r.returncode == 1 and "source conflict not flagged" in r.stdout))
q = tmp(sb.replace("## Owed", "- Thu 3 Dec: lab report 6 is due 10:00 p.m. on the calendar and 11:59 p.m. in the syllabus.\n\n## Owed"))
r = run(q, p)
res.append(("a flagged source conflict passes", r.returncode == 0))
os.unlink(p)
os.unlink(q)
src = open(EC, encoding="utf-8").read() if os.path.exists(EC) else ""
res.append(("no semicolons in script output", bool(src) and bool(outputs) and not any(";" in o for o in outputs)))

# the skill carries the method
t = open(os.path.join(SK, "SKILL.md"), encoding="utf-8").read() if os.path.exists(os.path.join(SK, "SKILL.md")) else ""
fm = yaml.safe_load(t.split("---")[1]) if t.startswith("---") else {}
res.append(("frontmatter well formed, version 0.2.0", fm.get("name") == "week-ahead"
            and 0 < len(str(fm.get("description", ""))) < 1024 and "week ahead" in str(fm.get("description", ""))
            and str((fm.get("metadata") or {}).get("version")) == "0.2.0"))
res.append(("house Standards paragraph", "## Standards" in t and "../../STANDARDS.md" in t and "thirteen standards" in t))
res.append(("standards version line check", "`Dolan AI standards:`" in t and "user's yes" in t))
res.append(("reads its override file first", "Overrides/week-ahead.md" in t and "what it changed" in t))
res.append(("reads exemplars for form", "Reference/Exemplars/week-ahead/" in t))
res.append(("searches INDEX.md first (standard 11)", "INDEX.md" in t and "standard 11" in t))
res.append(("checks the AI policy line before work or school sources (standard 13)",
            "AI policy" in t and "standard 13" in t and "work or school calendar" in t))
res.append(("reads the rules file's Modules and weekly lines", "Modules I need" in t and "What I handle weekly" in t))
res.append(("reads the folders and a calendar connector if present", "connected calendar" in t and "03 Study" in t
            and "01 Work or School" in t))
res.append(("events list with a source on every line, in an underscore folder",
            "_build/week-ahead/events.md" in t and "source" in t and "Never add an event" in t))
res.append(("a weekly item with no date gets no day or time", "no day and no time" in t))
res.append(("runs the event check from the skill's folder",
            "python3 <this skill's folder>/scripts/event_check.py" in t and not re.search(r"`python3? scripts/", t)))
WEEK = ["## Bottom line", "## By day", "## Conflicts and gaps", "## Owed", "## Suggested three"]
DAILY = ["## Bottom line", "## By hour", "## Owed"]
sk_heads = [l.strip() for l in t.splitlines()]
week_at = [sk_heads.index(h) for h in WEEK if h in sk_heads]
res.append(("the skill shows the week sections as ## headings, in the check's order",
            len(week_at) == 5 and week_at == sorted(week_at) and "**Bottom line.**" not in t
            and all(x in src for x in ['"Bottom line", "By day", "Conflicts and gaps", "Owed", "Suggested three"'])))
res.append(("the daily version has its own sections, name, and check", all(h in t for h in DAILY)
            and "Day Ahead.md" in t and "--daily" in t and '"Bottom line", "By hour", "Owed"' in src))
res.append(("a Modules line that is not recorded reads all folders and asks once", "not recorded" in t
            and "read all three folders" in t and "ask once which modules" in t))
res.append(("NOT SAVED leads the reply without a connected folder (standard 1)", "NOT SAVED to your computer" in t))
res.append(("Folder discipline is read from disk before the first save", "Folder discipline" in t and "from disk" in t))
res.append(("fallback archive name carries version and date", "(<version>, <DD Mon YY>)" in t))
res.append(("a conflict between sources is flagged (standard 2)", "standard 2" in t and "both times" in t))
res.append(("an unrecorded label choice is asked once and recorded", "record the answer" in t and "Label assisted work:" in t))
res.append(("a named AI policy is read, not assumed", "names a policy" in t and "Reference" in t))
res.append(("save gate: inbox then save_product.py --move (standard 1)", "00 Inbox" in t
            and 'python3 _build/save_product.py "00 Inbox/Week Ahead.md" "<topic folder>" --move' in t and "standard 1" in t))
res.append(("save fallback without save_product.py archives first", "_archive" in t and "no `_build/save_product.py`" in t))
res.append(("label line when the rules file asks", "Label assisted work: yes" in t
            and "Drafted with AI assistance (Dolan AI). The author owns the words." in t and "ask once" in t))
res.append(("never creates or moves calendar events without a go", "Never move or create a calendar event" in t))
res.append(("recurring task only on a yes, standalone prompt", "scheduled task" in t and "On a yes" in t
            and "no memory of this conversation" in t and "edit or stop" in t))
res.append(("points owed email at inbox-triage, which exists", "inbox-triage" in t
            and os.path.isdir(os.path.join(SK, "..", "inbox-triage"))))
res.append(("every script the skill names exists", bool(t) and
            all(os.path.exists(os.path.join(SK, x)) for x in re.findall(r"scripts/[\w.]+\.py", t))))
res.append(("no 24 hour clock wording from the old kit", "1900" not in t and "0600" not in t and "BLUF" not in t))
prose = re.sub(r"`[^`]*`", "", t)
res.append(("no dashes or semicolons in prose", bool(t) and not re.search("[" + chr(0x2013) + chr(0x2014) + ";]", prose)))
res.append(("American spelling", not re.search(r"\b(normalis|summaris|neighbour|colour|organis|programme|diarise)", t, re.I)))
res.append(("SKILL.md under 500 lines", 0 < t.count("\n") < 500))

# cases follow the house format, with judgment cases beside the graded ones
cases = json.load(open(os.path.join(H, "week-ahead", "cases.json"), encoding="utf-8"))
res.append(("cases in house format", all(c.get("skills") == ["dolan-ai:week-ahead"] and c.get("id")
            and c.get("query") and isinstance(c.get("files"), list) and c.get("expected_behavior") for c in cases)))
res.append(("at least three judgment cases", sum(1 for c in cases if not c.get("grader")) >= 3))

bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
