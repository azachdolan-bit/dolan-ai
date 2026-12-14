#!/usr/bin/env python3
"""The findings gate for an app walkthrough. Report what was seen, never a score.

Fails on: no app version, no not tested list, an unknown check, simulated use with no seed or cast, a finding with no id
or a repeated id, no screen, no description, a grade other than A, B, or C, a grade A finding whose picture is not on
disk, a score, rating, or satisfaction number anywhere, a fix rank that repeats or is not a positive whole number,
an unknown need, and in a replay (or with --prior) an earlier finding dropped or left without closed, still open,
or new.

Usage: python3 findings_check.py <findings.json> [--prior <earlier findings.json>] [--table]
Exit 0 = pass, 1 = a failure, 2 = usage.
"""
import json
import os
import re
import sys

CHECKS = {"page pass", "persona walkthrough", "simulated use", "play-through", "replay"}
STATUS = {"closed", "still open", "new"}
NEEDS = {"database", "decision"}
SCORE_KEYS = re.compile(r"^(score|rating|ratings|satisfaction|nps|stars|sus|grade_score)$", re.I)
SCORE_TEXT = re.compile(r"\b\d+(?:\.\d+)?\s*(?:/\s*10|out of (?:5|10)|stars?)\b|\bsatisfaction (?:score|rating)\b|\bNPS\b", re.I)


def walk_keys(o, path=""):
    if isinstance(o, dict):
        for k, v in o.items():
            yield path + k, k, v
            yield from walk_keys(v, path + k + ".")
    elif isinstance(o, list):
        for i, v in enumerate(o):
            yield from walk_keys(v, f"{path}{i}.")


def main():
    for s in (sys.stdout, sys.stderr):  # Windows consoles default to a code page that cannot print every character
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    prior = None
    if "--prior" in sys.argv:
        i = sys.argv.index("--prior")
        prior = sys.argv[i + 1] if i + 1 < len(sys.argv) else None
        args = [a for a in args if a != prior]
    if not args or not os.path.isfile(args[0]) or (prior and not os.path.isfile(prior)):
        print("usage: findings_check.py <findings.json> [--prior <earlier findings.json>] [--table]")
        return 2
    path = args[0]
    base = os.path.dirname(os.path.abspath(path))
    try:
        doc = json.load(open(path, encoding="utf-8"))
    except ValueError as e:
        print(f"FAIL  not valid JSON: {e}")
        return 1
    fails = []
    check = doc.get("check")
    if check not in CHECKS:
        fails.append(f"check is '{check}', one of: {', '.join(sorted(CHECKS))}")
    if not str(doc.get("app_version", "")).strip():
        fails.append("no app_version: pin the commit or cache id tested")
    if not isinstance(doc.get("not_tested"), list):
        fails.append("no not_tested list: say plainly what was not tested and why (an empty list when everything was)")
    if check == "simulated use":
        if doc.get("seed") in (None, ""):
            fails.append("simulated use with no seed: the surprises are drawn once from a recorded seed")
        if not doc.get("cast"):
            fails.append("simulated use with no cast files")
    for p, k, v in walk_keys(doc):
        if SCORE_KEYS.match(k):
            fails.append(f"{p}: a score or rating; report what was seen instead")
        if isinstance(v, str) and SCORE_TEXT.search(v):
            fails.append(f"{p}: '{SCORE_TEXT.search(v).group(0)}' reads as a score or rating")
    fs = doc.get("findings")
    if not isinstance(fs, list):
        fails.append("no findings list")
        fs = []
    ids, ranks = set(), []
    for n, f in enumerate(fs, 1):
        fid = str(f.get("id", "")).strip()
        tag = fid or f"finding {n}"
        if not fid:
            fails.append(f"finding {n}: no id")
        elif fid in ids:
            fails.append(f"{fid}: id used twice")
        ids.add(fid)
        if not str(f.get("screen", "")).strip():
            fails.append(f"{tag}: no screen")
        if not str(f.get("what", "")).strip():
            fails.append(f"{tag}: no description of what was seen")
        g = f.get("grade")
        if g not in ("A", "B", "C"):
            fails.append(f"{tag}: grade '{g}', use A (seen on screen), B (missing), or C (reasoned)")
        if g == "A":
            pic = f.get("picture")
            if not pic:
                fails.append(f"{tag}: grade A with no picture")
            elif not os.path.isfile(os.path.join(base, pic)):
                fails.append(f"{tag}: picture not on disk ({pic})")
        if "fix_rank" in f:
            r = f["fix_rank"]
            if not isinstance(r, int) or isinstance(r, bool) or r < 1:
                fails.append(f"{tag}: fix_rank '{r}' is not a positive whole number")
            else:
                ranks.append(r)
        bad_needs = set(f.get("needs", [])) - NEEDS
        if bad_needs:
            fails.append(f"{tag}: unknown need {sorted(bad_needs)}, use database or decision")
        if (check == "replay" or prior) and f.get("status") not in STATUS:
            fails.append(f"{tag}: replay status '{f.get('status')}', use closed, still open, or new")
    dup = sorted({r for r in ranks if ranks.count(r) > 1})
    if dup:
        fails.append(f"fix_rank repeats: {dup}")
    if prior:
        old = json.load(open(prior, encoding="utf-8"))
        for f in old.get("findings", []):
            if f.get("id") not in ids:
                fails.append(f"{f.get('id')}: in the earlier findings and missing from the replay")
    if "--table" in sys.argv:
        print(f"{doc.get('app', '')} | {check} | version {doc.get('app_version', '')}")
        for f in sorted((f for f in fs if isinstance(f.get("fix_rank"), int)), key=lambda f: f["fix_rank"]):
            need = f" [{', '.join(f.get('needs', []))}]" if f.get("needs") else ""
            print(f"  {f['fix_rank']}. {f.get('screen')}: {f.get('fix', f.get('what'))}{need} ({f.get('id')}, grade {f.get('grade')})")
        print(f"  Not tested: {'; '.join(doc.get('not_tested') or []) or 'nothing'}")
    print(f"FINDINGS CHECK: {len(fs)} findings")
    for x in fails:
        print(f"  FAIL  {x}")
    print(f"-> {'PASS' if not fails else str(len(fails)) + ' fail'}")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
