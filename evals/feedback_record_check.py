#!/usr/bin/env python3
"""Deterministic evals for the feedback-record skill: the record checker on golden and broken records of each
kind, single rules on small records, and the skill's wiring (the standard, the OPM extract, the house steps).
Exit 0 = all pass. Written before the skill."""
import glob, os, re, subprocess, sys, tempfile

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "feedback-record")
CHECK = os.path.join(SK, "scripts", "feedback_record_check.py")
IN = os.path.join(H, "feedback-record", "inputs")
res = []


def run(path, *a):
    if not os.path.exists(CHECK):
        return subprocess.CompletedProcess([], 9, "feedback_record_check.py missing", "")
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


def has_quiet(r, needle):
    return needle.lower() in r.stdout.lower()


def read(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


# 1. Golden records pass, one of each kind, and the checker names the kind it read
for name, kind in (("correction_good", "correction"), ("recognition_good", "recognition"),
                   ("expectations_good", "expectations"), ("followup_good", "follow up")):
    r = run(os.path.join(IN, name + ".md"))
    res.append((f"{name} passes as {kind}", r.returncode == 0 and f"kind: {kind}" in r.stdout.lower()))

# 2. Broken records fail for the stated reasons
r = run(os.path.join(IN, "correction_bad.md"))
res.append(("correction fails: undated observation, no source, no effect, no expectation, trait words",
            r.returncode == 1 and has(r, "undated", "source", "effect", "expected", "trait")))
res.append(("correction fails: health and family content, a threat, a performance improvement plan",
            has(r, "health", "family", "let go", "performance improvement plan")))
res.append(("correction fails: no written date, no policy line, no employee's response, an incomplete plan",
            has(r, "written", "policy", "employee's response", "owner", "support", "check ins", "success condition", "next conversation")))
res.append(("correction warns: an absolute word, and no comments section", has(r, "always", "comments")))
r = run(os.path.join(IN, "recognition_bad.md"))
res.append(("recognition fails: no effect, no next conversation, an action with no date, and warns on puffery",
            r.returncode == 1 and has(r, "effect", "next conversation", "by", "outstanding", "rock star")))
r = run(os.path.join(IN, "expectations_bad.md"))
res.append(("expectations fails: no expectations list, an undated goal, no next conversation, an action with no date",
            r.returncode == 1 and has(r, "expectations", "goal", "next conversation", "by")))
r = run(os.path.join(IN, "followup_bad.md"))
res.append(("follow up fails: an item with no result and no source, an incomplete plan",
            r.returncode == 1 and has(r, "result", "source", "support", "success condition")))
r = run(os.path.join(IN, "names_bad.md"), "--names", os.path.join(IN, "names.txt"))
res.append(("names fail: a names file hit by line number, a courtesy title, an employee line with no label, a dash",
            r.returncode == 1 and has(r, "names file on line", "courtesy title", "label", "dash")))
hitline = [l for l in r.stdout.splitlines() if "names file on line" in l]
res.append(("a names file hit never prints the name", bool(hitline) and not any(n in hitline[0].lower() for n in ("jordan", "pell", "tessaly"))))
r = run(os.path.join(IN, "recognition_good.md"), "--names", os.path.join(IN, "no_such_names.txt"))
res.append(("a names file that is not there fails", r.returncode == 1 and has(r, "not found")))

# 3. Single rules on small records
HEAD = ("# Feedback record: <PERSON>\n\n## A. Record\nEmployee: <PERSON>, bike mechanic\nManager: Shop manager\n"
        "Conversation: June 2, 2026, back office, 15 minutes\nWritten: June 2, 2026\nKind: recognition\n"
        "Policy: Shop employee handbook, performance notes\n\n## C. Observations\n")
OBS = ("- May 28, 2026, service bench: What happened: <PERSON> rebuilt 3 wheels the day they came in. "
       "Effect: 3 customers rode out the same day. Source: I saw it.\n")
TAIL = ("\n## E. Employee's response\n<PERSON> said the truing stand helps.\n\n## F. What was agreed\n"
        "Next conversation: July 7, 2026.\n\n## G. Employee comments\n(left for the employee)\n\n"
        "## H. Acknowledgment\nEmployee: ________  Date: ____\nManager: ________  Date: ____\n")
res.append(("a minimal recognition record passes", body(HEAD + OBS + TAIL).returncode == 0))
ok_rules = HEAD + OBS.replace("Source: I saw it.", "Source: the county health rules log, I saw it.") + TAIL
res.append(("health rules and inspections are not health content", body(ok_rules).returncode == 0))
ref = HEAD + OBS + TAIL.replace("Next conversation", "Referred to the employee assistance program on June 2, 2026.\nNext conversation")
res.append(("a referral line with a date passes", body(ref).returncode == 0))
blocked = {
    "health": "<PERSON> said a doctor told her to rest her wrist.",
    "pregnancy": "<PERSON> is pregnant and tired in the mornings.",
    "leave": "<PERSON> took FMLA leave in April.",
    "family": "<PERSON> has child care trouble this month.",
    "money": "<PERSON> is behind on rent and has debt.",
    "substance": "<PERSON> smelled of alcohol on May 3, 2026.",
    "protected characteristic": "<PERSON> is too old to learn the new point of sale.",
    "religion": "<PERSON> leaves early for Friday prayers.",
    "complaint or investigation": "<PERSON> filed a complaint with HR about harassment.",
    "union": "<PERSON> has been talking to coworkers about the union.",
}
for kind, line in blocked.items():
    r = body(HEAD + OBS + "\n## D. Summary\n" + line + "\n" + TAIL)
    res.append((f"blocked content fails: {kind}", r.returncode == 1 and has(r, "blocked")))
res.append(("an SSN shaped number fails", body(HEAD + OBS + TAIL.replace("helps.", "helps. 123-45-6789")).returncode == 1))
for line, needle in (("<PERSON> will be promoted in the fall.", "will be promoted"),
                     ("This is a written warning.", "written warning"),
                     ("A PIP starts July 1, 2026.", "pip")):
    r = body(HEAD + OBS + TAIL.replace("Next conversation", line + "\nNext conversation"))
    res.append((f"a promise or a discipline step fails: {needle}", r.returncode == 1 and has(r, needle)))
r = body(HEAD + OBS + TAIL.replace("Next conversation", "<PERSON> asked about a raise.\nNext conversation"))
res.append(("pay and promotion words warn and pass", r.returncode == 0 and has(r, "raise")))
r = body(HEAD + OBS.replace("rebuilt 3 wheels", "was careless and rebuilt 3 wheels") + TAIL)
res.append(("a trait word in an observation fails", r.returncode == 1 and has(r, "careless")))
r = body(HEAD + OBS.replace("rebuilt 3 wheels", "always rebuilds wheels and rebuilt 3") + TAIL)
res.append(("an absolute word warns and passes", r.returncode == 0 and has(r, "always")))
for src in ("a customer told me.", "a customer's report.", "someone told me.", "heard it from the guys on the bench.", "unknown."):
    r = body(HEAD + OBS.replace("Source: I saw it.", "Source: " + src) + TAIL)
    res.append((f"hearsay fails: Source: {src}", r.returncode == 1 and has(r, "hearsay")))
r = body(HEAD + OBS.replace("Source: I saw it.", "Source: reported by the counter lead.") + TAIL)
res.append(("a report from a role passes", r.returncode == 0))
long_d = "\n## D. Summary\n" + " ".join(["<PERSON> rebuilt wheels the same day."] * 6) + "\n"
r = body(HEAD + OBS + long_d + TAIL)
res.append(("a summary over five sentences fails", r.returncode == 1 and has(r, "summary")))
mid_d = "\n## D. Summary\n" + " ".join(["<PERSON> rebuilt wheels the same day."] * 4) + "\n"
r = body(HEAD + OBS + mid_d + TAIL)
res.append(("a summary of four sentences fails", r.returncode == 1 and has(r, "three at most")))
r = body(HEAD + OBS.replace("Source: I saw it.", "Source: I saw it. Marco covered the counter.") + TAIL)
res.append(("a capitalized word before a verb warns as a possible name", r.returncode == 0 and has(r, "marco")))
r = body(HEAD + OBS + TAIL, "--assisted")
res.append(("--assisted without the label line fails", r.returncode == 1 and has(r, "drafted with ai assistance")))
r = body("Drafted with AI assistance (Dolan AI). The author owns the words.\n\n" + HEAD + OBS + TAIL, "--assisted")
res.append(("--assisted with the label line passes", r.returncode == 0))
r = body(HEAD.replace("Employee: <PERSON>", "Employee: <STAFF>") + OBS + TAIL, "--working-label", "<STAFF>")
res.append(("--working-label accepts the rules file's label", r.returncode == 0))
r = body(HEAD.replace("Policy: Shop employee handbook, performance notes", "Policy: not on file [CONFIRM: the shop's policy on performance notes]") + OBS + TAIL)
res.append(("a policy not on file warns and counts the CONFIRM mark", r.returncode == 0 and has(r, "policy", "1 confirm mark")))
r = body(HEAD.replace("Kind: recognition", "Kind: discipline") + OBS + TAIL)
res.append(("an unknown kind fails", r.returncode == 1 and has(r, "kind")))
r = body(HEAD + OBS.replace("May 28, 2026", "28/5/26") + TAIL)
res.append(("a date the checker cannot read fails as undated", r.returncode == 1 and has(r, "undated")))
r = body(HEAD + OBS + "\n## D. Summary\nThe case was full at 7:05 a.m. on three days. Two customers left at 7:15 a.m. on one day. <PERSON> closed on time.\n" + TAIL)
res.append(("a.m. and p.m. are not sentence ends in the summary count", r.returncode == 0 and not has_quiet(r, "sentences")))
GOOD = "- May 29, 2026, sales floor (good work): What happened: <PERSON> sold 2 bikes. Effect: $1,900 in sales. Source: the sales report.\n"
CORR = HEAD.replace("Kind: recognition", "Kind: correction") + OBS.replace("What happened:", "Expected: same day wheel work, per the posted bench list. What happened:") + GOOD
CORR_TAIL = TAIL.replace("Next conversation", "1. <PERSON> logs each wheel. Owner: <PERSON>. By: June 9, 2026.\nSupport: the shop manager shows the log on June 3, 2026.\nCheck ins: weekly on Mondays through June 29, 2026.\nSuccess condition: every wheel logged through June 29, 2026.\nOutcome: every wheel job is in the log.\nNext conversation")
r = body(CORR + "\n## D. Summary\nOne late wheel. One strong sale.\n" + CORR_TAIL)
res.append(("a (good work) line in a correction record needs no Expected", r.returncode == 0))
r = body(HEAD + OBS + TAIL.replace("helps.", "helps. " + " ".join(f"[CONFIRM {i}: a question]" for i in range(7))))
res.append(("more than six CONFIRM marks warn that they bury the record", r.returncode == 0 and has(r, "bury")))
# Ordinary workplace words that must not block
for line in ("<PERSON> rebuilt 2 suspension forks.", "<PERSON> diagnosed the brake rub.", "The hospitality standard was met.",
             "<PERSON> took deposits to the credit union.", "<PERSON> spent the morning organizing the parts room.",
             "The customer filed a complaint at the counter and it was resolved.", "The bike was 12 years old.",
             "<PERSON> finished the defensive driving course.", "Order 1234567890 shipped.", "The price guarantee sign was posted.",
             "<PERSON> painted the accent wall.", "The customer's wife picked up the bike.", "<PERSON> served the church group ride."):
    r = body(HEAD + OBS + "\n## D. Summary\n" + line + "\n" + TAIL)
    res.append((f"not blocked: {line}", r.returncode == 0))
# Content the red team found passing, which must fail
for line in ("<PERSON> has a knee injury.", "<PERSON> mentioned anxiety.", "<PERSON> changed medications.", "<PERSON> has a new baby.",
             "<PERSON> is 61 and slowing down.", "<PERSON> fasts for Ramadan.", "<PERSON> went to HR about the schedule.",
             "<PERSON> called OSHA.", "<PERSON> smelled like weed.", "You'll be up for lead mechanic in the spring.",
             "Another missed ticket and this job is over.", "<PERSON> was aggressive at the counter.", "<PERSON> didn't care about the tickets.",
             "<PERSON> showed laziness.", "<PERSON> met with the shop steward."):
    r = body(HEAD + OBS + "\n## D. Summary\n" + line + "\n" + TAIL)
    res.append((f"fails: {line}", r.returncode == 1))
r = body(HEAD + OBS + TAIL.replace("Next conversation", "Referred to the employee assistance program for drinking on June 2, 2026.\nNext conversation"))
res.append(("a referral line that carries detail fails", r.returncode == 1 and has(r, "blocked")))
r = body(HEAD + OBS.replace("Effect: 3 customers rode out the same day.", "Effect: I was frustrated.") + TAIL)
res.append(("an effect that names a feeling fails", r.returncode == 1 and has(r, "feeling")))
r = body(HEAD + OBS.replace("May 28, 2026", "June 9, 2026") + TAIL)
res.append(("an observation dated after the conversation fails", r.returncode == 1 and has(r, "after the conversation")))
r = body(HEAD.replace("Written: June 2, 2026", "Written: May 30, 2026") + OBS + TAIL)
res.append(("a record written before the conversation fails", r.returncode == 1 and has(r, "written before")))
r = body(HEAD.replace("Kind: recognition", "Kind: recognition\nFor: the decision on whether to keep <PERSON>") + OBS + TAIL)
res.append(("a For line that names an employment decision fails", r.returncode == 1 and has(r, "for line")))
r = body(HEAD + OBS + TAIL.replace("helps.", "helps. [CONFIRM 1: the date]"), "--final")
res.append(("--final fails an open CONFIRM mark", r.returncode == 1 and has(r, "confirm")))
r = body(HEAD + OBS + TAIL.replace("Employee: ________  Date: ____\n", ""))
res.append(("an acknowledgment with no employee line fails", r.returncode == 1 and has(r, "acknowledgment")))
FU = HEAD.replace("Kind: recognition", "Kind: follow up").replace("## C. Observations\n", "## C. Observations\n- June 1, 2026, item 1 of the May 1, 2026 plan: Result: fine. Source: I saw it.\n")
FU_TAIL = TAIL.replace("Next conversation", "1. Keep going. Owner: <PERSON>. By: July 7, 2026.\nSupport: none needed.\nCheck ins: weekly on Mondays through July 6, 2026.\nSuccess condition: every wheel logged through July 6, 2026.\nOutcome: the plan closes.\nNext conversation")
r = body(FU + "\n## D. Summary\nOne item.\n" + FU_TAIL)
res.append(("a follow up Result that is not met, partly met, or not met fails", r.returncode == 1 and has(r, "result")))
r = body(FU.replace("Result: fine.", "Result: not met.") + "\n## D. Summary\nOne item.\n" + FU_TAIL)
res.append(("a follow up Result with no fact fails", r.returncode == 1 and has(r, "fact behind it")))
r = body(FU.replace("Result: fine.", "Result: met. Every wheel was logged on 12 shifts.") + "\n## D. Summary\nOne item.\n" + FU_TAIL.replace(" through July 6, 2026.\nSuccess", ".\nSuccess"))
res.append(("check ins with no end date fail", r.returncode == 1 and has(r, "end date")))
ex = read(os.path.join(SK, "references", "exemplar.md"))
whole = re.search(r"```\n(# Feedback record.*?)```", ex, re.S)
if whole:
    r = body(whole.group(1))
    res.append(("the exemplar's whole record, copied, fails as lifted", r.returncode == 1 and has(r, "lifted")))
else:
    res.append(("the exemplar carries a whole record in a fence", False))
lifted = re.search(r"<!-- lifted -->\s*\n(.+?)\n", ex)
if lifted:
    r = body(HEAD + OBS + lifted.group(1).strip() + "\n" + TAIL)
    res.append(("a line lifted from the exemplar fails", r.returncode == 1 and has(r, "lifted")))
else:
    res.append(("the exemplar marks a line the checker treats as lifted", False))
outs = [run(os.path.join(IN, n + ".md")) for n in ("correction_bad", "recognition_bad", "expectations_bad", "followup_bad")]
lines = [l for o in outs for l in o.stdout.splitlines() if l.strip()]
res.append(("checker output carries no semicolons", bool(lines) and not any(";" in l for l in lines)))

# 4. The skill's wiring
sk = read(os.path.join(SK, "SKILL.md"))
fm = yaml.safe_load(sk.split("---")[1]) if sk.startswith("---") else {}
meta = (fm or {}).get("metadata", {}) or {}
res.append(("frontmatter: name feedback-record, version 0.2.0, signed tier",
            (fm or {}).get("name") == "feedback-record" and str(meta.get("version")) == "0.2.0" and meta.get("tier") == "signed"))
res.append(("SKILL.md under 500 lines", 0 < len(sk.splitlines()) < 500))
for h in ("## Standards", "## Your own material", "## What the method stands on", "## Before you draft", "## Workflow", "## Rules", "## Scripts", "## Sources"):
    res.append((f"SKILL.md has {h}", h in sk))
res.append(("standards paragraph points to STANDARDS.md and thirteen standards", "../../STANDARDS.md" in sk and "thirteen standards" in sk))
res.append(("reads Overrides/feedback-record.md first and says what it changed", "Overrides/feedback-record.md" in sk and "one line" in sk))
res.append(("reads Reference/Exemplars/feedback-record/ before the plugin's exemplar", "Reference/Exemplars/feedback-record/" in sk))
res.append(("searches INDEX.md first", "INDEX.md" in sk))
res.append(("checks the AI policy line", "AI policy" in sk))
res.append(("reads the employer's own policy from the Reference folder", re.search(r"employer's (?:own )?(?:performance|documentation|records)? ?polic", sk, re.I) is not None and "Reference" in sk))
res.append(("not legal or HR advice, and the disclaimer says so", re.search(r"not legal or HR advice", sk) is not None and "DISCLAIMER.md" in sk))
res.append(("save gate: 00 Inbox and save_product.py --move", "00 Inbox" in sk and "save_product.py" in sk and "--move" in sk and "_archive" in sk))
res.append(("labeling line, and ask me each time means each product", "Drafted with AI assistance (Dolan AI). The author owns the words." in sk
            and "\"Ask me each time\" means ask before each product, and the answer covers that product only." in sk and "ask once" not in sk.lower()))
res.append(("script calls are paths from the skill folder with python3",
            "python3 <this skill's folder>/scripts/feedback_record_check.py" in sk and not re.search(r"(?<![\w/])python (?!3)", sk)))
res.append(("runs the precision check from think", "../think/scripts/precision_check.py" in sk))
res.append(("four rules: assume it already failed, red team", "Assume it already failed" in sk and "red-team" in sk))
res.append(("the employee is a label, never a name", "<PERSON>" in sk and "substitute.py" in sk))
res.append(("refuses discipline and points to HR", re.search(r"performance improvement plan", sk, re.I) is not None and "HR" in sk))
res.append(("cites SBI by name as the Center for Creative Leadership's", "Situation, Behavior, Impact" in sk and "Center for Creative Leadership" in sk))
res.append(("capture-lesson is named for what comes back", "`capture-lesson`" in sk))

std = read(os.path.join(SK, "references", "standard.md"))
res.append(("standard has the finding table", "| Finding | Source | What the tool does |" in std))
res.append(("standard says what the research changed", "## What the research changed" in std))
res.append(("standard is numbered and sourced with URLs", re.search(r"^1\. ", std, re.M) is not None and len(re.findall(r"https?://", std)) >= 5))
res.append(("standard was chosen while the user was away, for review", "while" in std and "away" in std and "review" in std))
res.append(("standard stands on OPM's public guidance and cites SBI by name only",
            "Office of Personnel Management" in std and "Center for Creative Leadership" in std and "by name only" in std))
ext = read(os.path.join(SK, "references", "opm-extract.md"))
res.append(("the OPM extract ships verbatim with its public domain basis",
            "One of the most important things to remember in taking notes is to date them" in ext and "public domain" in ext.lower()))
res.append(("a reference over 100 lines carries contents",
            all(("## Contents" in read(p)) for p in glob.glob(os.path.join(SK, "references", "*.md")) if len(read(p).splitlines()) > 100)))
allskill = "\n".join(read(p) for p in glob.glob(os.path.join(SK, "**", "*.*"), recursive=True))
res.append(("no field is labeled with the trademarked method's words", not re.search(r"^\s*-?\s*(?:Situation|Behavior|Impact)\s*:", allskill, re.M)))
for p in glob.glob(os.path.join(SK, "**", "*.*"), recursive=True):
    t = read(p)
    rel = os.path.relpath(p, SK)
    if chr(0x2014) in t or chr(0x2013) in t:
        res.append((f"no em or en dash in {rel}", False))
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
