#!/usr/bin/env python3
"""Deterministic evals for library: the inventory (editions, supersession, amendments, duplicates, undated and
image only files, a large folder with its own index, the register), the finder (current edition, dated and
undated references, series that share a number, not on disk, locators by page and heading, the folder's own
index and full text search, underscore folders), read only use of a folder outside the working folder, and the
skill's wiring. Exit 0 = all pass. Written before the skill. Fixtures are built fresh by library/build_fixture.py."""
import csv, glob, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "library")
SC = os.path.join(SK, "scripts")
LC, FS = os.path.join(SC, "library_check.py"), os.path.join(SC, "find_source.py")
sys.path.insert(0, os.path.join(H, "library"))
import build_fixture  # noqa: E402

res, outs = [], []
T = tempfile.mkdtemp()
WF, LIB = build_fixture.build(T)
REF = os.path.join(WF, "Reference")


def run(script, *a, cwd=WF):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, "", f"{os.path.basename(script)} missing")
    r = subprocess.run([sys.executable, script, *a], capture_output=True, text=True, encoding="utf-8", errors="replace",
                       timeout=180, cwd=cwd)
    outs.append(r.stdout)
    return r


def line_with(out, needle):
    return next((l for l in out.splitlines() if needle in l), "")


def snapshot(root):
    return sorted((os.path.relpath(os.path.join(d, f), root), os.path.getsize(os.path.join(d, f)), int(os.path.getmtime(os.path.join(d, f))))
                  for d, _, fs in os.walk(root) for f in fs)


before = snapshot(LIB)

# 1. The inventory
r = run(LC, REF)
o = r.stdout
names = [os.path.relpath(p, REF).replace(os.sep, "/") for p in glob.glob(os.path.join(REF, "**", "*.*"), recursive=True)
         if "_archive" not in p and os.path.isfile(p)]
res.append(("inventory lists every document", r.returncode == 0 and names and all(n in o for n in names)))
res.append(("inventory skips underscore folders", "03 Apr 21" not in o))
res.append(("newest edition is current", "current" in line_with(o, "(adopted 12 Mar 26).pdf")))
res.append(("older edition is superseded", "superseded" in line_with(o, "(adopted 14 Mar 24).txt")))
res.append(("an amendment amends its base, it does not replace it", "amend" in line_with(o, "Amendment 1").lower()
            and "superseded" not in line_with(o, "(adopted 12 Mar 26).pdf")))
res.append(("an exact duplicate copy is flagged", "duplicate" in line_with(o, "Cooking/Harvest Kitchen").lower()))
res.append(("an undated file in a dated family is flagged", "undated" in line_with(o, "Maple Grove Pool Rules.txt").lower()))
res.append(("an image only PDF is flagged", "no text layer" in line_with(o, "Neighborhood Map").lower()))
res.append(("two series sharing a number are not one family",
            "superseded" not in line_with(o, "BP 5144") and "superseded" not in line_with(o, "AR 5144")))
res.append(("edition read from the file name", "12 Mar 26" in line_with(o, "(adopted 12 Mar 26).pdf")
            and "2nd edition" in line_with(o, "(2nd edition, 02 Feb 25)")))

r = run(LC, LIB)
o = r.stdout
res.append(("large folder: summarized, not listed file by file", r.returncode == 0 and len(o.splitlines()) < 40 and "own index" in o.lower()))
res.append(("large folder: names its index", "manifest.csv" in o and "index.db" in o))
res.append(("large folder: counts by status from the index", re.search(r"canceled\s*1\b", o) is not None))
res.append(("large folder: an index row whose file is missing", "9001" in line_with(o, "9001") and "missing" in o.lower()))
res.append(("large folder: files the index does not list", "3001" in o and re.search(r"not in the index\D*3\b", o) is not None))
res.append(("large folder: index older than the newest file", "older than the newest file" in o))
res.append(("large folder: read in place, nothing copied", "read in place" in o.lower()))

r = run(LC)
res.append(("no folder named: roots come from the rules file, AI policy folder included",
            r.returncode == 0 and "Reference" in r.stdout and "Riverbend County Policy Library" in r.stdout))
r = run(LC, os.path.join(T, "nowhere"))
res.append(("a folder that does not exist is reported", r.returncode == 0 and "does not exist" in r.stdout))

# 2. The register
REG = os.path.join(REF, "_library", "register.csv")
r = run(LC, REF, "--register")
rows = list(csv.DictReader(open(REG, encoding="utf-8"))) if os.path.exists(REG) else []
COLS = ["file", "identifier", "title", "issued", "status", "replaces", "is_replaced_by", "amends", "source", "checked", "notes"]
res.append(("register written in Reference/_library with the standard's columns",
            bool(rows) and list(rows[0].keys()) == COLS))
by = {x["file"]: x for x in rows}
f24, f26, fam = "Maple Grove HOA Rules (adopted 14 Mar 24).txt", "Maple Grove HOA Rules (adopted 12 Mar 26).pdf", "Maple Grove HOA Rules Amendment 1 (adopted 09 Jul 26).txt"
res.append(("register: supersession recorded both ways",
            f24 in by and f26 in by and by[f24]["is_replaced_by"] == f26 and by[f26]["replaces"] == f24))
res.append(("register: inferred statuses are marked inferred", "inferred" in by.get(f24, {}).get("status", "")))
res.append(("register: an amendment names its base", by.get(fam, {}).get("amends") == f26))
if rows:
    for x in rows:
        if x["file"] == "Maple Grove Pool Rules.txt":
            x.update(status="withdrawn", source="https://example.org/pool-rules", checked="2026-11-01")
    with open(REG, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=COLS)
        w.writeheader()
        w.writerows(rows)
run(LC, REF, "--register")
rows2 = {x["file"]: x for x in csv.DictReader(open(REG, encoding="utf-8"))} if os.path.exists(REG) else {}
p = rows2.get("Maple Grove Pool Rules.txt", {})
res.append(("register: a rerun keeps what the user wrote",
            p.get("status") == "withdrawn" and p.get("source") == "https://example.org/pool-rules" and p.get("checked") == "2026-11-01"))
r = run(LC, LIB, "--register")
res.append(("register: never written into a folder that keeps its own index",
            not os.path.exists(os.path.join(LIB, "_library")) and "not written" in r.stdout.lower()))

# 3. The finder
r = run(FS, "Maple Grove HOA Rules")
o = r.stdout
res.append(("undated request: latest edition found", r.returncode == 0 and line_with(o, "FOUND").endswith("(adopted 12 Mar 26).pdf")))
res.append(("hit carries edition and status", "12 Mar 26" in o and re.search(r"status:\s*current", o) is not None))
res.append(("hit names its amendment", "Amendment 1" in line_with(o, "amended by")))
res.append(("hit names the superseded edition on disk", "14 Mar 24" in line_with(o, "superseded")))
res.append(("hit says the copy is not the publisher's record", "publisher" in o.lower()))
r = run(FS, "Maple Grove HOA Rules 2024")
res.append(("dated request for a superseded edition: found, marked, newer named",
            r.returncode == 2 and "SUPERSEDED" in r.stdout and "(adopted 12 Mar 26).pdf" in line_with(r.stdout, "superseded by")))
r = run(FS, "Maple Grove HOA Rules 2019")
res.append(("dated request for an edition not on disk", r.returncode == 2 and "NO SUCH EDITION ON DISK" in r.stdout and "14 Mar 24" in r.stdout))
r = run(FS, "AR 5144")
res.append(("series: AR 5144 finds the regulation only", r.returncode == 0 and "AR 5144" in r.stdout and "BP 5144" not in r.stdout))
r = run(FS, "BP 5144")
res.append(("series: BP 5144 finds the policy only", r.returncode == 0 and "BP 5144" in r.stdout and "AR 5144" not in r.stdout))
r = run(FS, "5144")
res.append(("a bare number finds both and lists both", r.returncode == 0 and "AR 5144" in r.stdout and "BP 5144" in r.stdout))
r = run(FS, "Riverbend County Fence Ordinance")
res.append(("not on disk: says so and names the folders searched",
            r.returncode == 1 and "NOT ON DISK" in r.stdout and REF in r.stdout and LIB in r.stdout))
r = run(FS, "Maple Grove HOA Rules", "--grep", "Backyard fences")
o = r.stdout
res.append(("grep: page locator in a PDF", r.returncode == 0 and "p. 2" in o))
res.append(("grep: nearest heading as locator", "Section 4" in line_with(o, "p. 2")))
res.append(("grep: amendments searched with their base", "Amendment 1" in o and re.search(r"line \d+", o) is not None))
r = run(FS, "AR 5144", "--grep", "backpacks")
res.append(("grep: line locator in a text file", r.returncode == 0 and "line 8" in r.stdout and "p. " not in r.stdout))
r = run(FS, "Policy 2210")
o = r.stdout
res.append(("large folder: found through the AI policy line", r.returncode == 0 and LIB in line_with(o, "FOUND")))
res.append(("large folder: date and status from its own index", "2026-05-01" in o and re.search(r"status:\s*current", o) is not None))
r = run(FS, "Policy 1450")
res.append(("large folder: canceled per its index", r.returncode == 2 and "CANCELED" in r.stdout and "index" in r.stdout.lower()))
r = run(FS, "--search", "resident personal data")
res.append(("full text search through the folder's own index, with a locator",
            r.returncode == 0 and "2210" in r.stdout and re.search(r"paragraph\s*2", r.stdout) is not None))
r = run(FS, "Maple Grove HOA Rules 2021")
res.append(("underscore folders are not searched", r.returncode == 2 and "_archive" not in r.stdout))
r = run(FS, "Maple Grove HOA Rules 2021", "--all")
res.append(("--all searches underscore folders too", "_archive" in r.stdout))
r = run(FS, "Maple Grove Pool Rules")
o = r.stdout
res.append(("an undated edition is named, never ordered", "undated" in o.lower() and "Maple Grove Pool Rules.txt" in o))
res.append(("the register's status wins over the inference", "withdrawn" in line_with(o, "Maple Grove Pool Rules.txt").lower()))
r = run(FS, "Neighborhood Map", "--text")
res.append(("no text layer: says so and offers a page render", "no text layer" in r.stdout.lower() and "--page" in r.stdout))
if shutil.which("pdftoppm"):
    png = os.path.join(T, "pg")
    r = run(FS, "Maple Grove HOA Rules", "--page", "2", "--png", png)
    res.append(("a page renders as an image", r.returncode == 0 and glob.glob(png + "*.png")))
else:
    print("SKIP  page render: no pdftoppm")

# 5. Regressions from the red team review, 29 Nov 26: one check per defect it reproduced
R = os.path.join(T, "rt")
RW, RREF, OUT, CLUB = os.path.join(R, "wf"), os.path.join(R, "wf", "Reference"), os.path.join(R, "Shared Guides"), os.path.join(R, "Club Library")
for d in (RREF, os.path.join(RREF, "Exemplars", "library"), OUT, CLUB):
    os.makedirs(d, exist_ok=True)
open(os.path.join(RW, "CLAUDE.md"), "w", encoding="utf-8").write(f"# CLAUDE.md\n- Reference folder: Reference\n- Library path: {OUT}\n")


def put(folder, name, text):
    open(os.path.join(folder, name), "w", encoding="utf-8").write(text)


put(RREF, "Fence Rules (adopted 3 Mar 24).txt", "Fence Rules\n1. Fences 4 feet max.\n")
run(LC, RREF, "--register", cwd=RW)
put(RREF, "Fence Rules (adopted 15 Jan 26).txt", "Fence Rules\n1. Fences 6 feet max.\n")
r = run(FS, "fence rules", cwd=RW)
res.append(("a lone edition in the register is inferred, so a newer edition still wins",
            line_with(r.stdout, "FOUND").endswith("(adopted 15 Jan 26).txt") and r.returncode == 0))
put(RREF, "Pool Hours (Mar 2024).txt", "Pool Hours\n1. Open at 10.\n")
put(RREF, "Pool Hours (Dec 2024).txt", "Pool Hours\n1. Open at 9.\n")
r = run(FS, "pool hours", cwd=RW)
res.append(("a month and year keeps its month", line_with(r.stdout, "FOUND").endswith("(Dec 2024).txt")))
put(RREF, "Guest Policy (adopted 12 Mar 24).txt", "Guest Policy\nAdopted 12 March 2024\n\n1. Guests may stay 14 nights.\n")
put(RREF, "Guest Policy (Board copy).txt", "Guest Policy\nThis policy replaces the Guest Policy adopted 12 March 2024.\nAdopted 3/14/2026\n\n1. Guests may stay 10 nights.\n")
r = run(FS, "guest policy", cwd=RW)
res.append(("a replaces line is not the document's date, and a US numeric date is read",
            line_with(r.stdout, "FOUND").endswith("(Board copy).txt") and "its own words" in r.stdout))
put(RREF, "HOA_Bylaws_2019.txt", "Bylaws\n1. Two meetings a year.\n")
put(RREF, "HOA_Bylaws_2025.txt", "Bylaws\n1. Four meetings a year.\n")
r = run(FS, "HOA Bylaws", cwd=RW)
res.append(("underscore file names are dated and grouped",
            line_with(r.stdout, "FOUND").endswith("HOA_Bylaws_2025.txt") and "2019" in line_with(r.stdout, "superseded")))
put(RREF, "Parking Policy March 2024.txt", "Parking\n1. Two cars.\n")
put(RREF, "Parking Policy January 2026.txt", "Parking\n1. Three cars.\n")
r = run(FS, "parking policy", cwd=RW)
res.append(("an unbracketed month name does not split one document in two",
            line_with(r.stdout, "FOUND").endswith("January 2026.txt") and r.stdout.count("FOUND") == 1))
put(RREF, "Lease Rules (adopted 2 Jan 26).txt", "Lease Rules\n1. Minimum lease 6 months.\n")
put(RREF, "First Amendment to Lease Rules (adopted 1 Jun 26).txt", "First Amendment\n1. Minimum lease 12 months.\n")
r = run(FS, "lease rules", cwd=RW)
res.append(("a First Amendment to a document travels with it", "First Amendment" in line_with(r.stdout, "amended by")))
put(RREF, "Snow Rules (adopted 4 Jan 24).txt", "Snow\n1. Clear walks in 48 hours.\n")
put(RREF, "Snow Rules (adopted 5 Jan 26).txt", "Snow\n1. Clear walks within 48 hours.\n")
put(RREF, "Snow Rules Errata (2026).txt", "Errata\nRule 1 reads 24 hours.\n")
r = run(FS, "snow rules", cwd=RW)
res.append(("a year only errata attaches to the edition of that year",
            line_with(r.stdout, "FOUND").endswith("(adopted 5 Jan 26).txt") and "Errata" in line_with(r.stdout, "amended by")))
put(RREF, "Dock Rules (adopted 2 May 26).txt", "Dock Rules\n1. Lines ≥ 2 feet from the ﬁnger pier.\n")
r = run(FS, "dock rules", "--grep", "feet", cwd=RW)
res.append(("characters outside the console's code page do not crash the search", r.returncode == 0 and "feet" in r.stdout))
put(RREF, "Architectural Policy.txt", "Architectural Policy\n1. Paint colors need approval.\n")
put(RREF, "Owners' Guide.txt", "Owners Guide\n1. Welcome.\n")
res.append(("plural and possessive words still find the file",
            run(FS, "architectural policies", cwd=RW).returncode == 0 and run(FS, "owners guide", cwd=RW).returncode == 0))
r = run(FS, "Policy 5144")
res.append(("a near miss lists near matches instead of calling it missing",
            r.returncode == 1 and "NO EXACT MATCH" in r.stdout and "BP 5144" in r.stdout))
empty = os.path.join(R, "empty")
os.makedirs(empty)
r = run(FS, "anything", cwd=empty)
res.append(("no folder to search is an error, never not on disk",
            r.returncode == 3 and "NO FOLDERS TO SEARCH" in r.stdout and "NOT ON DISK" not in r.stdout))
r = run(FS, "anything", "--roots", os.path.join(R, "mistyped"), cwd=empty)
res.append(("a mistyped root is named and is an error", r.returncode == 3 and "does not exist" in r.stdout))
for n, t in (("3100", "Dock Use"), ("3200", "Kayak Storage")):
    put(CLUB, f"Rule {n} {t}.txt", f"Rule {n}\n{t}\n1. Text.\n")
with open(os.path.join(CLUB, "manifest.csv"), "w", newline="", encoding="utf-8") as fh:
    fh.write("number,title,status,date,path\n3100,Dock Use,withdrawn,2020-01-01,Rule 3100 Dock Use.txt\n"
             "3200,Kayak Storage,draft,2026-10-01,Rule 3200 Kayak Storage.txt\n")
r = run(FS, "Rule 3100", "--roots", CLUB, cwd=empty)
res.append(("withdrawn in the folder's own index is not current",
            r.returncode == 2 and "WITHDRAWN per the folder's own index" in r.stdout))
res.append(("a draft in the folder's own index is not current", run(FS, "Rule 3200", "--roots", CLUB, cwd=empty).returncode == 2))
put(RREF, "Trailer Rules (adopted 1 Apr 26).txt", "Trailer Rules\n7.1 Trailers may park\n"
    + "".join(f"    on clause {i} of the list\n" for i in range(30)) + "    unless the board has posted a no trailer notice.\n")
r = run(FS, "trailer rules", "--grep", "Trailers may", cwd=RW)
res.append(("a rule longer than the quote line is marked as continuing", "continues" in r.stdout))
build_fixture.pdf(os.path.join(RREF, "Marina Rules (adopted 3 Mar 26).pdf"), [["Section 1. Docks", "1.1 Boats tie up at the east dock."], []])
r = run(FS, "marina rules", "--grep", "boats", cwd=RW)
res.append(("a page with no text inside a text PDF is named", "page(s) 2 have no text layer" in r.stdout))
put(OUT, "Painting Guide.txt", "Painting Guide\n1. Two coats.\n")
r = run(LC, OUT, "--register", cwd=RW)
res.append(("the register is never written into a Library path folder",
            not os.path.exists(os.path.join(OUT, "_library")) and "not written" in r.stdout))
r = run(FS, "--search", "resident")
res.append(("full text search says how many passages matched", "passages match" in r.stdout))
CW = os.path.join(R, "cp")
os.makedirs(os.path.join(CW, "Reference", "_library"))
open(os.path.join(CW, "CLAUDE.md"), "w", encoding="utf-8").write("- Reference folder: Reference\n")
put(os.path.join(CW, "Reference"), "Bake Sale Guide.txt", "Bake Sale Guide\n1. Label nuts.\n")
with open(os.path.join(CW, "Reference", "_library", "register.csv"), "w", newline="", encoding="cp1252") as fh:
    fh.write(",".join(COLS) + "\n")
    fh.write("Bake Sale Guide.txt,,bake sale guide,,withdrawn,,,,https://example.org/bake,2026-10-02,caf\xe9 copy\n")
run(LC, os.path.join(CW, "Reference"), "--register", cwd=CW)
rr = list(csv.DictReader(open(os.path.join(CW, "Reference", "_library", "register.csv"), encoding="utf-8")))
res.append(("a register saved as Windows text keeps what the user wrote",
            bool(rr) and rr[0]["status"] == "withdrawn" and rr[0]["source"] == "https://example.org/bake" and "caf" in rr[0]["notes"]))
res.append(("the previous register goes to _archive",
            bool(glob.glob(os.path.join(CW, "Reference", "_library", "_archive", "register (previous*")))))
r = run(FS, "Maple Grove HOA Rules", "--on", "1 Sep 2025")
res.append(("a question about a date gets the edition in force then", r.returncode == 0 and "IN FORCE ON" in r.stdout
            and line_with(r.stdout, "FOUND").endswith("(adopted 14 Mar 24).txt") and "amended by" not in r.stdout))
r = run(FS, "Maple Grove HOA Rules", "--on", "1 Aug 2026")
res.append(("the edition in force on a later date carries its amendment",
            line_with(r.stdout, "FOUND").endswith("(adopted 12 Mar 26).pdf") and "Amendment 1" in line_with(r.stdout, "amended by")))
r = run(FS, "Maple Grove HOA Rules")
res.append(("the document's own words on what it replaces are printed", 'its own words: "These rules replace' in r.stdout))
am = os.path.join(REF, "Maple Grove HOA Rules Amendment 1 (adopted 09 Jul 26).txt")
r = run(FS, am, "--text")
res.append(("an amendment is read whole by its own path",
            "The Committee answers within 30 days" in r.stdout and "Section 5. Parking" not in r.stdout))
put(os.path.join(RREF, "Exemplars", "library"), "Fence Rules note (approved).md", "# Fence Rules note\n")
res.append(("exemplars are not sources", "Exemplars" not in run(FS, "fence rules", cwd=RW).stdout))
r = run(FS, "5144", "--grep", "conduct")
res.append(("more than one match and a read: nothing read, its own exit code", r.returncode == 4 and "Nothing was read" in r.stdout))
put(RREF, "Garden Rules (adopted 1 May 25).txt", "Garden\n1. Plots are 10 feet.\n")
put(RREF, "Garden Rules (adopted 1 May 25, board vote).txt", "Garden\n1. Plots are 12 feet.\n")
r = run(FS, "garden rules", cwd=RW)
res.append(("two editions with the same date are flagged, neither called current", "same date as" in r.stdout and r.returncode == 2))
if not shutil.which("pdftoppm"):
    res.append(("no page renderer is an error, never superseded",
                run(FS, "Maple Grove HOA Rules", "--page", "2", "--png", os.path.join(T, "x")).returncode == 3))
skill_text = "".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(SK, "**", "*.*"), recursive=True) if f.endswith((".md", ".py")))
res.append(("American spelling: canceled", "cancelled" not in skill_text.lower()))

res.append(("the folder outside the working folder is unchanged", snapshot(LIB) == before))
res.append(("no semicolons in script output", all(";" not in x for x in outs)))
res.append(("no em or en dashes in script output", all("—" not in x and "–" not in x for x in outs)))

# 4. Wiring
P = os.path.join(SK, "SKILL.md")
txt = open(P, encoding="utf-8").read() if os.path.exists(P) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: library\n")))
res.append(("version 0.2.0", 'version: "0.2.0"' in txt))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/library.md", "reads the override"),
                    ("Reference/Exemplars/library/", "reads exemplars"), ("INDEX.md", "searches INDEX.md"),
                    ("AI policy", "AI policy line"), ("save_product.py", "save gate"), ("00 Inbox", "adds through the inbox"),
                    ("<this skill's folder>/scripts/", "script paths"), ("python3", "python3 throughout"),
                    ("references/standard.md", "points to the standard"), ("Reference/_library/register.csv", "names the register"),
                    ("not in your Reference folder", "says not on disk plainly"), ("locator", "cites by locator"),
                    ("dated", "dated and undated references"), ("amend", "amendments with their base")):
    res.append((f"SKILL.md: {label}", need in txt))
res.append(("SKILL.md: house sections", all(s in txt for s in ("## Standards", "## Your own material", "## What the method stands on",
                                                               "## Before you draft", "## Workflow", "## Rules", "## Scripts", "## Sources"))))
res.append(("SKILL.md: never copies a folder outside the working folder", re.search(r"(?i)never cop", txt) is not None))
res.append(("SKILL.md: under 500 lines", 0 < len(txt.splitlines()) < 500))
res.append(("cites the research it stands on", all(n in txt for n in ("3301", "ISO 9001", "ISO 15489", "DCMI", "MARC 21", "ISO/IEC Directives", "Chicago"))))
std = os.path.join(SK, "references", "standard.md")
st = open(std, encoding="utf-8").read() if os.path.exists(std) else ""
res.append(("standard: finding table, what changed, numbered standard, sources with URLs",
            "| Finding | Source | What the tool does |" in st and "What changed" in st and re.search(r"^1\. ", st, re.M) and st.count("https://") >= 5))
res.append(("standard: chosen while the user was away, for review", "away" in st and "review" in st))
allt = txt + st + "".join(open(f, encoding="utf-8").read() for f in glob.glob(os.path.join(SC, "*.py")))
res.append(("no em or en dashes in the skill", "—" not in allt and "–" not in allt))
res.append(("no starter download lists or companion download plugin", not re.search(r"(?i)starter (set|library)|companion plugin", txt)))
CJ = os.path.join(H, "library", "cases.json")
cases = json.load(open(CJ, encoding="utf-8")) if os.path.exists(CJ) else []
res.append(("cases.json: house format", cases and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:library"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))

shutil.rmtree(T, ignore_errors=True)
bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
