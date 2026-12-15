#!/usr/bin/env python3
"""Deterministic evals for the capture-source skill: the completeness checker on a golden capture, and the
rules the skill must carry (the TEXT ONLY line, the figure inventory, the read back gate). Exit 0 = all pass."""
import json, os, re, subprocess, sys, tempfile

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "capture-source")
CC = os.path.join(SK, "scripts", "capture_check.py")
SAMPLE = os.path.join(H, "capture-source", "inputs", "sample_capture.md")
TEXT_ONLY = ("TEXT ONLY: figures are not captured. Any claim that something is absent from this source "
             "must be checked against the rendered source.")
res = []


def run(path, *a):
    if not os.path.exists(CC):
        return subprocess.CompletedProcess([], 9, "", "capture_check.py missing")
    return subprocess.run([sys.executable, CC, path, *a], capture_output=True, text=True)


def body(text, *a):
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False, encoding="utf-8") as f:
        f.write(text)
    r = run(f.name, *a)
    os.unlink(f.name)
    return r


LONG = ("Lift the tire edge with both levers, work around the rim by hand, and pull the tube out "
        "starting opposite the valve so the valve comes out last and the stem is not torn.")

# the golden capture: four chapters, the fourth empty, one heading directly after a list
r = run(SAMPLE)
res.append(("sample reports 4 chapters", "chapters: 4" in r.stdout))
res.append(("sample flags Chapter 4 as EMPTY", bool(re.search(r"Chapter 4:.*EMPTY", r.stdout))))
res.append(("sample notes the one heading after a list", "1 heading(s) directly follow a list" in r.stdout))
res.append(("sample exits 1", r.returncode == 1 and "blocking issues: 1" in r.stdout))

res.append(("sample warns on the chapter with no figure inventory",
            bool(re.search(r"Chapter 3:.*no figure inventory", r.stdout))
            and not re.search(r"Chapter 1:.*no figure inventory", r.stdout)))

HEAD = "# Patch - Capture\n\nSource facts: bike shop guide.\n" + TEXT_ONLY + "\n\n"
FIG = "\n\n### Figures\n\nNone.\n\n"
r = body(HEAD + "## Chapter 1: Find the hole\n\n" + LONG + FIG + "## Chapter 2: Patch it\n\n" + LONG + FIG)
res.append(("a complete capture is not blocking", r.returncode == 0 and "nothing blocking" in r.stdout
            and "no figure inventory" not in r.stdout))

r = body(HEAD.replace(TEXT_ONLY, "TEXT ONLY: figures are not captured.") + "## Chapter 1: Find the hole\n\n" + LONG + FIG)
res.append(("a header without the exact TEXT ONLY line is blocking", r.returncode == 1 and "TEXT ONLY" in r.stdout))

r = body(HEAD + "## Chapter 1: Find the hole\n\n" + LONG + FIG + "## Chapter 2: Patch it\n\n### Figures\n\n"
         "Figure 2.1: photo of a patch on a tube. Label printed in the photo: \"press for one minute\".\n")
res.append(("a chapter with only a figure inventory is EMPTY", r.returncode == 1
            and bool(re.search(r"Chapter 2:.*EMPTY", r.stdout))))

r = body(HEAD + "## Chapter 1: Find the hole\n\n" + LONG + "\n\n```\n## not a chapter\n```\n" + FIG)
res.append(("headings inside code fences are ignored", r.returncode == 0 and "chapters: 1" in r.stdout))

r = body(HEAD + "## Chapter 1: Find the hole\n\n" + LONG + "\n\n" + LONG + FIG)
res.append(("a paste that ran twice is blocking", r.returncode == 1 and "DUPLICATE" in r.stdout))

r = body(HEAD + "## Chapter 1: Find the hole\n\nPump the tube and listen." + FIG)
res.append(("a thin chapter warns and does not block", r.returncode == 0 and "thin (<40)" in r.stdout))
r = body(HEAD + "## Chapter 1: Find the hole\n\nPump the tube and listen." + FIG, "--min-words", "3")
res.append(("--min-words moves the thin line", r.returncode == 0 and "thin (<" not in r.stdout))

r = body(HEAD + LONG + "\n")
res.append(("no chapter headings is blocking", "NO '## ' chapter headings" in r.stdout and r.returncode == 1))
r = body(HEAD + LONG + "\n", "--single")
res.append(("--single accepts a one page source", r.returncode == 0 and "--single" in r.stdout))

src = open(CC, encoding="utf-8").read() if os.path.exists(CC) else ""
notes = " ".join(re.findall(r'print\(f?"([^"]*)"', src))
res.append(("no semicolons in printed notes", bool(src) and ";" not in notes))

# the golden capture models the header the skill asks for
s = open(SAMPLE, encoding="utf-8").read() if os.path.exists(SAMPLE) else ""
res.append(("sample header carries the TEXT ONLY line", TEXT_ONLY in s))
res.append(("sample carries a figure inventory", "### Figures" in s))

# the skill carries the method
p = os.path.join(SK, "SKILL.md")
t = open(p, encoding="utf-8").read() if os.path.exists(p) else ""
fm = yaml.safe_load(t.split("---")[1]) if t.startswith("---") else {}
res.append(("frontmatter well formed, version 0.3.0", fm.get("name") == "capture-source"
            and 0 < len(str(fm.get("description", ""))) < 1024
            and str((fm.get("metadata") or {}).get("version")) == "0.3.0"))
res.append(("skill carries the TEXT ONLY line verbatim", TEXT_ONLY in t))
res.append(("skill carries the figure inventory", "**Figure inventory.**" in t and "### Figures" in t))
res.append(("skill carries the read back gate", "**Read back gate.**" in t and "confirm before anything is built" in t))
res.append(("version warning names the publisher's or organization's own version",
            "publisher's or organization's own version" in t))
res.append(("house Standards paragraph", "## Standards" in t and "../../STANDARDS.md" in t and "thirteen standards" in t))
res.append(("asks the topic folder, suggests 03 Study for coursework", "03 Study/<topic>/" in t and "coursework" in t))
res.append(("reads its override file first", "Overrides/capture-source.md" in t and "what it changed" in t))
res.append(("searches INDEX.md before writing (standard 11)", "INDEX.md" in t and "standard 11" in t))
res.append(("checks the AI policy before capturing (standards 6 and 13)",
            "AI policy" in t and "standards 6 and 13" in t and "Stop" in t))
res.append(("save gate: inbox then save_product.py --move (standard 1)",
            "00 Inbox" in t and "python _build/save_product.py <file> <topic folder> --move" in t
            and "standard 1" in t and "Never write" in t))
res.append(("script named from the skill's folder", "<this skill's folder>/scripts/capture_check.py" in t
            and not re.search(r"`python3? scripts/", t)))
res.append(("Section B adds headings before the check", "--single" in t and "source's own headings" in t))
res.append(("records the rights before a build", "Record the rights" in t and "ask first list" in t))
res.append(("checks a book's text layer", "text layer" in t and "page rule" in t and "glued into paragraphs" in t and "<!-- page 12 -->" in t))
res.append(("lists a source that cannot be reached", "cannot be reached is listed, never remembered" in t))
res.append(("no explanation clauses (standard 10)", "This is the only record" not in t
            and "They show what" not in t and "so they carry" not in t))
res.append(("fixture and skill agree on the check heading", "### Knowledge check" in t and "### Knowledge check" in s))
res.append(("every script the skill names exists", bool(t) and
            all(os.path.exists(os.path.join(SK, x)) for x in re.findall(r"scripts/[\w.]+\.py", t))))
prose = re.sub(r"`[^`]*`", "", t)
res.append(("no dashes or semicolons in prose", bool(t) and not re.search("[–—;]", prose)))
res.append(("American spelling", not re.search(r"\b(normalis|summaris|neighbour|colour|organis)", t, re.I)))

# cases follow the house format, with judgment cases beside the graded ones
cases = json.load(open(os.path.join(H, "capture-source", "cases.json"), encoding="utf-8"))
res.append(("cases in house format", all(c.get("skills") == ["dolan-ai:capture-source"] and c.get("id")
            and c.get("query") and isinstance(c.get("files"), list) and c.get("expected_behavior") for c in cases)))
res.append(("at least three judgment cases", sum(1 for c in cases if not c.get("grader")) >= 3))

bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
