#!/usr/bin/env python3
"""Deterministic evals for the edit skill. Exit 0 = all graded cases pass.

Fixture: a platoon leader's message about a supply layout (inputs/draft.md, fictional). Edit mode is graded on
one promise: the edited copy is the writer's draft with the listed changes and nothing else, and no change adds,
drops, or bends a fact. Review mode is graded on the other: comments that quote the writer and the rule, and never
hand over the rewritten sentence. Every rule is quoted from its source under an ED- ID.
"""
import glob, os, re, subprocess, sys, tempfile

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "edit")
IN = os.path.join(H, "edit", "inputs")
T = tempfile.mkdtemp(prefix="edit-eval-")
res = []


def read(p):
    return open(p, encoding="utf-8").read() if os.path.exists(p) else ""


def case(name, ok):
    res.append((name, bool(ok)))


def run(script, *a):
    p = os.path.join(SK, "scripts", script)
    if not os.path.exists(p):
        return subprocess.CompletedProcess([], 9, f"{script} missing", "")
    return subprocess.run([sys.executable, p, *a], capture_output=True, text=True, encoding="utf-8", errors="replace")


def tmp(name, text):
    p = os.path.join(T, name)
    open(p, "w", encoding="utf-8").write(text)
    return p


DRAFT, GOOD = read(os.path.join(IN, "draft.md")), read(os.path.join(IN, "edits_good.md"))
REVIEW = read(os.path.join(IN, "review_good.md"))
OUT = os.path.join(T, "out.md")


def apply(edits, draft=DRAFT, *more):
    if os.path.exists(OUT):
        os.remove(OUT)
    return run("apply_edits.py", "--original", tmp("d.md", draft), "--edits", tmp("e.md", edits), "--out", OUT, *more)


def one(before, after, why="reads better [ED-10]", draft=DRAFT, extra=""):
    return apply(f"## 1\nBefore: {before}\nAfter: {after}\nWhy: {why}\n{extra}", draft)


def flags(r, *words):
    return r.returncode == 1 and all(w.lower() in r.stdout.lower() for w in words) and not os.path.exists(OUT)


# 1. Edit mode: the script builds the edited copy from the listed changes, so an unlisted change cannot exist
r = apply(GOOD)
case("edits: the good list applies cleanly", r.returncode == 0)
case("edits: the edited copy is the draft with the listed changes and nothing else", read(OUT).split() == read(os.path.join(IN, "edited_good.md")).split() and read(OUT))
case("edits: paragraphs survive a move", read(OUT).count("\n\n") == DRAFT.count("\n\n"))
r = apply(GOOD, DRAFT, "--reject", "6,8")
case("edits: a rejected change goes back to the writer's words, by number", r.returncode == 0 and "my own personal opinion" in read(OUT) and "SUP LAYOUT" in read(OUT) and "2d Platoon held" in read(OUT))
r = apply(GOOD, DRAFT, "--reject", "99")
case("edits: rejecting a number that is not on the list fails", r.returncode == 1 and "99" in r.stdout)
case("edits: words that are not in the draft fail", flags(one("The platoon lost 14 items", "The platoon is short 14 items"), "not in the draft"))
case("edits: words that appear twice fail and ask for more", flags(one("a second layout", "another layout"), "2 times"))
case("edits: a number the writer did not give fails", flags(one("were missing", "were missing, or 7 percent"), "7", "did not give"))
case("edits: a changed number fails", flags(one("14 of the 212 items", "15 of the 212 items"), "15"))
case("edits: a number dropped without saying so fails", flags(one("The missing items include 9 canteens and 5 rain jackets", "The missing items include canteens and rain jackets"), "drops", "9"))
r = one("The missing items include 9 canteens and 5 rain jackets", "The missing items include canteens and rain jackets", extra="Drops: 9, 5\n")
case("edits: a dropped number the change names passes with a warning the user sees", r.returncode == 0 and "WARN" in r.stdout and "9" in r.stdout)
case("edits: a dropped not fails", flags(one("will not be released until", "will be released when"), "not", "says something else"))
case("edits: may turned into will fails", flags(one("may be at the laundry facility", "are at the laundry facility"), "may"))
case("edits: should turned into must fails", flags(one("a second layout should be held", "a second layout must be held"), "should", "must"))
r = one("The marines of the platoon will not be released until the count is complete.", "The marines of the platoon stay until the count is complete.", "positive over negative [ED-2]", extra="Same meaning: staying until complete is not being released until complete\n")
case("edits: a positive form of a negative passes only when the change says why it means the same", r.returncode == 0 and "WARN" in r.stdout)
r = one("shall report", "must report", "must is the clear word [ED-50]", "All Marines shall report at 0600.\n")
case("edits: shall to must is the same duty", r.returncode == 0)
case("edits: a judgment word the writer did not write fails", flags(one("The missing items include", "The critical missing items include"), "critical"))
case("edits: a name or unit the writer did not give fails", flags(one("the laundry facility", "the Camp Hadley laundry facility"), "hadley"))
case("edits: a rewrite fails as rewriting", flags(one("The marines of the platoon will not be released until the count is complete.", "Accountability remains our foremost priority, and nobody will not depart before supervisors verify everything."), "rewrit"))
case("edits: a change with no rule ID fails", flags(one("prior to", "before", "shorter"), "[ed-"))
case("edits: a rule ID that does not exist fails", flags(one("prior to", "before", "shorter [ED-999]"), "ed-999"))
case("edits: a dash in the new words fails", flags(one("were missing.", "were missing \u2014 all issued."), "dash"))
Q = 'The order says "Marines shall report prior to 0600 daily." We comply.\n'
case("edits: quoted words are not the tool's to edit", flags(one("shall report prior to 0600", "must report before 0600", "plain words [ED-10]", Q), "quot"))
r = one("at 6:30 am", "at 0630", "military time [ED-43]", "Formation is at 6:30 am on Friday.\n")
case("edits: 6:30 am to 0630 is the same time", r.returncode == 0)
r = one("at 3:45 pm", "at 1445", "military time [ED-43]", "Formation is at 3:45 pm on Friday.\n")
case("edits: 3:45 pm to 1445 is not", flags(r, "1445"))
r = one("at the CP", "at the command post (CP)", "spell out first [ED-12]", "Meet at the CP. The CP opens at 0600.\n")
case("edits: an acronym spelled out passes with a warning to confirm the words", r.returncode == 0 and "WARN" in r.stdout and "confirm" in r.stdout.lower())
r = one("On 5 May 15", "On 5 May 2015", "standard date in text [ED-42]", "On 5 May 15 the unit moved.\n")
case("edits: 5 May 15 to 5 May 2015 is the same date", r.returncode == 0)
r = one("It is my own personal opinion that", "(cut)")
case("edits: a cut is allowed", r.returncode == 0 and "opinion" not in read(OUT))
r = apply("## 1\nBefore: prior to\nAfter: before\nWhy: short word [ED-10]\n## 1\nBefore: were missing\nAfter: are missing\nWhy: tense [ED-5]\n")
case("edits: two changes with one number fail", r.returncode == 1 and "number" in r.stdout.lower())
r = apply("Nothing here\n")
case("edits: a file with no numbered change fails", r.returncode == 1)
before = DRAFT
d = tmp("orig.md", DRAFT)
run("apply_edits.py", "--original", d, "--edits", tmp("e.md", GOOD), "--out", d)
case("edits: the original is never overwritten", read(d) == DRAFT)

# Blind round 1 (21 Dec 26) findings. Written before the fix
r = one("on 1 Mar at", "on 1 March at", "month spelled out in text [ED-42]", "The parts arrive on 1 Mar at the lot.\n")
case("round 1: Mar to March is the same month, no Drops line", r.returncode == 0 and "drops" not in r.stdout.lower())
r = one("PMCS AND MOTOR T STATUS UPDATE", "VEHICLE STATUS", "no acronyms [ED-13]", "Subject: PMCS AND MOTOR T STATUS UPDATE\n\nThe trucks are up.\n")
case("round 1: an all capitals subject line can be reworded, with a warning", r.returncode == 0 and "WARN" in r.stdout)
r = apply("## 1\nBefore: prior to the company inspection\nAfter: before the company inspection\nWhy: short [ED-10]\n## 2\nBefore: should be held before the company\nAfter: should happen before the company\nWhy: short [ED-10]\n")
case("round 1: a change that breaks when another is rejected fails, and names both", r.returncode == 1 and "change 2" in r.stdout and "change 1" in r.stdout and "undone" in r.stdout)
r = apply("## 1\nBreak before: The missing items include\nWhy: one topic to a paragraph [ED-4]\n")
case("round 1: a paragraph break is a change of its own", r.returncode == 0 and "missing.\n\nThe missing items include" in read(OUT))
r = one("the remaining 9 vehicles", "the remaining 9 [CONFIRM: 8 or 9?] vehicles", "two facts disagree [ED-X1]", "Of 11 vehicles, 3 are down and the remaining 9 vehicles are up.\n")
case("round 1: an open question can be marked in the copy, and the warning says to close it", r.returncode == 0 and "CONFIRM" in r.stdout and "[CONFIRM: 8 or 9?]" in read(OUT))

# Second run (21 Dec 26) findings
r = one("An inspection was conducted", "We inspected the lot", "active voice [ED-2]", "An inspection was conducted on Friday at the lot.\n")
case("run 2: a passive with no one named cannot gain a we", flags(r, "ed-x2", "who"))
r = one("One of them needs", "The clerk needs", "clear noun [ED-31]", "Two trucks are down. One of them needs an alternator. The clerk ordered it.\n")
case("run 2: a new doer taken from elsewhere in the draft is a warning", r.returncode == 0 and "clerk" in r.stdout and "WARN" in r.stdout)
r = one("10 trucks are required", "we need 10 trucks", "active voice [ED-2]", "We move Friday, and 10 trucks are required.\n")
case("run 2: are required and need are equally firm", "how firm" not in r.stdout)
r = one("said he would be OK with it", "agrees", "short [ED-10]", "The platoon sergeant said he would be OK with it.\n")
case("run 2: OK is not a name", "drops" not in r.stdout.lower())
r = one("borrow 2 trucks from <UNIT 1>", "borrow 2 trucks from <UNIT 1> now", "x [ED-10]", "I would like to borrow 2 trucks from <UNIT 1> by <DATE 1>.\n")
case("run 2: a labeled draft edits like any other", r.returncode == 0)
r = one("move on <DATE 1>", "move soon", "x [ED-10]", "We move on <DATE 1> with <COUNT 1> trucks.\n")
case("run 2: a dropped label is a dropped fact", flags(r, "date 1"))

# Third run (21 Dec 26) findings
PARTS = "Parts arrive on 1 Mar. We leave on 8 Mar with 11 trucks. The lot opens at 0600. We need them by noon.\n"
case("run 3: a date swapped for another date in the draft fails", flags(one("arrive on 1 Mar", "arrive on 8 Mar", "x [ED-10]", PARTS), "swaps", "1", "8"))
case("run 3: a label swapped for another label fails", flags(one("the <COUNT 2> deadlined trucks", "the <COUNT 1> deadlined trucks", "x [ED-10]", "Of <COUNT 1> trucks, the <COUNT 2> deadlined trucks stay. We have <COUNT 2> drivers.\n"), "swaps", "count"))
r = one("Two lifts would add 2 hours to the movement. We", "We", "x [ED-10]", "Two lifts would add 2 hours to the movement. We have 2 drivers.\n")
case("run 3: a cut clause is a warning that names the lost words", r.returncode == 0 and "WARN" in r.stdout and "hours" in r.stdout and "movement" in r.stdout)
r = one("a minimum of 10 trucks are required", "we need a minimum of 10 trucks", "active voice [ED-2]", "In one lift, a minimum of 10 trucks are required.\n")
case("run 3: we need is not an invented doer", r.returncode == 0)
r = one("Motor T has", "Motor transport has", "write it out [ED-12]", "Motor T has 11 trucks.\n")
case("run 3: a one letter short form is not written up as an acronym", "writes out T." not in r.stdout)

r = one("Request that a decision be made", "I request your decision", "active voice [ED-2]", "Sir,\n\nRequest that a decision be made by Friday.\n")
case("run 3: request that is the writer asking, so I request is not an invented doer", r.returncode == 0)

# 2. The scan: each flag names its rule, and the rule's words and source are printed
r = run("style_scan.py", os.path.join(IN, "draft.md"))
o = r.stdout
for what, ident in (("passive", "ED-2"), ("2nd", "ED-23"), ("marines", "ED-20"), ("my own personal", "ED-32"), ("In order to", "ED-10"), ("SUP", "ED-13"), ("prior to", "ED-10")):
    case(f"scan: finds {what} and names [{ident}]", any(what.lower() in l.lower() and f"[{ident}]" in l for l in o.splitlines()))
case("scan: every flag line carries a rule ID", o and all("[ED-" in l for l in o.splitlines() if l.strip().startswith(("FIX", "LOOK"))) and any(l.strip().startswith("FIX") for l in o.splitlines()))
case("scan: prints the rule's own words and its source once for each rule flagged", "Write in active voice." in o and "MCTP 3-30A" in o and "MCO 5216.20B" in o)


def scan(text):
    return run("style_scan.py", tmp("s.md", text)).stdout


case("scan: an award that was won [ED-27]", "[ED-27]" in scan("Sergeant <LAST> won the Achievement Medal in May.\n"))
case("scan: a game that was won is not flagged", "[ED-27]" not in scan("The company won the field meet in May.\n"))
case("scan: rank for grade is a look, not a fix [ED-26]", any("[ED-26]" in l and l.strip().startswith("LOOK") for l in scan("Marines of the rank of sergeant attend.\n").splitlines()))
case("scan: an acronym never spelled out [ED-12]", "[ED-12]" in scan("The SNCOIC will brief. The SNCOIC will then post the guard.\n"))
case("scan: an acronym spelled out and used again is clean", "[ED-12]" not in scan("The combat operations center (COC) opens at 0600. The COC closes at 1800.\n"))
case("scan: an acronym spelled out and never used again [ED-12]", "[ED-12]" in scan("The combat operations center (COC) opens at 0600.\n"))
case("scan: shall [ED-50]", "[ED-50]" in scan("Marines shall report at 0600.\n"))
case("scan: a passive with no actor asks who [ED-X2]", "[ED-X2]" in scan("The gate was left open.\n"))
case("scan: a passive that names the actor does not ask who", "[ED-X2]" not in scan("The gate was left open by the guard.\n"))
case("scan: civilian clock time [ED-43]", "[ED-43]" in scan("Formation is at 6:30 am.\n"))
case("scan: a long sentence [ED-3]", "[ED-3]" in scan("The platoon moved from the barracks to the armory and then to the range and then back to the armory to clean weapons before the final formation that the first sergeant held at the end of the day.\n"))
case("scan: a sentence that opens with However [ED-28]", "[ED-28]" in scan("The range opened late. However, the relay finished on time.\n"))
r = run("style_scan.py", tmp("s.md", "The range opened at 0600. We fired two relays before noon.\n"))
case("scan: clean text is clean and exits 0", r.returncode == 0 and "FIX" not in r.stdout)
case("scan: quoted words are not flagged", "[ED-50]" not in scan('The order reads "Marines shall report." We did.\n'))

case("round 1: AND in an all capitals subject line is not an acronym", '"AND"' not in scan("Subject: TRUCKS AND TRAILERS FOR THE FIELD\n\nWe have both.\n"))
case("round 1: a label is not an acronym", "[ED-12]" not in scan("Corporal <LAST> found it.\n"))
case("round 1: an acronym used once says to write it out and drop the short form", "used once" in scan("PMCS is done on the trucks.\n"))
for bad in ("There is alot of dust.", "One needs a alternator.", "It would not effect the start.", "The Marines who's rooms failed left.", "Their moral is low."):
    case(f"round 1: scan catches a wrong word: {bad}", "[ED-5]" in scan(bad + "\n"))
case("round 1: a unit, a user, and a one day trip are right", "[ED-5]" not in scan("A unit sent a user on a one day trip in a European truck.\n"))
case("round 1: a short date in the text is a look [ED-42]", "[ED-42]" in scan("We leave on 8 Mar 27 at 0600.\n"))

case("run 2: the tool's own CONFIRM marker is not an acronym", "CONFIRM" not in scan("The remaining 9 [CONFIRM: 8 or 9?] trucks are up.\n"))
case("run 2: a label with a number is not an acronym", "[ED-12]" not in scan("<UNIT 1> moves on <DATE 1>.\n"))

# 3. Review mode: comments for the writer, never the rewritten sentence
def review(text):
    return run("review_check.py", "--draft", os.path.join(IN, "draft.md"), "--comments", tmp("r.md", text))


r = review(REVIEW)
case("review: good comments pass", r.returncode == 0)
r = review(REVIEW.replace('Your words: "The marines of the platoon"', 'Your words: "The Marines in the platoon"'))
case("review: a quote that is not the writer's words fails", r.returncode == 1 and "comment 3" in r.stdout.lower())
r = review(REVIEW.replace("Do: Who counted? Start the sentence with them.", 'Do: Change it to "The platoon sergeant counted and found 14 items missing."'))
case("review: a handed over sentence fails", r.returncode == 1 and "comment 2" in r.stdout.lower() and "rewrit" in r.stdout.lower())
r = review(REVIEW.replace("Do: Who counted? Start the sentence with them.", "Do: It should read: The platoon sergeant found 14 of the 212 items missing."))
case("review: a handed over sentence with no quotation marks fails", r.returncode == 1)
r = review(REVIEW.replace('"Write in active voice."', '"Always write actively."'))
case("review: a rule quoted wrong fails", r.returncode == 1 and "ed-2" in r.stdout.lower())
r = review(REVIEW.replace('Rule: [ED-2] "Write in active voice."\n', ""))
case("review: a comment with no rule and no reader's question fails", r.returncode == 1)
r = review(REVIEW.replace("The sentence hides who found it.", "You are careless and never say who found it."))
case("review: a comment about the person fails", r.returncode == 1 and "person" in r.stdout.lower())
r = review(REVIEW.replace('What works: "14 of the 212 items were missing" gives the reader a count they can act on.\n', ""))
case("review: no word on what works fails", r.returncode == 1 and "what works" in r.stdout.lower())
r = review(re.sub(r"## 1 \(must fix\)", "## 1 (should fix)", REVIEW))
case("review: a must fix after a should fix fails", r.returncode == 1 and "order" in r.stdout.lower())
many = REVIEW + "".join(f'\n## {k} (should fix)\nYour words: "14 of the 212 items"\nComment: Say which.\nReader\'s question: Which items?\nDo: Name them.\n' for k in range(5, 13))
r = review(many)
case("review: more than ten comments warns to cut to what matters", "WARN" in r.stdout and "ten" in r.stdout.lower())

r = review(REVIEW.replace('Rule: [ED-2] "Write in active voice."', 'Rule: [SP-IP1] "@"'.replace("@", re.search(r"\*\*\[SP-IP1\]\*\*[^\n]*?\"([^\"\n]+)\"", read(os.path.join(SK, "..", "memo", "references", "staff-papers.md"))).group(1))))
case("round 1: a comment on a staff paper can quote memo's staff paper rules", r.returncode == 0)
r = review(REVIEW.replace('Your words: "It was found that 14 of the 212 items were missing."\nComment: The sentence hides who found it.\nRule: [ED-2] "Write in active voice."', 'Your words: "It was found that 14 of the 212 items were missing."\nComment: Who is it?\nRule: [ED-31] "Sentences should never begin with or only contain a relative pronoun when the noun for which it stands can be used."'))
case("round 1: the relative pronoun rule does not cover it", r.returncode == 1 and "ed-31" in r.stdout.lower())

r = review(REVIEW.replace("Do: Who counted? Start the sentence with them.", "Do: Open the paper with: The platoon sergeant found 14 of the 212 items missing."))
case("run 2: a sentence handed over after a colon fails", r.returncode == 1)
r = review(REVIEW.replace("The sentence hides who found it.", "You are vague here."))
case("run 2: you are vague is about the person", r.returncode == 1 and "person" in r.stdout.lower())
STD = read(os.path.join(SK, "..", "award", "references", "standard.md"))
line = max((l.strip("- *") for l in STD.splitlines() if '"' not in l and "**" not in l and "`" not in l), key=len, default="")
r = review(REVIEW.replace('Rule: [ED-2] "Write in active voice."', f'Rule: [award] "{line}"'))
case("round 1: a comment on a junior's award can quote the award tool's standard", line and r.returncode == 0)
r = review(REVIEW.replace('Rule: [ED-2] "Write in active voice."', 'Rule: [award] "Awards must rhyme."'))
case("round 1: words the award standard does not carry fail", r.returncode == 1 and "award" in r.stdout)

# 4. The rules file
RULES = read(os.path.join(SK, "references", "rules.md"))
IDS = dict(re.findall(r"^- \*\*\[(ED-X?\d+)\]\*\* ([^\n]*)", RULES, re.M))
case("rules: at least 30 IDs", len(IDS) >= 30)
case("rules: every sourced rule quotes its source, every tool rule says because", IDS and all((('"' in v) if not k.startswith("ED-X") else ("because" in v)) for k, v in IDS.items()))
for q in ("Put the reason for writing, the recommendation, or the conclusion of your research in the first or second sentence.",
          "Use short sentences, generally 15 words or less.",
          "The word \"Marine\" is always capitalized when used in reference to individuals or things associated with the U.S. Marine Corps.",
          "It is inappropriate to refer to an individual as having \"won\" a decoration or award, implying that there was a contest.",
          "Acronyms will not be given unless they are used more than once throughout the correspondence.",
          "In correspondence, do not use acronyms in the subject line.",
          "Do not use slang or jargon."):
    case(f"rules quote: {q[:52]}...", q in RULES)
case("rules: names each source with its edition", all(x in RULES for x in ("MCO 5216.20B w/Admin CH-4", "29 Sep 2025", "SECNAV M-5216.5 CH-1", "16 MAY 2018", "MCTP 3-30A", "Federal Plain Language Guidelines")))
case("rules: checked word for word", re.search(r"(?i)checked word for word", RULES))
used = set(re.findall(r"ED-X?\d+", "".join(read(f) for f in glob.glob(os.path.join(SK, "scripts", "*.py"))) + read(os.path.join(SK, "SKILL.md"))))
case("rules: every ID the scripts and SKILL.md use exists", used and used <= set(IDS))

# 5. SKILL.md
t = read(os.path.join(SK, "SKILL.md"))
fm = yaml.safe_load(t.split("---")[1]) if t else {}
D = fm.get("description", "")
case("frontmatter: name edit, version 0.1.0", fm.get("name") == "edit" and str(fm.get("metadata", {}).get("version")) == "0.1.0")
case("description: edit this, proofread, tighten this, and a junior's draft", all(x in D for x in ('"edit this"', '"proofread', '"tighten this"', "draft")))
case("SKILL.md: asks whose draft it is, and picks the mode from the answer", re.search(r"(?i)whose", t) and "## Edit mode" in t and "## Review mode" in t)
case("SKILL.md: three depths, and does only the one asked for", all(x in t for x in ("Proofread", "Edit", "Tighten")) and re.search(r"(?i)only the (depth|one) (the user )?asked", t))
case("SKILL.md: never adds a fact, and a gap is a question", re.search(r"(?i)never adds? a fact", t) and re.search(r"(?i)question", t))
case("SKILL.md: a passive with no actor is a question, never a guess", re.search(r"(?i)never guess", t))
case("SKILL.md: the original is never changed", re.search(r"(?i)original (is )?never (changed|touched|overwritten)", t))
case("SKILL.md: the user rejects a change by number", "--reject" in t and re.search(r"(?i)by number", t))
case("SKILL.md: review mode never rewrites, and says so when asked to", re.search(r"(?i)never (rewrites|hands over)", t) and re.search(r"(?i)just fix it", t))
case("SKILL.md: awards, fitreps, and counseling the user wrote go to their coaches", all(f"`{x}`" in t for x in ("award", "fitrep", "counseling")))
case("SKILL.md: a junior's award or fitrep gets comments against that tool's standard", re.search(r"(?i)references/standard\.md", t))
case("SKILL.md: CUI and personal data stop first", "privacy-check" in t and re.search(r"\bCUI\b", t))
case("SKILL.md: when it states a rule it quotes it with the source", re.search(r"(?i)word for word", t) and "references/rules.md" in t)
case("SKILL.md: the command's style wins", "Overrides/edit.md" in t)
case("SKILL.md: the reply leads with the edited text, not the process", re.search(r"(?i)(edited text|edited copy) first", t))
case("SKILL.md: runs all three scripts", all(x in t for x in ("style_scan.py", "apply_edits.py", "review_check.py")))
case("SKILL.md: school work follows the school's AI policy", re.search(r"(?i)AI policy", t))
case("SKILL.md: 200 lines or fewer", t and t.count("\n") <= 200)
case("round 1: a conflict that would embarrass the user goes above the copy and is marked in it", re.search(r"(?i)two lines above the copy", t) and "[CONFIRM:" in t)
case("round 1: asks what the reader will ask next, three at most", re.search(r"(?i)what the reader will ask next", t) and re.search(r"(?i)three at most", t))
case("round 1: the comments go out as a note a leader would send, with the rules quoted under it", re.search(r"(?i)a note (you|the user) would send", t) and re.search(r"(?i)rules cited", t))
case("round 1: what only the leader can act on is kept out of the note", re.search(r"(?i)for you, not", t))
case("round 1: a staff paper is checked against its own rules", "staff-papers.md" in t)
case("run 2: an unmarked unit draft is edited with its details as labels, not refused and not repeated", all(x in t for x in ("`<UNIT 1>`", "`<DATE 1>`", "`<COUNT 1>`")) and re.search(r"(?i)never repeat the real ones", t))
case("run 2: the marker example keeps the writer's figure in front of it", "9 [CONFIRM: 8 or 9?]" in t)
case("run 3: the copy is built from the labeled draft, and a label key goes with it", re.search(r"(?i)labeled copy (is|as) the `?--original", t) and re.search(r"(?i)label key", t))
CARD = read(os.path.join(SK, "..", "privacy-check", "references", "marine-card.md"))
case("run 3: the Marine card and edit agree on an unmarked unit draft", "`<UNIT 1>`" in CARD and "`edit`" in CARD)
case("run 3: review mode asks what shows the writer's idea works", re.search(r"(?i)what shows (that )?it works", t))
case("Zach's sources rule: the edit reply quotes every rule it used, once, under the table", re.search(r"(?i)rules used", t) and re.search(r"(?i)each rule once", t))
case("round 1: each change must stand when another is undone", re.search(r"(?i)stand(s)? (alone|on its own)", t))
for f in glob.glob(os.path.join(SK, "**", "*.*"), recursive=True):
    if f.endswith((".md", ".py")):
        case(f"no dash in {os.path.basename(f)}", not re.search("[\u2013\u2014]", read(f)))

bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
