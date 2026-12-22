#!/usr/bin/env python3
"""The study app's content gate. Every fact traces to its source, word for word, or the build stops.

Fails on: a quote not found word for word in its captured source, a quote under 12 letters and digits or across a page
break, a card over 330 characters, a key phrase not in its card, a number or claim on a card its quotes do not carry,
a unit with under 3 cards, under 3 choice or fill items, or nothing hands on, a right answer its quote does not carry
or the unit's cards do not teach, a right answer that is the longest option, a right answer always in one slot, match
pairs or order steps not in their quotes or not taught in the unit's cards, a sort drill whose groups have no list card
or that opens a unit, a list, a why line, or a side by side panel that says more than its quotes, a picture with no
file, author, open license, or checked line, a card that names a pictured thing and shows no picture, a source with no rights line or date, a shared app built on a source whose
rights do not allow sharing, a repeated id, and with --prior an id that disappeared or moved (saved keys are permanent).

Usage: python3 digest_check.py <spec.json> --source-dir <topic folder> [--prior <earlier spec.json>] [--shared] [--table]
Exit 0 = 0 problems, 1 = problems, 2 = usage.
"""
import argparse
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import study_lib as L  # noqa: E402


def main():
    for s in (sys.stdout, sys.stderr):  # Windows consoles default to a code page that cannot print every character
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--source-dir", required=True)
    ap.add_argument("--prior")
    ap.add_argument("--shared", action="store_true")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    if not os.path.isfile(a.spec) or not os.path.isdir(a.source_dir) or (a.prior and not os.path.isfile(a.prior)):
        print("usage: digest_check.py <spec.json> --source-dir <topic folder> [--prior <earlier spec>] [--shared] [--table]")
        return 2
    try:
        spec = L.load(a.spec)
        prior = L.load(a.prior) if a.prior else None
    except ValueError as e:
        print(f"FAIL  not valid JSON: {e}")
        return 1
    probs, located = L.check(spec, a.source_dir, prior, True if a.shared else None)
    if a.table:
        print(f"{spec.get('title', '')}: {len(spec.get('units', []))} units")
        for u in spec.get("units", []):
            kinds = {}
            for d in u.get("drills", []):
                kinds[d.get("type")] = kinds.get(d.get("type"), 0) + 1
            print(f"  {u.get('id')} {u.get('title')}: {len(u.get('cards', []))} cards, drills {kinds}")
            for c in u.get("cards", []):
                print(f"     {c.get('id')}: {'; '.join(located.get(c.get('id'), [])) or 'not located'}")
        bare = [f"{c.get('id')} ({it.get('item')})" for _, k, c in L.items(spec) if k == "card" for it in c.get("list") or [] if not it.get("why")]
        if bare:
            print("  list items with no why: " + "; ".join(bare))
        sp = sum(1 for _, k, d in L.items(spec) if k == "drill" and d.get("speed"))
        if sp:
            print(f"  speed items: {sp}")
        asks = [d for _, k, d in L.items(spec) if k == "drill" and d.get("type") in ("choice", "fill") and isinstance(d.get("answer"), int) and 0 <= d["answer"] < len(d.get("options") or [])]
        if asks:
            sizes = [([len(o) for o in d["options"]], d["answer"]) for d in asks]
            short = sum(1 for n, a in sizes if n[a] == min(n) and n.count(n[a]) == 1)
            wrong = sum(len(d["options"]) - 1 for d in asks)
            told = sum(1 for d in asks for i, w in enumerate(d.get("not") or []) if i != d["answer"] and str(w).strip())
            print(f"  wrong choices with a reason: {told} of {wrong}")
            print(f"  right answer is the shortest option in {short} of {len(asks)}" + (" (a player can guess by length, so even them out)" if short * 3 > len(asks) else ""))
        for p in spec.get("pictures") or []:
            print(f"  picture {p.get('id')} {p.get('name')}: " + (f"{p.get('author')}, {p.get('license')}" if p.get("file") else f"No image available, {p.get('none')}"))
        for s in spec.get("sources", []):
            print(f"  source {s.get('key')}: {s.get('title', s.get('file'))}, {s.get('date', 'no date')}, rights: {s.get('rights', 'none')}")
        if spec.get("gaps"):
            print("  gaps: " + "; ".join(spec["gaps"]))
    quotes = sum(len(L.quotes_of(x)) for _, _, x in L.items(spec))
    print(f"DIGEST CHECK: {quotes} quotes, {sum(1 for _ in L.items(spec))} items")
    for p in probs:
        print(f"  FAIL  {p}")
    print(f"-> {len(probs)} problems")
    return 1 if probs else 0


if __name__ == "__main__":
    sys.exit(main())
