#!/usr/bin/env python3
"""Add rows to a tracker and rewrite it: the rubric Summary gets a row for every person and criterion, and every total is
rewritten to cover every data row, including rows typed below the totals. The user's ratings and reasons
are kept. Then the gate runs.

Usage: python3 update.py <tracker.xlsx> [--add <rows.json>] [--source <rubric source file>] [--today YYYY-MM-DD]
rows.json, rubric: a list of observations {"date", "person", "criterion", "level", "evidence", "why"}, or
  {"observations": [...], "not_logged": [{"date", "person", "note", "reason"}]}.
rows.json, list: a list of rows in column order, without the line total.
rows.json, attendance: {"people": {"<LABEL>": [one mark per date]}} for new people, or
  {"dates": ["YYYY-MM-DD"], "people": {"<LABEL>": [one mark per new date]}} for new dates.
It sorts the Log by date and never changes a row's words. It refuses a workbook with sheets or columns it
would drop. Cell comments and formatting are not kept.
Run it on the copy in 00 Inbox, then save. Exit 0 = updated and passes, 1 = fails."""
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import openpyxl  # noqa: E402

import tracker_check as C  # noqa: E402
import tracker_lib as T  # noqa: E402


def main():
    args = sys.argv[1:]
    add = C.opt(args, "--add")
    source = C.opt(args, "--source")
    td = C.opt(args, "--today")
    if len(args) != 1:
        print(__doc__)
        return 1
    path = args[0]
    today = dt.date.fromisoformat(td) if td else dt.date.today()
    extra = json.load(open(add, encoding="utf-8")) if add else None
    wb = openpyxl.load_workbook(path)
    kind = T.kind_of(wb)
    extra_sheets = [n for n in wb.sheetnames if n not in T.SHEETS.get(kind, set())]
    known = {"rubric": {"Log": T.LOG_HEADERS}, "attendance": {}, "list": {}}.get(kind, {})
    extra_cols = [f"{n}!{c.column_letter}1 \"{c.value}\"" for n, hdr in known.items() if n in wb.sheetnames
                  for c in wb[n][1] if c.value is not None and str(c.value).strip() not in hdr]
    if kind == "list" and "List" in wb.sheetnames:
        m0 = T.read_list(wb)
        names = {c["name"] for c in m0["columns"]} | ({m0["line_total"]["name"]} if m0["line_total"] else set())
        extra_cols += [f"List!{c.column_letter}1 \"{c.value}\"" for c in wb["List"][1] if c.value is not None and str(c.value).strip() not in names]
    if kind == "rubric" and "Summary" in wb.sheetnames:
        lv = T.split_list(T.read_about(wb).get("Levels, low to high"))
        hdr = {"Person", "Criterion", "Name", "Observations", *lv, "Last observed", "Evidence reading", "Your rating", "Reason"}
        extra_cols += [f"Summary!{c.column_letter}1 \"{c.value}\"" for c in wb["Summary"][1] if c.value is not None and str(c.value).strip() not in hdr]
    if extra_sheets or extra_cols:
        print("FAIL  update rewrites the workbook and would drop what the user added: " + ", ".join(extra_sheets + extra_cols))
        print("Nothing written. Move that content to its own file, or add it to the tracker by hand")
        return 1
    label = str(T.read_about(wb).get("Label assisted work") or "").lower() == "yes"
    if kind == "rubric":
        m = T.read_rubric(wb)
        obs = [{k: o[k] for k in ("date", "person", "criterion", "level", "evidence", "why")} for o in m["observations"]]
        if isinstance(extra, dict):
            m["not_logged"] = m["not_logged"] + list(extra.get("not_logged") or [])
            extra = extra.get("observations") or []
        for o in extra or []:
            obs.append(o)
            if o.get("person") and o["person"] not in m["people"]:
                m["people"].append(o["person"])
        m["observations"] = obs
        m["today"] = today
        m["about"] = {"Source": m["about"].get("Source", "")}
        T.write_rubric(m, path, label)
    elif kind == "attendance":
        m = T.read_attendance(wb)
        dates, people = [str(d) for d in m["dates"]], dict(m["people"])
        if extra:
            new_dates = extra.get("dates") or []
            for p, marks in (extra.get("people") or {}).items():
                if not new_dates and p in people:
                    print(f"FAIL  {p} already has a row. Add new dates with \"dates\", or change marks in the workbook")
                    return 1
                want = len(new_dates) if new_dates else len(dates)
                if len(marks) != want:
                    print(f"FAIL  {p}: {len(marks)} marks for {want} dates")
                    return 1
                if new_dates:
                    people.setdefault(p, [""] * len(dates))
                else:
                    people[p] = list(marks) + [""] * (len(dates) - len(marks))
            if new_dates:
                for p in people:
                    people[p] = people[p] + list((extra.get("people") or {}).get(p, [""] * len(new_dates)))
                dates += new_dates
        T.write_attendance({"title": m["title"], "marks": m["marks"], "dates": dates, "people": people,
                            "today": today, "pattern": m["pattern"]}, path, label)
    elif kind == "list":
        m = T.read_list(wb)
        rows = m["rows"] + [list(r) for r in (extra or [])]
        T.write_list({"title": m["title"], "columns": m["columns"], "rows": rows, "line_total": m["line_total"],
                      "today": today, "pattern": m["pattern"]}, path, label)
    else:
        print(f"FAIL  {path}: not a tracker workbook (kind \"{kind}\")")
        return 1
    fails, warns, info, reads = C.check_workbook(path, source, today)
    print(f"UPDATED  {path}")
    return C.report(path, fails, warns, info, reads)


if __name__ == "__main__":
    sys.exit(main())
