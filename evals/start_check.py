#!/usr/bin/env python3
"""Static evals for start and its conventions file. Exit 0 = all pass."""
import glob, os, re, sys

H = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(H, "..", "plugins", "dolan-ai")
res = []


def rd(*p):
    f = os.path.join(P, *p)
    return open(f, encoding="utf-8").read() if os.path.exists(f) else ""


st, cv, std = rd("skills", "start", "SKILL.md"), rd("skills", "start", "references", "conventions.md"), rd("STANDARDS.md")
res.append(("the short disclaimer, word for word with the full text linked, comes before any question", "../../DISCLAIMER.md" in st and "The short version" in st and "word for word" in st and "blob/main/plugins/dolan-ai/DISCLAIMER.md" in st and "accept the full disclaimer" in st and 0 < st.find("DISCLAIMER.md") < st.find("## Message 2")))
res.append(("records the acknowledgment line", "- Dolan AI disclaimer acknowledged: <version>, <DD Mon YY>" in st))
res.append(("stops when the user declines", "If they decline, stop" in st))
res.append(("standards check reads the rules file line", "Standards check" in st and "Dolan AI standards:" in st and "struck" in st))
res.append(("adds only the rules file. folder-triage installs the scripts later", "Add nothing but the rules file" in st and "`folder-triage` installs the folder check" in st))
# 22 Dec 26: the blind test found setup too long (52 to 84). One page, the questions in one message, answers recorded.
res.append(("one page: 70 lines or fewer", 0 < len(st.splitlines()) <= 70))
res.append(("asks the questions together, in one message", "Then ask these together" in st))
res.append(("records the job and week the user gives, with no second interview", "the job and the week go under Who I am and What I handle weekly" in st and "Do not run a second interview" in st))
res.append(("says classified and CUI stay out before the questions", "classified information, CUI" in rd("DISCLAIMER.md").split("## Not an official")[0] and "nothing classified or CUI" in st))
res.append(("one next step, not a menu", "The next step is one thing" in st and "Never list them all" in st))
res.append(("the other folders are made by the first tool that needs one", all(x in st for x in ("Reference/", "Overrides/", "LEARNINGS.md", "print/", "first tool that needs one"))))
shipped = {os.path.basename(os.path.dirname(f)) for f in glob.glob(os.path.join(P, "skills", "*", "SKILL.md"))}
PLANNED = {"capture-source", "study-guide", "quiz-builder", "share-method", "memorize", "drill-builder", "print-card", "source-audit",
           "topic-brief", "after-action", "letter", "memo", "recommendation-letter", "thank-you-letter", "feedback-record", "procedure",
           "risk-assessment", "slide-deck", "debrief", "capture-lesson", "inspect", "add-exemplar", "build-a-skill", "week-ahead", "inbox-triage",
           "library", "tracker"}
stray = []
for ln in st.splitlines():
    for tok in re.findall(r"`([a-z][a-z-]+)`", ln):
        if tok in PLANNED and tok not in shipped and not re.search(r"when installed|if installed|coming|not in this install", ln):
            stray.append(tok)
res.append(("names only shipped tools, or marks a later one", not stray))
if stray:
    print("  names a tool this install does not carry:", sorted(set(stray)))
res.append(("first task uses a tool this install has", "references/tools.md" in st and "if this install has it" in st))
res.append(("conventions exists", bool(cv)))
res.append(("conventions: label, substitute, overrides, exemplars, lessons, four rules", all(x in cv for x in ("<PERSON>", "privacy-check/scripts/substitute.py", "Overrides/<tool>.md", "Reference/Exemplars/<tool>/", "LEARNINGS.md", "red-team"))))
label = re.search(r'"(Drafted with AI assistance \(Dolan AI\)\. The author owns the words\.)"', std)
res.append(("conventions label line matches standard 13", bool(label) and label.group(1) in cv))
res.append(("start reads the standards", "../../STANDARDS.md" in st))
res.append(("start archives the rules file before any edit", "Before any edit to the rules file" in st and "_archive" in st))
# Cold install 30 Nov 26: start picked an existing folder from memory and offered to scaffold into it.
res.append(("start never picks a folder itself: the user names it in this chat", re.search(r"(?i)never (choose|pick) a folder", st) is not None and "in this chat" in st))
res.append(("an existing folder is adapted only on the user's yes to that exact folder", re.search(r"(?i)only when the user names it and says yes", st) is not None))
res.append(("a folder from memory, an earlier chat, or another project is asked about, never assumed", re.search(r"(?i)memory", st) is not None and re.search(r"(?i)never assume", st) is not None))
res.append(("a folder the user marks read only is never written to", re.search(r"(?i)read only", st) is not None))
res.append(("the old adapt it instead line is gone", "adapt it instead of making a new one" not in st))
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
