#!/usr/bin/env python3
"""Build a tracker workbook from a spec, then run the gate on it.

Usage: python3 build_tracker.py <spec.json> --out <tracker.xlsx> [--source <rubric source file>] [--label] [--today YYYY-MM-DD]
Kinds: rubric (an observation log read by preponderance), attendance (also an accountability sheet),
list (a packing list, roster, or inventory). references/spec.md gives the fields.
A rubric spec needs --source. The workbook is written only when it passes tracker_check.py.
Exit 0 = built and passes, 1 = refused."""
import datetime as dt
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tracker_check as C  # noqa: E402
import tracker_lib as T  # noqa: E402


def rubric_model(s, today):
    crit = s.get("criteria") or []
    people = list(s.get("people") or [])
    for o in s.get("observations") or []:
        if o.get("person") and o["person"] not in people:
            people.append(o["person"])
    ratings = {(r["person"], r["criterion"]): r for r in s.get("ratings") or []}
    return {"title": s.get("title", "Tracker"), "about": {"Source": s.get("source", "")},
            "levels": s.get("levels") or [], "criteria": crit, "people": people,
            "observations": s.get("observations") or [], "ratings": ratings, "not_logged": s.get("not_logged") or [],
            "start": s.get("period", {}).get("start"), "end": s.get("period", {}).get("end"),
            "minimum": int(s.get("minimum", T.DEFAULT_MIN)), "today": today, "pattern": s.get("label_pattern", T.LABEL_PATTERN)}


def main():
    args = sys.argv[1:]
    out = C.opt(args, "--out")
    source = C.opt(args, "--source")
    td = C.opt(args, "--today")
    label = "--label" in args
    if label:
        args.remove("--label")
    if len(args) != 1 or not out:
        print(__doc__)
        return 1
    today = dt.date.fromisoformat(td) if td else dt.date.today()
    spec = json.load(open(args[0], encoding="utf-8"))
    kind = spec.get("kind")
    if kind == "rubric":
        if not source:
            print("REFUSED  a rubric tracker is built from the user's own rubric. Pass --source <captured rubric file>")
            return 1
        T.write_rubric(rubric_model(spec, today), out, label)
    elif kind == "attendance":
        T.write_attendance({"title": spec.get("title", "Attendance"), "marks": spec["marks"], "dates": spec["dates"],
                            "people": spec["people"], "today": today, "pattern": spec.get("label_pattern", T.LABEL_PATTERN)}, out, label)
    elif kind == "list":
        T.write_list({"title": spec.get("title", "List"), "columns": spec["columns"], "rows": spec["rows"],
                      "line_total": spec.get("line_total"), "today": today, "pattern": spec.get("label_pattern", T.LABEL_PATTERN)}, out, label)
    else:
        print(f"REFUSED  unknown kind \"{kind}\". Use rubric, attendance, or list")
        return 1
    fails, warns, info, reads = C.check_workbook(out, source, today)
    code = C.report(out, fails, warns, info, reads)
    if code:
        os.remove(out)
        print("Not written. Fix the spec and build again")
    else:
        print(f"BUILT  {out}")
    return code


if __name__ == "__main__":
    sys.exit(main())
