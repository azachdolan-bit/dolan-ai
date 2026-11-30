#!/usr/bin/env python3
"""The tracker gate. Reads a tracker workbook as saved and checks it in code.

Usage: python3 tracker_check.py <tracker.xlsx> [--source <rubric source file>] [--today YYYY-MM-DD]
A rubric tracker needs --source, the captured file its descriptors come from.

Rubric: every descriptor is in the source verbatim, every log row has a date inside the period and not after
today, a working label, a criterion and level the rubric names, and evidence of at least four words that is not
the descriptor. A rating that differs from the reading, or
sits on a Split or Too few reading, has a reason. Each Summary cell holds the tracker's own formula, and the
reading of the log is printed as READ lines, computed here. No AVERAGE anywhere.
Attendance and list: every total is a formula, its range covers every data row, and it evaluates to an
independent recount. No row below the totals. Marks are in the legend. Numbers are numbers.
Exit 0 = passes (warnings are printed), 1 = fails."""
import datetime as dt
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl  # noqa: E402
from openpyxl.utils import get_column_letter as L  # noqa: E402

import tracker_lib as T  # noqa: E402


def all_text_and_formulas(wb):
    for ws in wb.worksheets:
        for row in ws.iter_rows():
            for c in row:
                if c.value is not None:
                    yield ws.title, c.coordinate, str(c.value)


def common(wb, fails):
    for sheet, coord, v in all_text_and_formulas(wb):
        if v.startswith("=") and re.search(r"(?i)\b(AVERAGE|AVERAGEIF|AVERAGEIFS|AVERAGEA)\s*\(", v):
            fails.append(f"{sheet}!{coord}: an AVERAGE formula. Levels are counted, never averaged")
        if "—" in v or "–" in v:
            fails.append(f"{sheet}!{coord}: an em or en dash")
    about = T.read_about(wb)
    if str(about.get("Label assisted work") or "").lower() == "yes":
        if T.LABEL not in str(about.get("_A1") or ""):
            fails.append("About!A1: the label line is missing")
        for ws in wb.worksheets:
            if T.LABEL not in (ws.oddFooter.center.text or ""):
                fails.append(f"{ws.title}: the label line is missing from the footer")
        if T.LABEL not in (wb.properties.description or ""):
            fails.append("file properties: the label line is missing")


def check_rubric(wb, source, today, fails, warns, reads):
    m = T.read_rubric(wb)
    levels, crit = m["levels"], {c["id"]: c for c in m["criteria"]}
    raw_src = ""
    if not source:
        fails.append("no --source given. A rubric tracker is checked against the captured rubric it came from")
    elif not os.path.exists(source):
        fails.append(f"the source file {source} is not on disk")
    else:
        raw_src = open(source, encoding="utf-8", errors="replace").read()
    src = T.norm(raw_src)
    lines_src = re.sub(r"[ \t\u00a0]+", " ", raw_src)
    if not str(m["pattern"]).startswith("^<"):
        fails.append("Settings: the working label pattern must require angle brackets")
    if not m["minimum_ok"]:
        fails.append(f"About: Minimum observations is \"{m['minimum_raw']}\". Write a whole number, 2 or more")
    elif m["minimum"] < 2:
        fails.append("About: the minimum is under two observations. One observation cannot carry a reading")
    if len(levels) < 2:
        fails.append("About: fewer than two levels")
    if not crit:
        fails.append("Rubric: no criteria")
    if not m["start"] or not m["end"] or m["start"] > m["end"]:
        fails.append("About: the period start and end are missing or reversed")
    descs = []
    for c in m["criteria"]:
        for lv in levels:
            d = T.norm(c["descriptors"].get(lv))
            if not d:
                fails.append(f"Rubric {c['id']}: no descriptor for {lv}")
                continue
            descs.append(d)
            if src and d not in src:
                fails.append(f"Rubric {c['id']} {lv}: descriptor not found verbatim in the source: \"{d[:70]}\"")
            elif src:
                why = placed(lines_src, d, lv, c, m["criteria"])
                if why:
                    fails.append(f"Rubric {c['id']} {lv}: {why}")
    for o in m["observations"]:
        for col, v in zip("BCD", o["raw"]):
            if T.stray_space(v):
                fails.append(f"Log {col}{o['row']}: a stray or doubled space in \"{v}\". Excel will not match it")
    pat = m["pattern"]
    allowed = {w.lower() for w in T.words(src)} | {w.lower() for c in m["criteria"] for w in T.words(c["name"])}
    for o in m["observations"]:
        row = f"Log row {o['row']}"
        d = T.to_date(o["date"])
        if not d:
            fails.append(f"{row}: no readable date")
        else:
            if m["start"] and m["end"] and not (m["start"] <= d <= m["end"]):
                fails.append(f"{row}: {d} is outside the period {m['start']} to {m['end']}")
            if d > today:
                fails.append(f"{row}: {d} is after today")
        if not T.is_label(o["person"], pat):
            fails.append(f"{row}: the person is not a working label (\"{o['person']}\"). Use the label, never a name")
        if o["criterion"] not in crit:
            fails.append(f"{row}: criterion \"{o['criterion']}\" is not in the rubric")
        if o["level"] not in levels:
            fails.append(f"{row}: level \"{o['level']}\" is not a rubric level")
        ev = o["evidence"]
        if len(T.words(ev)) < T.MIN_WORDS:
            fails.append(f"{row}: evidence under {T.MIN_WORDS} words. Write what was seen or heard")
        elif any(x and (ev.rstrip('.') == x.rstrip('.') or x in ev) for x in descs):
            fails.append(f"{row}: evidence copies a rubric descriptor. Write what was seen or heard")
        tw = sorted({w.lower() for w in T.TRAIT.findall(ev)})
        if tw:
            warns.append(f"{row}: trait or judgment words ({', '.join(tw)}). Write what was seen or heard")
        for what, text in (("evidence", ev), ("Why this level", o["why"])):
            nm = T.possible_names(text, allowed)
            if nm:
                warns.append(f"{row}: possible name in {what}: {', '.join(nm)}. Replace a name with the working label")
        if o["why"].lower().startswith("call to confirm"):
            warns.append(f"{row}: a call to confirm ({o['person']} {o['criterion']} {o['level']}). It counts in the reading until the user confirms or changes it")
    for p in m["people"]:
        if not T.is_label(p, pat):
            fails.append(f"About People: \"{p}\" is not a working label")
    # the Summary: canonical formulas, and a reading of the log in code
    got = {(T.norm(g.get("Person")), T.norm(g.get("Criterion"))): g for g in m["summary"]}
    hi = m["summary_header"]
    ws = wb["Summary"]
    if any(o["row"] > T.LOG_MAX for o in m["observations"]):
        fails.append(f"Log: rows past row {T.LOG_MAX} fall outside the Summary formulas. Start a new tracker for the next period")
    for p in m["people"]:
        for cid, c in crit.items():
            obs = [o["level"] for o in m["observations"] if o["person"] == p and o["criterion"] == cid]
            want = T.reading(levels, obs, m["minimum"])
            g = got.get((p, cid))
            if g is None:
                fails.append(f"Summary: no row for {p} {cid}. Run update.py")
                continue
            r = g["row"]
            fo, fc, fl, fr = T.summary_formulas(levels, m["minimum"], r, m["min_ref"])
            expect = [("Observations", fo)] + list(zip(levels, fc)) + [("Last observed", fl), ("Evidence reading", fr)]
            bad = [k for k, f in expect if k not in hi or str(ws.cell(row=r, column=hi[k]).value or "").replace(" ", "") != f.replace(" ", "")]
            if bad:
                fails.append(f"Summary row {r} ({p} {cid}): {', '.join(bad)} is not the tracker's formula (a typed value or an edit). Run update.py")
            mine = sorted(((T.to_date(o["date"]), o) for o in m["observations"] if o["person"] == p and o["criterion"] == cid and T.to_date(o["date"])), key=lambda x: (x[0], x[1]["row"]))
            calls = sum(1 for _, o in mine if o["why"].lower().startswith("call to confirm"))
            reads.append(f"{p} {cid} {c['name']}: {want}" + (f". {T.spread(levels, obs)}. Last observed {mine[-1][0]} ({mine[-1][1]['level']})" if mine else "")
                         + (f". {calls} call to confirm" if calls == 1 else f". {calls} calls to confirm" if calls else ""))
            nm = T.possible_names(g.get("Reason"), allowed)
            if nm:
                warns.append(f"Summary row {r}: possible name in Reason: {', '.join(nm)}. Replace a name with the working label")
            rt, why = T.norm(g.get("Your rating")), T.norm(g.get("Reason"))
            if rt:
                if rt not in levels:
                    fails.append(f"Summary row {r} ({p} {cid}): Your rating \"{rt}\" is not a rubric level")
                elif T.reading_level(want, levels) != rt and not why:
                    fails.append(f"Summary row {r} ({p} {cid}): Your rating {rt} differs from the reading \"{want}\" and has no reason")
            if not obs:
                warns.append(f"{p} {cid}: no evidence logged")
    for k in got:
        if k[0] not in m["people"] or k[1] not in crit:
            fails.append(f"Summary: a row for {k[0]} {k[1]} that the rubric or the people list does not have")
    # recency
    if m["start"] and m["end"]:
        cut = m["start"] + (m["end"] - m["start"]) * 3 / 4
        for p in m["people"]:
            ds = [T.to_date(o["date"]) for o in m["observations"] if o["person"] == p and T.to_date(o["date"])]
            late = sum(1 for d in ds if d > cut)
            if len(ds) >= 4 and late * 2 > len(ds):
                warns.append(f"{p}: {late} of {len(ds)} observations fall in the last quarter of the period (recency). Read the whole period")
    return f"{len(m['observations'])} observations, {len(m['people'])} people, {len(crit)} criteria"


def placed(lines_src, d, lv, c, criteria):
    """The descriptor sits under its own criterion and level in the source, whole."""
    pos = [i for i in range(len(lines_src)) if lines_src.startswith(d, i)]
    if not pos:
        return "descriptor not found on one line in the source"
    locs = [(x.get("locator") or "", x["id"]) for x in criteria if x.get("locator")]
    for i in pos:
        end = i + len(d)
        whole = d[-1] in ".!?" or end == len(lines_src) or lines_src[end] in "\n|"
        before = lines_src[max(0, i - 40):i]
        level_ok = lv.lower() in before.lower()
        own = True
        if c.get("locator") and c["locator"] in lines_src:
            near = max(((lines_src.rfind(l, 0, i), cid) for l, cid in locs), default=(-1, None))
            own = near[1] == c["id"]
        if whole and level_ok and own:
            return ""
    return "descriptor is in the source, but not whole, not under this level's name, or not under this criterion's locator"


def need_formula(ws, r, c, kind, rng, code, want, label, fails):
    v = ws.cell(row=r, column=c).value
    where = f"{ws.title}!{L(c)}{r} ({label})"
    p = T.parse_formula(v)
    if not str(v or "").startswith("="):
        fails.append(f"{where}: a typed total ({v}) in place of a formula. Run update.py")
        return
    if p is None or p[0] != kind or (p[1], p[2]) != rng or (code is not None and str(p[3]).lower() != code.lower()):
        fails.append(f"{where}: the formula {v} does not cover every data row. Run update.py")
        return
    got = T.evaluate(ws, v)
    if got != want:
        fails.append(f"{where}: evaluates to {got}, the recount is {want}")


def check_attendance(wb, fails, warns):
    m = T.read_attendance(wb)
    ws, marks, pat = m["ws"], m["marks"], m["pattern"]
    for j, v in m["odd_headers"]:
        fails.append(f"Attendance {L(j)}1: header \"{v}\" is not a date or a Total column. Write the date as YYYY-MM-DD")
    for i, p in m["dupes"]:
        fails.append(f"Attendance row {i}: a second row for {p}. Give each person one row and one label")
    for i in range(2, ws.max_row + 1):
        for j in [1] + m["date_cols"]:
            v = ws.cell(row=i, column=j).value
            if T.stray_space(v):
                fails.append(f"Attendance {L(j)}{i}: a stray or doubled space in \"{v}\". Excel will not match it")
    if not marks:
        fails.append("About: no marks legend")
    if not m["date_cols"]:
        fails.append("Attendance: no date columns")
    for i in m["below"]:
        fails.append(f"Attendance row {i}: below the totals, so no total counts it. Run update.py")
    names = list(m["people"])
    rows = [i for i in range(2, ws.max_row + 1) if T.norm(ws.cell(row=i, column=1).value) in names]
    for p, i in zip(names, rows):
        if not T.is_label(p, pat):
            fails.append(f"Attendance row {i}: \"{p}\" is not a working label. Use the label, never a name")
        for j, mk in zip(m["date_cols"], m["people"][p]):
            if mk and mk not in marks:
                fails.append(f"Attendance {L(j)}{i}: mark \"{mk}\" is not in the legend ({', '.join(marks)})")
            if not mk:
                warns.append(f"Attendance {L(j)}{i}: unmarked")
    if m["below"]:
        return f"{len(names)} people"
    first, last = m["date_cols"][0] if m["date_cols"] else 2, m["date_cols"][-1] if m["date_cols"] else 2
    for code, name in marks.items():
        c = m["total_cols"].get(name)
        if c is None:
            fails.append(f"Attendance: no Total {name} column")
        else:
            for p, i in zip(names, rows):
                need_formula(ws, i, c, "COUNTIF", ((i, first), (i, last)), code, m["people"][p].count(code), f"{p} {name}", fails)
        r = m["total_rows"].get(name)
        if r is None:
            fails.append(f"Attendance: no {name} totals row")
            continue
        for k, j in enumerate(m["date_cols"]):
            want = sum(1 for p in names if m["people"][p][k] == code)
            need_formula(ws, r, j, "COUNTIF", ((rows[0], j), (rows[-1], j)) if rows else ((2, j), (2, j)), code, want, f"{name} on {m['dates'][k]}", fails)
    return f"{len(names)} people, {len(m['dates'])} dates"


def check_list(wb, fails, warns):
    m = T.read_list(wb)
    ws, cols, lt, idx, pat = m["ws"], m["columns"], m["line_total"], m["idx"], m["pattern"]
    for c in cols + ([{"name": lt["name"]}] if lt else []):
        if c["name"] not in idx:
            fails.append(f"List: no {c['name']} column")
    if m["total_row"] is None:
        fails.append("List: no Total row")
    for i in m["below"]:
        fails.append(f"List row {i}: below the Total row, so no total counts it. Run update.py")
    if fails:
        return f"{len(m['rows'])} rows"
    for row, i in zip(m["rows"], m["row_nums"]):
        for c, v in zip(cols, row):
            if c["type"] in ("check", "person") and T.stray_space(v):
                fails.append(f"List {L(idx[c['name']])}{i}: a stray or doubled space in \"{v}\". Excel will not match it")
            if c["type"] in ("number", "each") and v != "" and (isinstance(v, bool) or not isinstance(v, (int, float))):
                fails.append(f"List {L(idx[c['name']])}{i}: \"{v}\" is not a number")
            if c["type"] == "check" and T.norm(v).lower() not in ("", "yes"):
                fails.append(f"List {L(idx[c['name']])}{i}: \"{v}\" is not yes or blank")
            if c["type"] == "person" and v != "" and not T.is_label(v, pat):
                fails.append(f"List {L(idx[c['name']])}{i}: \"{v}\" is not a working label. Use the label, never a name")
        if lt:
            a, b = idx[lt["of"][0]], idx[lt["of"][1]]
            va, vb = (row[[c["name"] for c in cols].index(x)] for x in lt["of"])
            want = (va or 0) * (vb or 0) if all(isinstance(x, (int, float)) or x == "" for x in (va, vb)) else None
            if want is not None:
                need_formula(ws, i, idx[lt["name"]], "PRODUCT", ((i, a), (i, b)), None, want, f"{lt['name']} for {row[0]}", fails)
    if fails or not m["rows"]:
        return f"{len(m['rows'])} rows"
    r1, r2, tr = m["row_nums"][0], m["row_nums"][-1], m["total_row"]
    names = [c["name"] for c in cols]
    for c in cols + ([{"name": lt["name"], "type": "line"}] if lt else []):
        j = idx[c["name"]]
        if c["type"] == "number":
            want = sum(v for v in (row[names.index(c["name"])] for row in m["rows"]) if isinstance(v, (int, float)))
            need_formula(ws, tr, j, "SUM", ((r1, j), (r2, j)), None, want, f"total {c['name']}", fails)
        elif c["type"] == "line":
            a, b = names.index(lt["of"][0]), names.index(lt["of"][1])
            want = sum((row[a] or 0) * (row[b] or 0) for row in m["rows"])
            need_formula(ws, tr, j, "SUM", ((r1, j), (r2, j)), None, want, f"total {c['name']}", fails)
        elif c["type"] == "check":
            want = sum(1 for row in m["rows"] if T.norm(row[names.index(c["name"])]).lower() == "yes")
            need_formula(ws, tr, j, "COUNTIF", ((r1, j), (r2, j)), "yes", want, f"count {c['name']}", fails)
    return f"{len(m['rows'])} rows"


def totals_line(wb):
    """One line of verified totals for the reply."""
    k = T.kind_of(wb)
    if k == "list":
        m = T.read_list(wb)
        ws, tr = m["ws"], m["total_row"]
        parts = []
        for name, j in m["idx"].items():
            v = ws.cell(row=tr, column=j).value
            if str(v).startswith("="):
                parts.append(f"{name} {T.evaluate(ws, v)}")
        out = "Verified totals: " + ", ".join(parts)
        checks = [c["name"] for c in m["columns"] if c["type"] == "check"]
        for cn in checks:
            k2 = [c["name"] for c in m["columns"]].index(cn)
            left = [str(r[0]) for r in m["rows"] if T.norm(r[k2]).lower() != "yes"]
            out += f". Not yet {cn.lower()}: " + (", ".join(left) if left else "none")
        return out
    if k == "attendance":
        m = T.read_attendance(wb)
        parts = [f"{p}: " + ", ".join(f"{m['people'][p].count(c)} {n}" for c, n in m["marks"].items()) for p in m["people"]]
        per = []
        for n, d in enumerate(m["dates"]):
            col = [m["people"][p][n] for p in m["people"]]
            per.append(f"{d}: " + ", ".join(f"{col.count(c)} {nm}" for c, nm in m["marks"].items()) + f", {col.count('')} unmarked")
        return "Verified totals: " + ". ".join(parts) + ". By date: " + ". ".join(per)
    return ""


def check_workbook(path, source=None, today=None):
    today = today or dt.date.today()
    fails, warns, reads = [], [], []
    try:
        wb = openpyxl.load_workbook(path)
    except Exception as e:  # noqa: BLE001
        return [f"cannot open {path}: {e}"], [], "", []
    kind = T.kind_of(wb)
    if kind is None:
        return ["no About sheet. If it was renamed, rename it back to About. Never rebuild an existing tracker"], [], "", []
    missing = sorted(T.SHEETS.get(kind, set()) - set(wb.sheetnames) - {"Not logged"})
    if missing:
        return [f"sheet {', '.join(missing)} is missing. If it was renamed, rename it back"], [], "", []
    common(wb, fails)
    try:
        if kind == "rubric":
            info = check_rubric(wb, source, today, fails, warns, reads)
        elif kind == "attendance":
            info = check_attendance(wb, fails, warns)
            info += ". " + totals_line(wb) if not fails else ""
        elif kind == "list":
            info = check_list(wb, fails, warns)
            info += ". " + totals_line(wb) if not fails else ""
        else:
            return [f"About: unknown kind \"{kind}\""], [], "", []
    except (KeyError, ValueError, TypeError) as e:
        return fails + [f"the workbook could not be read as a {kind} tracker ({e}). Restore the layout or run update.py"], warns, "", []
    return fails, warns, f"{kind}: {info}", reads


def report(path, fails, warns, info, reads=()):
    for x in (reads if not fails else ()):
        print("READ  " + x)
    for f in fails:
        print("FAIL  " + f)
    for w in warns:
        print("WARN  " + w)
    if fails:
        print(f"NOT READY  {os.path.basename(path)}: {len(fails)} failures, {len(warns)} warnings")
    else:
        print(f"PASS  {os.path.basename(path)}: {info}. {len(warns)} warnings")
    return 1 if fails else 0


def opt(args, k):
    if k in args:
        i = args.index(k)
        if i + 1 >= len(args):
            print(f"FAIL  {k} needs a value")
            sys.exit(1)
        v = args[i + 1]
        del args[i:i + 2]
        return v
    return None


def main():
    args = sys.argv[1:]
    source = opt(args, "--source")
    td = opt(args, "--today")
    if len(args) != 1:
        print(__doc__)
        return 1
    today = dt.date.fromisoformat(td) if td else None
    return report(args[0], *check_workbook(args[0], source, today))


if __name__ == "__main__":
    sys.exit(main())
