#!/usr/bin/env python3
"""Shared parts of the tracker scripts: the workbook layout, the preponderance reading, the formula evaluator
the check uses to verify totals, and the evidence and name heuristics. Dolan AI tracker."""
import datetime as dt
import re

import openpyxl
from openpyxl.styles import Alignment, Font
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."
LABEL_PATTERN = r"^<[A-Z][A-Z0-9_]*>$"
MIN_WORDS = 4
LOG_MAX = 2001
LOG_HEADERS = ("Date", "Person", "Criterion", "Level", "Evidence", "Why this level")
DEFAULT_MIN = 3
TRAIT = re.compile(r"(?i)\b(great|good|bad|poor|excellent|amazing|awesome|terrible|lazy|careless|sloppy|attitude|motivated|"
                   r"unmotivated|unprofessional|energy|seems|seemed|lacks|natural|talented)\b")
CALENDAR = {m for m in "January February March April May June July August September October November December "
            "Jan Feb Mar Apr Jun Jul Aug Sep Sept Oct Nov Dec Monday Tuesday Wednesday Thursday Friday Saturday Sunday I".split()}
BOLD = Font(bold=True)
WRAP = Alignment(wrap_text=True, vertical="top")


# ---------- small helpers ----------
def norm(s):
    return re.sub(r"\s+", " ", str(s or "")).strip()


def stray_space(v):
    """True when a text cell carries a space Excel will not match: leading, trailing, doubled, or non-breaking."""
    return isinstance(v, str) and (v != v.strip() or "  " in v or "\u00a0" in v or "\t" in v or "\n" in v)


def to_date(v):
    if isinstance(v, dt.datetime):
        return v.date()
    if isinstance(v, dt.date):
        return v
    try:
        return dt.date.fromisoformat(str(v).strip()[:10])
    except ValueError:
        return None


def is_label(v, pattern=LABEL_PATTERN):
    return bool(re.match(pattern, str(v or "").strip()))


def words(s):
    return re.findall(r"[A-Za-z0-9']+", str(s or ""))


def possible_names(text, allowed):
    """Capitalized words that do not start a sentence and are not in the source or the calendar."""
    out = []
    for sentence in re.split(r"(?<=[.!?])\s+", re.sub(r"<[^>]+>", " ", str(text or ""))):
        toks = re.findall(r"[A-Za-z][A-Za-z'-]*", sentence)
        for t in toks[1:]:
            if t[0].isupper() and t not in CALENDAR and t.lower() not in allowed and not t.isupper():
                out.append(t)
    return out


# ---------- the reading ----------
def spread(levels, observed):
    return ", ".join(f"{observed.count(lv)} {lv}" for lv in reversed(levels) if observed.count(lv))


def reading(levels, observed, minimum):
    """levels low to high, observed = list of level names. The same text the Summary formula shows."""
    n = len(observed)
    if n < minimum:
        return f"Too few ({n} of {minimum})"
    for lv in levels:
        if observed.count(lv) * 2 > n:
            return f"{lv} ({observed.count(lv)} of {n})"
    return f"Split ({n})"


def summary_formulas(levels, minimum, r, min_ref="About!$B$8"):
    """The canonical Summary formulas for row r: observations, one count per level, the reading.
    Every criterion is "="&cell, so a label that starts with < is matched as text, not read as less than."""
    rng = lambda col: f"Log!${col}$2:${col}${LOG_MAX}"
    first, last = L(5), L(4 + len(levels))
    eq = lambda c: f'"="&{c}'
    obs = f"=COUNTIFS({rng('B')},{eq(f'$A{r}')},{rng('C')},{eq(f'$B{r}')})"
    counts = [f"=COUNTIFS({rng('B')},{eq(f'$A{r}')},{rng('C')},{eq(f'$B{r}')},{rng('D')},{eq(f'{L(5 + k)}$1')})" for k in range(len(levels))]
    span, mx = f"{first}{r}:{last}{r}", f"MAX({first}{r}:{last}{r})"
    latest = f'=IF(D{r}=0,"",_xlfn.MAXIFS({rng("A")},{rng("B")},{eq(f"$A{r}")},{rng("C")},{eq(f"$B{r}")}))'
    read = (f'=IF(D{r}<{min_ref},"Too few ("&D{r}&" of "&{min_ref}&")",IF({mx}*2>D{r},'
            f'INDEX(${first}$1:${last}$1,MATCH({mx},{span},0))&" ("&{mx}&" of "&D{r}&")","Split ("&D{r}&")"))')
    return obs, counts, latest, read


def reading_level(text, levels):
    for lv in sorted(levels, key=len, reverse=True):
        if str(text).startswith(lv + " ("):
            return lv
    return None


# ---------- formulas ----------
def ref(cell):
    m = re.fullmatch(r"\$?([A-Z]+)\$?(\d+)", cell)
    col = 0
    for ch in m.group(1):
        col = col * 26 + ord(ch) - 64
    return int(m.group(2)), col


FORMS = {
    "COUNTIF": re.compile(r'=COUNTIF\((\$?[A-Z]+\$?\d+):(\$?[A-Z]+\$?\d+),\s*"([^"]*)"\)'),
    "SUM": re.compile(r"=SUM\((\$?[A-Z]+\$?\d+):(\$?[A-Z]+\$?\d+)\)"),
    "PRODUCT": re.compile(r"=(\$?[A-Z]+\$?\d+)\*(\$?[A-Z]+\$?\d+)"),
}


def parse_formula(f):
    """Returns (kind, (r1, c1), (r2, c2), extra) or None."""
    f = str(f or "").replace(" ", "")
    for kind, rx in FORMS.items():
        m = rx.fullmatch(f)
        if m:
            if kind == "PRODUCT":
                return kind, ref(m.group(1)), ref(m.group(2)), None
            return kind, ref(m.group(1)), ref(m.group(2)), m.group(3) if kind == "COUNTIF" else None
    return None


def evaluate(ws, f, depth=0):
    p = parse_formula(f)
    if p is None or depth > 3:
        return None
    kind, (r1, c1), (r2, c2), extra = p
    if kind == "PRODUCT":
        a, b = ws.cell(row=r1, column=c1).value, ws.cell(row=r2, column=c2).value
        a = evaluate(ws, a, depth + 1) if str(a).startswith("=") else a
        b = evaluate(ws, b, depth + 1) if str(b).startswith("=") else b
        if not all(isinstance(x, (int, float)) or x is None for x in (a, b)):
            return None
        return (a or 0) * (b or 0)
    vals = [ws.cell(row=i, column=j).value for i in range(r1, r2 + 1) for j in range(c1, c2 + 1)]
    if kind == "COUNTIF":
        return sum(1 for v in vals if norm(v).lower() == extra.lower())
    total = 0
    for v in vals:
        if str(v).startswith("="):
            v = evaluate(ws, v, depth + 1)
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            total += v
    return total


# ---------- About sheet ----------
SETTINGS = ("Kind", "Working label pattern", "Label assisted work")
ABOUT_FIRST = 3


def about_row(pairs, key):
    """The About row a key lands on, for formulas that read it."""
    shown = [k for k, _ in pairs if k not in SETTINGS]
    return ABOUT_FIRST + shown.index(key)


def write_about(wb, pairs, title, label):
    """Plain lines for the user on About. The check's settings on a hidden Settings sheet."""
    ws = wb.active
    ws.title = "About"
    ws["A1"] = LABEL if label else title
    ws["A1"].font = BOLD
    st = wb.create_sheet("Settings")
    st.sheet_state = "hidden"
    r, rs = ABOUT_FIRST, 1
    for k, v in pairs:
        if k in SETTINGS:
            st.cell(row=rs, column=1, value=k)
            st.cell(row=rs, column=2, value=v)
            rs += 1
            continue
        ws.cell(row=r, column=1, value=k).font = BOLD
        ws.cell(row=r, column=2, value=v).alignment = WRAP
        r += 1
    ws.column_dimensions["A"].width = 30
    ws.column_dimensions["B"].width = 90
    return ws


def read_about(wb):
    out = {}
    for name, first in (("Settings", 1), ("About", 2)):
        if name not in wb.sheetnames:
            continue
        for row in wb[name].iter_rows(min_row=first, values_only=True):
            if row and row[0]:
                out[str(row[0]).strip()] = row[1] if len(row) > 1 else None
    out["_A1"] = wb["About"]["A1"].value
    return out


def split_list(v):
    return [x.strip() for x in str(v or "").split("|") if x.strip()]


def finish(wb, label):
    for ws in wb.worksheets:
        ws.oddFooter.center.text = LABEL if label else ""
    if label:
        wb.properties.description = LABEL


def header(ws, names, widths=None):
    for j, n in enumerate(names, start=1):
        c = ws.cell(row=1, column=j, value=n)
        c.font = BOLD
        c.alignment = WRAP
        ws.column_dimensions[L(j)].width = (widths or {}).get(n, max(12, len(str(n)) + 2))
    ws.freeze_panes = "A2"


# ---------- rubric workbook ----------
def write_rubric(model, path, label):
    levels, crit, about = model["levels"], model["criteria"], model["about"]
    wb = openpyxl.Workbook()
    pairs = [
        ("Kind", "rubric"), ("Title", model["title"]), ("Source", about.get("Source", "")),
        ("Period start", str(model["start"])), ("Period end", str(model["end"])),
        ("Minimum observations", model["minimum"]), ("Levels, low to high", " | ".join(levels)),
        ("People", " | ".join(model["people"])), ("Working label pattern", model.get("pattern", LABEL_PATTERN)),
        ("Label assisted work", "yes" if label else "no"),
        ("Reading rule", f"A level is the reading when it holds more than half of at least {model['minimum']} observations. "
                         "Otherwise the reading is Split or Too few. The rater writes Your rating, with a reason when it differs "
                         "from the reading or the reading is Split or Too few."),
        ("To add an observation", "Type a row in Log: the date, the person's label, the criterion, the level, and what was seen "
                                  "or heard. The Summary counts it when the workbook recalculates."),
        ("To add a person", "Ask for an update. The Summary needs a row for each person."),
        ("A new rubric or a new period", "Start a new tracker."),
        ("Dates", "The tracker check refuses a row dated outside the period or after today. Ask for a check after typing rows."),
        ("Built on", str(model["today"])),
    ]
    write_about(wb, pairs, model["title"], label)
    min_ref = f"About!$B${about_row(pairs, 'Minimum observations')}"
    ws = wb.create_sheet("Rubric")
    header(ws, ["Criterion", "Name", "Locator", "Level", "Descriptor"], {"Name": 24, "Descriptor": 80})
    r = 2
    for c in crit:
        for lv in reversed(levels):
            for j, v in enumerate([c["id"], c["name"], c.get("locator", ""), lv, c["descriptors"].get(lv, "")], start=1):
                ws.cell(row=r, column=j, value=v).alignment = WRAP
            r += 1
    ws = wb.create_sheet("Log")
    header(ws, list(LOG_HEADERS),
           {"Date": 12, "Person": 18, "Evidence": 70, "Why this level": 50})
    obs = sorted(model["observations"], key=lambda o: (to_date(o["date"]) or dt.date.max, str(o["person"])))
    for i, o in enumerate(obs, start=2):
        d = to_date(o["date"])
        ws.cell(row=i, column=1, value=d if d else o["date"]).number_format = "yyyy-mm-dd"
        for j, k in enumerate(("person", "criterion", "level", "evidence", "why"), start=2):
            ws.cell(row=i, column=j, value=o.get(k) or None).alignment = WRAP
    for col, items in (("B", model["people"]), ("C", [c["id"] for c in crit]), ("D", levels)):
        if items and len(",".join(items)) < 250:
            dv = DataValidation(type="list", formula1='"' + ",".join(items) + '"', allow_blank=True)
            dv.add(f"{col}2:{col}{LOG_MAX}")
            ws.add_data_validation(dv)
    ws = wb.create_sheet("Summary")
    cols = ["Person", "Criterion", "Name", "Observations", *levels, "Last observed", "Evidence reading", "Your rating", "Reason"]
    header(ws, cols, {"Name": 24, "Evidence reading": 26, "Reason": 50})
    r = 2
    for p in model["people"]:
        for c in crit:
            rt = model["ratings"].get((p, c["id"]), {})
            fo, fc, fl, fr = summary_formulas(levels, model["minimum"], r, min_ref)
            vals = [p, c["id"], c["name"], fo, *fc, fl, fr, rt.get("rating") or None, rt.get("reason") or None]
            for j, v in enumerate(vals, start=1):
                ws.cell(row=r, column=j, value=v).alignment = WRAP
            ws.cell(row=r, column=5 + len(levels)).number_format = "yyyy-mm-dd"
            r += 1
    dvr = DataValidation(type="list", formula1='"' + ",".join(levels) + '"', allow_blank=True)
    dvr.add(f"{L(len(cols) - 1)}2:{L(len(cols) - 1)}{max(r, 3)}")
    ws.add_data_validation(dvr)
    ws = wb.create_sheet("Not logged")
    header(ws, ["Date", "Person", "Note", "Why not logged"], {"Date": 12, "Person": 18, "Note": 70, "Why not logged": 50})
    for i, n in enumerate(model.get("not_logged") or [], start=2):
        d = to_date(n.get("date"))
        ws.cell(row=i, column=1, value=d if d else n.get("date")).number_format = "yyyy-mm-dd"
        for j, k in enumerate(("person", "note", "reason"), start=2):
            ws.cell(row=i, column=j, value=n.get(k) or None).alignment = WRAP
    finish(wb, label)
    wb.save(path)


def read_rubric(wb):
    about = read_about(wb)
    levels = split_list(about.get("Levels, low to high"))
    crit, order = {}, []
    for row in wb["Rubric"].iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:
            continue
        cid = str(row[0]).strip()
        if cid not in crit:
            crit[cid] = {"id": cid, "name": row[1], "locator": row[2], "descriptors": {}}
            order.append(cid)
        crit[cid]["descriptors"][str(row[3]).strip()] = row[4]
    obs = []
    ws = wb["Log"]
    for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not row or all(v in (None, "") for v in row[:5]):
            continue
        v = list(row[:6]) + [None] * (6 - len(row[:6]))
        obs.append({"row": i, "date": v[0], "person": norm(v[1]), "criterion": norm(v[2]), "level": norm(v[3]),
                    "evidence": str(v[4] or "").strip(), "why": str(v[5] or "").strip(), "raw": v[1:4]})
    ratings, summary = {}, []
    ws = wb["Summary"]
    hi = {str(c.value).strip(): c.column for c in ws[1] if c.value is not None}
    for i, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
        if not row or not row[0]:
            continue
        g = {k: row[c - 1] if c - 1 < len(row) else None for k, c in hi.items()}
        g["row"] = i
        summary.append(g)
        ratings[(norm(g.get("Person")), norm(g.get("Criterion")))] = {"rating": norm(g.get("Your rating")), "reason": norm(g.get("Reason"))}
    people = split_list(about.get("People"))
    for o in obs:
        if o["person"] and o["person"] not in people:
            people.append(o["person"])
    raw_min = about.get("Minimum observations")
    minimum = raw_min if isinstance(raw_min, int) and not isinstance(raw_min, bool) else None
    if minimum is None and re.fullmatch(r"\d+", str(raw_min or "").strip()):
        minimum = int(str(raw_min).strip())
    not_logged = []
    if "Not logged" in wb.sheetnames:
        for row in wb["Not logged"].iter_rows(min_row=2, values_only=True):
            if row and any(v not in (None, "") for v in row[:4]):
                v = list(row[:4]) + [None] * (4 - len(row[:4]))
                not_logged.append({"date": v[0], "person": norm(v[1]), "note": str(v[2] or "").strip(), "reason": str(v[3] or "").strip()})
    try:
        min_ref = "About!$B$" + str(next(c.row for c in wb["About"]["A"] if str(c.value or "").strip() == "Minimum observations"))
    except StopIteration:
        min_ref = "About!$B$8"
    return {"min_ref": min_ref, "about": about, "title": about.get("Title"), "levels": levels, "criteria": [crit[c] for c in order],
            "observations": obs, "ratings": ratings, "summary": summary, "summary_header": hi, "people": people,
            "start": to_date(about.get("Period start")), "end": to_date(about.get("Period end")),
            "minimum": minimum if minimum is not None else DEFAULT_MIN, "minimum_raw": raw_min, "minimum_ok": minimum is not None,
            "not_logged": not_logged,
            "pattern": about.get("Working label pattern") or LABEL_PATTERN}


# ---------- count trackers ----------
def write_attendance(model, path, label):
    marks, dates, people = model["marks"], model["dates"], model["people"]
    wb = openpyxl.Workbook()
    write_about(wb, [
        ("Kind", "attendance"), ("Title", model["title"]),
        ("Marks", " | ".join(f"{k} = {v}" for k, v in marks.items())),
        ("Working label pattern", model.get("pattern", LABEL_PATTERN)),
        ("Label assisted work", "yes" if label else "no"), ("Totals read on", str(model["today"])),
    ], model["title"], label)
    ws = wb.create_sheet("Attendance")
    header(ws, ["Person"] + [""] * len(dates) + [f"Total {v}" for v in marks.values()], {"Person": 18})
    for j, d in enumerate(dates, start=2):
        c = ws.cell(row=1, column=j, value=to_date(d) or d)
        c.number_format = "yyyy-mm-dd"
        c.font = BOLD
        ws.column_dimensions[L(j)].width = 12
    n, first, last = len(people), L(2), L(1 + len(dates))
    for i, (p, row) in enumerate(people.items(), start=2):
        ws.cell(row=i, column=1, value=p)
        for j, m in enumerate(row, start=2):
            ws.cell(row=i, column=j, value=m or None)
        for k, code in enumerate(marks, start=2 + len(dates)):
            ws.cell(row=i, column=k, value=f'=COUNTIF({first}{i}:{last}{i},"{code}")')
    for t, (code, name) in enumerate(marks.items()):
        r = 2 + n + t
        ws.cell(row=r, column=1, value=name).font = BOLD
        for j in range(2, 2 + len(dates)):
            ws.cell(row=r, column=j, value=f'=COUNTIF({L(j)}2:{L(j)}{1 + n},"{code}")')
    if dates and n:
        dv = DataValidation(type="list", formula1='"' + ",".join(marks) + '"', allow_blank=True)
        dv.add(f"{first}2:{last}{1 + n}")
        ws.add_data_validation(dv)
    finish(wb, label)
    wb.save(path)


def read_attendance(wb):
    about = read_about(wb)
    marks = {}
    for part in split_list(about.get("Marks")):
        k, _, v = part.partition("=")
        marks[k.strip()] = v.strip()
    ws = wb["Attendance"]
    date_cols, total_cols, odd = [], {}, []
    for c in ws[1]:
        if c.column == 1 or c.value is None:
            continue
        if str(c.value).startswith("Total "):
            total_cols[str(c.value)[6:].strip()] = c.column
        elif to_date(c.value):
            date_cols.append(c.column)
        else:
            odd.append((c.column, c.value))
    names = set(marks.values())
    people, total_rows, below, dupes = {}, {}, [], []
    for i in range(2, ws.max_row + 1):
        a = norm(ws.cell(row=i, column=1).value)
        if not a:
            continue
        if a in names:
            total_rows[a] = i
            continue
        if total_rows:
            below.append(i)
        if a in people:
            dupes.append((i, a))
        people[a] = [norm(ws.cell(row=i, column=j).value) for j in date_cols]
    dates = [to_date(ws.cell(row=1, column=j).value) for j in date_cols]
    return {"about": about, "title": about.get("Title"), "marks": marks, "dates": dates, "people": people,
            "date_cols": date_cols, "total_cols": total_cols, "total_rows": total_rows, "below": below,
            "dupes": dupes, "odd_headers": odd,
            "pattern": about.get("Working label pattern") or LABEL_PATTERN, "ws": ws}


def write_list(model, path, label):
    cols, rows, lt = model["columns"], model["rows"], model.get("line_total")
    wb = openpyxl.Workbook()
    write_about(wb, [
        ("Kind", "list"), ("Title", model["title"]),
        ("Columns", " | ".join(f"{c['name']}:{c['type']}" for c in cols)),
        ("Line total", f"{lt['name']} = {lt['of'][0]} x {lt['of'][1]}" if lt else ""),
        ("Working label pattern", model.get("pattern", LABEL_PATTERN)),
        ("Label assisted work", "yes" if label else "no"), ("Totals read on", str(model["today"])),
    ], model["title"], label)
    ws = wb.create_sheet("List")
    names = [c["name"] for c in cols] + ([lt["name"]] if lt else [])
    header(ws, names, {cols[0]["name"]: 28})
    idx = {n: j for j, n in enumerate(names, start=1)}
    n = len(rows)
    for i, row in enumerate(rows, start=2):
        for j, v in enumerate(row[:len(cols)], start=1):
            ws.cell(row=i, column=j, value=v if v != "" else None)
        if lt:
            a, b = L(idx[lt["of"][0]]), L(idx[lt["of"][1]])
            ws.cell(row=i, column=idx[lt["name"]], value=f"={a}{i}*{b}{i}")
    r = 2 + n
    ws.cell(row=r, column=1, value="Total").font = BOLD
    for c in cols + ([{"name": lt["name"], "type": "number"}] if lt else []):
        j = idx[c["name"]]
        if c["type"] == "number":
            ws.cell(row=r, column=j, value=f"=SUM({L(j)}2:{L(j)}{1 + n})").font = BOLD
        elif c["type"] == "check":
            ws.cell(row=r, column=j, value=f'=COUNTIF({L(j)}2:{L(j)}{1 + n},"yes")').font = BOLD
    finish(wb, label)
    wb.save(path)


def read_list(wb):
    about = read_about(wb)
    cols = []
    for part in split_list(about.get("Columns")):
        nm, _, tp = part.rpartition(":")
        cols.append({"name": nm.strip(), "type": tp.strip()})
    lt = None
    m = re.match(r"(.+?) = (.+?) x (.+)$", str(about.get("Line total") or ""))
    if m:
        lt = {"name": m.group(1).strip(), "of": [m.group(2).strip(), m.group(3).strip()]}
    ws = wb["List"]
    idx = {str(c.value).strip(): c.column for c in ws[1] if c.value is not None}
    rows, row_nums, total_row, below = [], [], None, []
    for i in range(2, ws.max_row + 1):
        vals = [ws.cell(row=i, column=idx.get(c["name"], 0) or 1).value if c["name"] in idx else None for c in cols]
        if all(v in (None, "") for v in vals):
            continue
        if norm(vals[0]) == "Total":
            total_row = i
            continue
        if total_row:
            below.append(i)
        rows.append(["" if v is None else v for v in vals])
        row_nums.append(i)
    return {"about": about, "title": about.get("Title"), "columns": cols, "line_total": lt, "rows": rows,
            "row_nums": row_nums, "total_row": total_row, "below": below, "idx": idx,
            "pattern": about.get("Working label pattern") or LABEL_PATTERN, "ws": ws}


SHEETS = {"rubric": {"About", "Settings", "Rubric", "Log", "Summary", "Not logged"},
          "attendance": {"About", "Settings", "Attendance"}, "list": {"About", "Settings", "List"}}


def kind_of(wb):
    if "About" not in wb.sheetnames:
        return None
    return str(read_about(wb).get("Kind") or "").strip().lower()
