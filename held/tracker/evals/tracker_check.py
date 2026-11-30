#!/usr/bin/env python3
"""Deterministic evals for tracker: the rubric workbook and its preponderance reading, the count trackers and
their verified totals, the update path, the label line, and the skill's wiring. Exit 0 = all pass.
Written before the skill. Every recount here is done by this file, independently of the skill's scripts."""
import copy, json, os, re, shutil, subprocess, sys, tempfile

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "tracker")
SC = os.path.join(SK, "scripts")
BUILD, CHECK, UPDATE = (os.path.join(SC, f) for f in ("build_tracker.py", "tracker_check.py", "update.py"))
IN = os.path.join(H, "tracker", "inputs")
SRC = os.path.join(IN, "rubric-source.md")
RUB, ATT, PK = (os.path.join(IN, f) for f in ("rubric.json", "attendance.json", "packing.json"))
TODAY = ["--today", "2026-11-29"]
LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
res, outputs = [], []
T = tempfile.mkdtemp()

try:
    import openpyxl
except ImportError:
    print("FAIL  openpyxl is not installed")
    sys.exit(1)


def run(script, *a):
    if not os.path.exists(script):
        return subprocess.CompletedProcess([], 9, "", f"{os.path.basename(script)} missing")
    r = subprocess.run([sys.executable, script, *a], capture_output=True, text=True, timeout=180)
    outputs.append(r.stdout)
    return r


def load(p):
    return json.load(open(p, encoding="utf-8"))


def spec_variant(name, base, fn):
    d = copy.deepcopy(load(base))
    fn(d)
    p = os.path.join(T, name + ".json")
    json.dump(d, open(p, "w", encoding="utf-8"), ensure_ascii=False)
    return p


def build(spec, name, *extra):
    out = os.path.join(T, name + ".xlsx")
    r = run(BUILD, spec, "--out", out, *extra, *TODAY)
    return r, out


def tamper(src, name, fn):
    dst = os.path.join(T, name + ".xlsx")
    if not os.path.exists(src):
        return dst
    wb = openpyxl.load_workbook(src)
    fn(wb)
    wb.save(dst)
    return dst


def check(xlsx, *extra):
    return run(CHECK, xlsx, *extra, *TODAY)


def rows(ws):
    return [list(r) for r in ws.iter_rows(values_only=True)]


def header_index(ws, row=1):
    return {str(c.value).strip(): c.column for c in ws[row] if c.value is not None}


# ---------- 1. Rubric workbook ----------
r, RX = build(RUB, "rubric", "--source", SRC)
res.append(("golden rubric builds and passes the check", r.returncode == 0 and os.path.exists(RX)))
wb = openpyxl.load_workbook(RX) if os.path.exists(RX) else None
res.append(("sheets: About, Rubric, Log, Summary", wb is not None and all(s in wb.sheetnames for s in ("About", "Rubric", "Log", "Summary"))))
res.append(("check passes on the saved workbook alone", check(RX, "--source", SRC).returncode == 0))
res.append(("rubric tracker without a source to check against fails", check(RX).returncode == 1))
res.append(("build refuses a rubric with no source", run(BUILD, RUB, "--out", os.path.join(T, "nosrc.xlsx"), *TODAY).returncode != 0))
summary = {}
if wb is not None and "Summary" in wb.sheetnames:
    ws = wb["Summary"]
    hi = header_index(ws)
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0]:
            summary[(row[hi["Person"] - 1], row[hi["Criterion"] - 1])] = {k: row[v - 1] for k, v in hi.items()}
READ = {}
for line in check(RX, "--source", SRC).stdout.splitlines():
    m = re.match(r"READ\s+(<[A-Z0-9_]+>) (\S+) [^:]+: (.*)$", line)
    if m:
        READ[(m.group(1), m.group(2))] = m.group(3)


def reading(p, c):
    return READ.get((p, c), "")


V1, V2, V3 = "<VOLUNTEER_1>", "<VOLUNTEER_2>", "<VOLUNTEER_3>"
res.append(("Summary: one row per person and criterion", len(summary) == 9))
res.append(("3 of 4 at Proficient reads Proficient, where the mean would not", reading(V1, "C1").startswith("Proficient") and "3 of 4" in reading(V1, "C1")))
res.append(("2 of 4 at one level reads Split, not a plurality rating", reading(V1, "C2").startswith("Split")))
res.append(("two observations under a minimum of three read Too few", reading(V1, "C3").startswith("Too few") and "2 of 3" in reading(V1, "C3")))
res.append(("2 of 3 at Developing reads Developing", reading(V2, "C1").startswith("Developing")))
res.append(("4 of 5 at Exemplary with one Not yet reads Exemplary", reading(V2, "C2").startswith("Exemplary") and "4 of 5" in reading(V2, "C2")))
res.append(("no observations reads Too few (0 of 3)", reading(V2, "C3").startswith("Too few") and "0 of 3" in reading(V2, "C3")))
res.append(("level counts recount from the log", "4 Exemplary" in reading(V2, "C2") and "1 Not yet" in reading(V2, "C2")))
cnt = summary.get((V2, "C2"), {})
res.append(("COUNTIFS matches a label as text (\"=\"& prefix), never as a less than test", '"="&$A' in str(cnt.get("Observations", ""))))
res.append(("Summary counts and reading are live formulas on the Log", str(cnt.get("Observations", "")).startswith("=COUNTIFS(Log!") and str(cnt.get("Exemplary", "")).startswith("=COUNTIFS(") and str(cnt.get("Evidence reading", "")).startswith("=IF(")))
res.append(("user's rating and reason carried into Summary", summary.get((V1, "C2"), {}).get("Your rating") == "Exemplary" and "rushed" in str(summary.get((V1, "C2"), {}).get("Reason"))))
allcells = [str(v) for s in (wb.worksheets if wb else []) for row in s.iter_rows(values_only=True) for v in row if v is not None]
res.append(("no AVERAGE and no overall score anywhere in the workbook", wb is not None and not any(re.search(r"(?i)average|overall", v) for v in allcells)))
res.append(("rubric descriptors are written verbatim", wb is not None and any("Clamps every bike at the seat post and keeps tools off the floor." in v for v in allcells)))
r = check(RX, "--source", SRC)
res.append(("check warns on a criterion with no evidence for a person", re.search(r"(?i)warn.*VOLUNTEER_2.*C3", r.stdout) is not None))

bad_spec = {
    "a descriptor not in the source": lambda d: d["criteria"][0]["descriptors"].update({"Proficient": "Clamps the bike and works fast."}),
    "a log criterion the rubric does not name": lambda d: d["observations"][0].update(criterion="C9"),
    "a log level the rubric does not name": lambda d: d["observations"][0].update(level="Advanced"),
    "a date outside the period": lambda d: d["observations"][0].update(date="2026-08-20"),
    "a date after today": lambda d: d["observations"][0].update(date="2026-11-30"),
    "evidence under four words": lambda d: d["observations"][0].update(evidence="Did fine."),
    "evidence copied from the descriptor": lambda d: d["observations"][0].update(evidence="Clamps every bike at the seat post and keeps tools off the floor."),
    "a real name in the person column": lambda d: d["observations"][0].update(person="Dana Whitfield"),
    "a rating that differs from the reading with no reason": lambda d: d["ratings"].append({"person": V2, "criterion": "C1", "rating": "Proficient", "reason": ""}),
    "a rating on a Split reading with no reason": lambda d: d["ratings"][1].update(reason=""),
    "a rating that is not a rubric level": lambda d: d["ratings"][0].update(rating="Excellent"),
    "an em dash in evidence": lambda d: d["observations"][0].update(evidence="Clamped the bike at the seat post — tools on the board."),
}
for name, fn in bad_spec.items():
    p = spec_variant(re.sub(r"\W+", "_", name), RUB, fn)
    r, _ = build(p, "b_" + re.sub(r"\W+", "_", name), "--source", SRC)
    res.append((f"fails: {name}", r.returncode == 1))


def set_log_level(wb):
    ws = wb["Log"]
    hi = header_index(ws)
    for row in range(2, ws.max_row + 1):
        if ws.cell(row=row, column=hi["Person"]).value == V3 and ws.cell(row=row, column=hi["Level"]).value == "Proficient":
            ws.cell(row=row, column=hi["Level"]).value = "Exemplary"
            break


r = check(tamper(RX, "live", set_log_level), "--source", SRC)
res.append(("a level edited in the Log is read live: the check passes with the new reading", r.returncode == 0 and re.search(r"READ\s+<VOLUNTEER_3> C1 [^:]+: Exemplary \(2 of 3\)", r.stdout) is not None))


def type_reading(wb):
    ws = wb["Summary"]
    ws.cell(row=2, column=header_index(ws)["Evidence reading"]).value = "Proficient (3 of 4)"


res.append(("a typed value in place of a Summary formula fails", check(tamper(RX, "typed", type_reading), "--source", SRC).returncode == 1))
r = run(UPDATE, tamper(RX, "typed2", type_reading), "--source", SRC, *TODAY)
res.append(("update.py restores the formulas and the check passes", r.returncode == 0))


def new_person(wb):
    ws = wb["Log"]
    rr = ws.max_row + 1
    for j, v in enumerate(["2026-11-21", "<VOLUNTEER_4>", "C1", "Proficient", "Clamped the bike at the seat post and racked every tool."], start=1):
        ws.cell(row=rr, column=j).value = v


res.append(("a new person typed into the Log with no Summary row fails", check(tamper(RX, "newp", new_person), "--source", SRC).returncode == 1))
r = run(UPDATE, tamper(RX, "newp2", new_person), "--source", SRC, *TODAY)
res.append(("update.py adds the Summary rows for a new person", r.returncode == 0 and "<VOLUNTEER_4> C1" in r.stdout))


def add_average(wb):
    wb["Summary"]["L2"] = "=AVERAGE(E2:H2)"


res.append(("an AVERAGE formula fails", check(tamper(RX, "avg", add_average), "--source", SRC).returncode == 1))

judg = spec_variant("judgment", RUB, lambda d: d["observations"][2].update(evidence="Great attitude at the stand and clamped two kids' bikes correctly."))
r, _ = build(judg, "judgment", "--source", SRC)
res.append(("trait words warn but do not fail", r.returncode == 0 and re.search(r"(?i)warn.*(trait|great attitude)", r.stdout) is not None))
nm = spec_variant("namewarn", RUB, lambda d: d["observations"][4].update(evidence="Handed the tire lever to the rider and talked Priya through seating the second tire."))
r, _ = build(nm, "namewarn", "--source", SRC)
res.append(("a capitalized word in evidence that may be a name warns", r.returncode == 0 and re.search(r"(?i)warn.*Priya", r.stdout) is not None))
late = [{"date": d, "person": V3, "criterion": "C2", "level": "Proficient", "evidence": "Explained each step of the brake bleed to the rider during the repair."} for d in ("2026-11-14", "2026-11-21", "2026-11-28", "2026-11-28", "2026-11-21", "2026-11-14", "2026-11-28")]
rec = spec_variant("recency", RUB, lambda d: d["observations"].extend(late))
r, _ = build(rec, "recency", "--source", SRC)
res.append(("most of a person's evidence in the last quarter of the period warns (recency)", r.returncode == 0 and re.search(r"(?i)warn.*VOLUNTEER_3.*(recen|last quarter)", r.stdout) is not None))

add = os.path.join(T, "add.json")
json.dump([{"date": "2026-11-21", "person": V1, "criterion": "C3", "level": "Proficient", "evidence": "Logged the tube and two brake pads used before the end of the shift."}], open(add, "w", encoding="utf-8"))
ux = os.path.join(T, "upd.xlsx")
if os.path.exists(RX):
    shutil.copy(RX, ux)
r = run(UPDATE, ux, "--add", add, "--source", SRC, *TODAY)
w2 = openpyxl.load_workbook(ux) if os.path.exists(ux) else None
s2 = {}
if w2 is not None and r.returncode == 0:
    ws = w2["Summary"]
    hi = header_index(ws)
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[0]:
            s2[(row[hi["Person"] - 1], row[hi["Criterion"] - 1])] = {k: row[v - 1] for k, v in hi.items()}
res.append(("update.py --add appends the observation and rereads: Proficient 2 of 3", re.search(r"READ\s+<VOLUNTEER_1> C3 [^:]+: Proficient \(2 of 3\)", r.stdout) is not None))
res.append(("update keeps the user's ratings and reasons", s2.get((V1, "C2"), {}).get("Your rating") == "Exemplary"))
res.append(("log grows by one row", w2 is not None and w2["Log"].max_row == wb["Log"].max_row + 1 if wb is not None else False))

r, LX = build(RUB, "labeled", "--source", SRC, "--label")
wl = openpyxl.load_workbook(LX) if os.path.exists(LX) else None
res.append(("label line at the top of About", wl is not None and LABEL in str(wl["About"]["A1"].value)))
res.append(("label line in every sheet's footer", wl is not None and all(LABEL in (s.oddFooter.center.text or "") for s in wl.worksheets)))
res.append(("label line in the file properties", wl is not None and LABEL in (wl.properties.description or "")))
res.append(("no label line when not asked", wb is not None and LABEL not in " ".join(allcells)))

# ---------- 2. Attendance ----------
att = load(ATT)
r, AX = build(ATT, "attendance")
res.append(("golden attendance builds and passes", r.returncode == 0 and os.path.exists(AX)))
wa = openpyxl.load_workbook(AX) if os.path.exists(AX) else None


def cell_ref(ref):
    m = re.match(r"\$?([A-Z]+)\$?(\d+)$", ref)
    col = 0
    for ch in m.group(1):
        col = col * 26 + ord(ch) - 64
    return int(m.group(2)), col


def rng(ws, a, b):
    (r1, c1), (r2, c2) = cell_ref(a), cell_ref(b)
    return [ws.cell(row=i, column=j).value for i in range(r1, r2 + 1) for j in range(c1, c2 + 1)]


def evaluate(ws, f):
    """This harness's own evaluator for the formulas a tracker may use."""
    f = str(f)
    m = re.fullmatch(r"=COUNTIF\(([A-Z]+\d+):([A-Z]+\d+),\s*\"([^\"]*)\"\)", f)
    if m:
        return sum(1 for v in rng(ws, m.group(1), m.group(2)) if str(v or "").strip().lower() == m.group(3).lower())
    m = re.fullmatch(r"=SUM\(([A-Z]+\d+):([A-Z]+\d+)\)", f)
    if m:
        return sum(evaluate(ws, v) if str(v).startswith("=") else (v or 0) for v in rng(ws, m.group(1), m.group(2)))
    m = re.fullmatch(r"=COUNTA\(([A-Z]+\d+):([A-Z]+\d+)\)", f)
    if m:
        return sum(1 for v in rng(ws, m.group(1), m.group(2)) if v not in (None, ""))
    m = re.fullmatch(r"=([A-Z]+\d+)\*([A-Z]+\d+)", f)
    if m:
        a, b = (ws.cell(*cell_ref(x)).value for x in m.groups())
        return (a or 0) * (b or 0)
    return None


def find_row(ws, first):
    for row in ws.iter_rows():
        if str(row[0].value or "").strip() == first:
            return row[0].row
    return None


if wa is not None:
    ws = wa["Attendance"]
    hi = header_index(ws)
    r1 = find_row(ws, "<SINGER_1>")
    tp = ws.cell(row=r1, column=hi.get("Total Present", 0) or 1).value if r1 and "Total Present" in hi else None
    res.append(("per person total is a formula that evaluates to the recount", str(tp).startswith("=") and evaluate(ws, tp) == att["people"]["<SINGER_1>"].count("P")))
    rp = find_row(ws, "Present")
    dcol = 2
    fv = ws.cell(row=rp, column=dcol).value if rp else None
    res.append(("per date total is a formula that evaluates to the recount", str(fv).startswith("=") and evaluate(ws, fv) == sum(1 for v in att["people"].values() if v[0] == "P")))
    res.append(("every person row is inside the per date range", rp is not None and all(find_row(ws, p) < rp for p in att["people"])))
else:
    res += [("per person total is a formula that evaluates to the recount", False), ("per date total is a formula that evaluates to the recount", False), ("every person row is inside the per date range", False)]


def att_mark(wb):
    ws = wb["Attendance"]
    ws.cell(row=find_row(ws, "<SINGER_2>"), column=3).value = "X"


def att_name(wb):
    ws = wb["Attendance"]
    ws.cell(row=find_row(ws, "<SINGER_2>"), column=1).value = "Robin Ames"


def att_below(wb):
    ws = wb["Attendance"]
    rnew = ws.max_row + 1
    ws.cell(row=rnew, column=1).value = "<SINGER_7>"
    for j in range(2, 2 + len(att["dates"])):
        ws.cell(row=rnew, column=j).value = "P"


def att_short(wb):
    ws = wb["Attendance"]
    rp = find_row(ws, "Present")
    v = str(ws.cell(row=rp, column=2).value)
    ws.cell(row=rp, column=2).value = re.sub(r"(\D)(\d+)(,)", lambda m: m.group(1) + str(int(m.group(2)) - 1) + m.group(3), v, count=1)


def att_typed(wb):
    ws = wb["Attendance"]
    ws.cell(row=find_row(ws, "Present"), column=2).value = 6


for name, fn in (("a mark not in the legend", att_mark), ("a real name in the person column", att_name),
                 ("a person added below the totals", att_below), ("a total range that stops a row short", att_short),
                 ("a typed total in place of the formula", att_typed)):
    res.append((f"attendance fails: {name}", check(tamper(AX, "a_" + re.sub(r"\W+", "_", name), fn)).returncode == 1))
ab = tamper(AX, "a_fix", att_below)
r = run(UPDATE, ab, *TODAY)
wf = openpyxl.load_workbook(ab) if r.returncode == 0 else None
if wf is not None:
    ws = wf["Attendance"]
    rp = find_row(ws, "Present")
    res.append(("update.py moves the new person inside the totals and recounts", rp is not None and find_row(ws, "<SINGER_7>") < rp and evaluate(ws, ws.cell(row=rp, column=2).value) == 1 + sum(1 for v in att["people"].values() if v[0] == "P")))
else:
    res.append(("update.py moves the new person inside the totals and recounts", False))
res.append(("check passes after update", check(ab).returncode == 0))

# ---------- 3. Packing list ----------
pk = load(PK)
r, PX = build(PK, "packing")
res.append(("golden packing list builds and passes", r.returncode == 0 and os.path.exists(PX)))
wp = openpyxl.load_workbook(PX) if os.path.exists(PX) else None
grand = sum(x[2] * x[3] for x in pk["rows"])
if wp is not None:
    ws = wp["List"]
    hi = header_index(ws)
    rt = find_row(ws, "Total")
    tcol = hi.get("Total ounces")
    gv = ws.cell(row=rt, column=tcol).value if rt and tcol else None
    res.append(("grand total ounces is a formula that evaluates to the recount", str(gv).startswith("=") and evaluate(ws, gv) == grand))
    lv = ws.cell(row=find_row(ws, "Fuel canister"), column=tcol).value if tcol else None
    res.append(("line total is quantity times ounces each", str(lv).startswith("=") and evaluate(ws, lv) == 16))
    qv = ws.cell(row=rt, column=hi.get("Quantity", 1)).value
    res.append(("quantity total evaluates to the recount", str(qv).startswith("=") and evaluate(ws, qv) == sum(x[2] for x in pk["rows"])))
    cv = ws.cell(row=rt, column=hi.get("Packed", 1)).value
    res.append(("packed count evaluates to the recount", str(cv).startswith("=") and evaluate(ws, cv) == sum(1 for x in pk["rows"] if x[4] == "yes")))
else:
    res += [(n, False) for n in ("grand total ounces is a formula that evaluates to the recount", "line total is quantity times ounces each", "quantity total evaluates to the recount", "packed count evaluates to the recount")]


def pk_text(wb):
    ws = wb["List"]
    ws.cell(row=find_row(ws, "Stove"), column=header_index(ws)["Quantity"]).value = "one"


def pk_line(wb):
    ws = wb["List"]
    hi = header_index(ws)
    rr = find_row(ws, "Stove")
    q = openpyxl.utils.get_column_letter(hi["Quantity"])
    o = openpyxl.utils.get_column_letter(hi["Ounces each"])
    ws.cell(row=rr, column=hi["Total ounces"]).value = f"={q}{rr}+{o}{rr}"


def pk_below(wb):
    ws = wb["List"]
    rnew = ws.max_row + 1
    for j, v in enumerate(["Bear canister", "<HIKER_1>", 1, 37, ""], start=1):
        ws.cell(row=rnew, column=j).value = v


def pk_typed(wb):
    ws = wb["List"]
    ws.cell(row=find_row(ws, "Total"), column=header_index(ws)["Total ounces"]).value = 214


for name, fn in (("text in a number column", pk_text), ("a line total that is not quantity times ounces", pk_line),
                 ("an item added below the totals", pk_below), ("a typed grand total", pk_typed)):
    res.append((f"packing list fails: {name}", check(tamper(PX, "p_" + re.sub(r"\W+", "_", name), fn)).returncode == 1))
pb = tamper(PX, "p_fix", pk_below)
r = run(UPDATE, pb, *TODAY)
wf = openpyxl.load_workbook(pb) if r.returncode == 0 else None
if wf is not None:
    ws = wf["List"]
    hi = header_index(ws)
    rt = find_row(ws, "Total")
    res.append(("update.py brings the new item inside the totals with its line total", rt is not None and find_row(ws, "Bear canister") < rt and evaluate(ws, ws.cell(row=rt, column=hi["Total ounces"]).value) == grand + 37))
else:
    res.append(("update.py brings the new item inside the totals with its line total", False))
addp = os.path.join(T, "addp.json")
json.dump([["Rain jacket", "<HIKER_2>", 2, 7, ""]], open(addp, "w", encoding="utf-8"))
px2 = os.path.join(T, "p_add.xlsx")
if os.path.exists(PX):
    shutil.copy(PX, px2)
r = run(UPDATE, px2, "--add", addp, *TODAY)
res.append(("update.py --add on a list passes the check", r.returncode == 0))

# ---------- 4. Red team findings, 30 Nov 26 ----------
def stray(wb):
    ws = wb["Log"]
    ws.cell(row=2, column=header_index(ws)["Person"]).value = str(ws.cell(row=2, column=2).value) + " "


res.append(("a trailing space Excel will not match fails", check(tamper(RX, "rt_space", stray), "--source", SRC).returncode == 1))


def swap(wb):
    ws = wb["Rubric"]
    rows_ = [r for r in range(2, ws.max_row + 1) if ws.cell(row=r, column=1).value == "C1"]
    a, b = rows_[0], rows_[1]
    va, vb = ws.cell(row=a, column=5).value, ws.cell(row=b, column=5).value
    ws.cell(row=a, column=5).value, ws.cell(row=b, column=5).value = vb, va


def cut(wb):
    ws = wb["Rubric"]
    for r in range(2, ws.max_row + 1):
        if ws.cell(row=r, column=1).value == "C1" and ws.cell(row=r, column=4).value == "Proficient":
            ws.cell(row=r, column=5).value = "Clamps every bike at the seat post"


def cross(wb):
    ws = wb["Rubric"]
    for r in range(2, ws.max_row + 1):
        if ws.cell(row=r, column=1).value == "C1" and ws.cell(row=r, column=4).value == "Proficient":
            ws.cell(row=r, column=5).value = "Explains each step to the rider while doing the repair."


def bad_min(wb):
    ws = wb["About"]
    for r in range(1, ws.max_row + 1):
        if ws.cell(row=r, column=1).value == "Minimum observations":
            ws.cell(row=r, column=2).value = "two"


def extra_sheet(wb):
    wb.create_sheet("My notes")["A1"] = "Review due 15 Dec"


def rename_log(wb):
    wb["Log"].title = "Observations"


for name, fn in (("swapped descriptors", swap), ("a descriptor cut short", cut), ("another criterion's descriptor", cross),
                 ("a minimum written as a word", bad_min)):
    res.append((f"fails: {name}", check(tamper(RX, "rt_" + re.sub(r"\W+", "_", name), fn), "--source", SRC).returncode == 1))
r = check(tamper(RX, "rt_rename", rename_log), "--source", SRC)
res.append(("a renamed sheet fails with a plain message, no traceback", r.returncode == 1 and "Traceback" not in (r.stderr or "") and "rename it back" in r.stdout))
r = check(tamper(RX, "rt_space2", stray), "--source", SRC)
res.append(("no READ lines from a workbook that fails", r.returncode == 1 and re.search(r"(?m)^READ  ", r.stdout) is None))
r = run(UPDATE, tamper(RX, "rt_extra", extra_sheet), "--source", SRC, *TODAY)
res.append(("update.py refuses a workbook with a sheet it would drop", r.returncode == 1 and "My notes" in r.stdout))
nl = spec_variant("notlogged", RUB, lambda d: d.update(not_logged=[{"date": "2026-10-10", "person": V2, "note": "great attitude all shift", "reason": "No descriptor describes it"}]))
r, NX = build(nl, "notlogged", "--source", SRC)
wn = openpyxl.load_workbook(NX) if os.path.exists(NX) else None
res.append(("notes not logged are kept on a Not logged sheet", wn is not None and "Not logged" in wn.sheetnames and wn["Not logged"]["C2"].value == "great attitude all shift"))


def att_dupe(wb):
    ws = wb["Attendance"]
    ws.cell(row=find_row(ws, "<SINGER_2>"), column=1).value = "<SINGER_1>"


def att_text_header(wb):
    ws = wb["Attendance"]
    ws.cell(row=1, column=ws.max_column + 1).value = "Nov 10"


for name, fn in (("two rows with one label", att_dupe), ("a date column headed with text", att_text_header)):
    res.append((f"attendance fails: {name}", check(tamper(AX, "rt_" + re.sub(r"\W+", "_", name), fn)).returncode == 1))
ad = os.path.join(T, "add_exist.json")
json.dump({"people": {"<SINGER_1>": ["P", "P", "P", "P", "P"]}}, open(ad, "w", encoding="utf-8"))
ac = os.path.join(T, "a_exist.xlsx")
if os.path.exists(AX):
    shutil.copy(AX, ac)
res.append(("update.py refuses to overwrite an existing person's marks", run(UPDATE, ac, "--add", ad, *TODAY).returncode == 1))
r = check(AX)
res.append(("attendance totals by date carry the unmarked count", "By date:" in r.stdout and "unmarked" in r.stdout))
r = check(PX)
res.append(("packing list names what is not yet packed", "Not yet packed: Water filter, Fuel canister, First aid kit" in r.stdout))

# ---------- 5. Script output and wiring ----------
res.append(("no semicolons in script output", outputs and not any(";" in o for o in outputs)))
P = os.path.join(SK, "SKILL.md")
txt = open(P, encoding="utf-8").read() if os.path.exists(P) else ""
res.append(("SKILL.md exists with front matter", txt.startswith("---\nname: tracker\n")))
res.append(("SKILL.md under 500 lines", 0 < txt.count("\n") < 500))
res.append(("never pads or rewords the user's evidence", re.search(r"(?i)never pad", txt) is not None))
res.append(("the reply leaves out the workspace (no rules file, spec, or folder check talk)", re.search(r"(?i)leave out|leaves out", txt) is not None))
for need, label in (("../../STANDARDS.md", "reads the standards"), ("Overrides/tracker.md", "reads the override"),
                    ("Reference/Exemplars/tracker/", "reads exemplars"), ("INDEX.md", "searches INDEX.md"),
                    ("AI policy", "AI policy line"), ("save_product.py", "save gate"), ("00 Inbox", "builds in the inbox"),
                    ("<this skill's folder>/scripts/", "script paths"), ("Working label", "uses the working label"),
                    ("substitute.py", "names go in on the user's computer"), ("Label assisted work", "label rule"),
                    ("_archive", "no save script fallback"), ("references/standard.md", "points to the standard")):
    res.append((label, need in txt))
res.append(("cites the research it stands on", all(n in txt for n in ("1201.4", "OPM", "Stevens", "Panko", "MET"))))
res.append(("states the rule: more than half, never an average", re.search(r"(?i)more than half", txt) is not None and re.search(r"(?i)never (an )?averag", txt) is not None))
res.append(("the user writes the rating", re.search(r"(?i)your rating", txt) is not None))
res.append(("no em or en dashes in the skill", not any(ch in txt for ch in "—–")))
std = os.path.join(SK, "references", "standard.md")
st = open(std, encoding="utf-8").read() if os.path.exists(std) else ""
res.append(("standard.md: research table, what changed, sources with URLs", "| Finding | Source | What the tool does |" in st and "What the research changed" in st and st.count("https://") >= 5))
res.append(("standard.md: chosen while the user was away, for review", re.search(r"(?i)while .* away", st) is not None))
cp = os.path.join(H, "tracker", "cases.json")
cases = load(cp) if os.path.exists(cp) else []
res.append(("cases.json: house format", bool(cases) and all({"skills", "id", "query", "files", "expected_behavior"} <= set(c) and c["skills"] == ["dolan-ai:tracker"] for c in cases)))
res.append(("cases.json: three or more judgment cases", sum(1 for c in cases if "grader" not in c) >= 3))
res.append(("cases.json: every script graded", all(any(s in json.dumps(c) for c in cases if c.get("grader")) for s in ("build_tracker.py", "tracker_check.py", "update.py"))))

shutil.rmtree(T, ignore_errors=True)
bad_n = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad_n += 0 if k else 1
print(f"-> {len(res) - bad_n} of {len(res)} pass")
sys.exit(1 if bad_n else 0)
