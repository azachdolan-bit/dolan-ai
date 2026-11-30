#!/usr/bin/env python3
"""The decision gate for a trainer game spec. Every decision must trace to a verbatim line in a captured source,
in the source's order, with the rule and the correct option carrying only what the quote carries.

Usage: python3 game_check.py <spec.json> [--source-dir <folder with the captured sources>] [--table]
--source-dir defaults to the spec's own folder. --table prints the decision list for the user to review.
Exit 0 pass, 1 fail, 2 the spec cannot be read."""
import argparse, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_lib as L


def table(spec):
    st = L.stages(len(spec["steps"]))
    print(f"{spec['title']}: {spec['procedure']}")
    print(f"{len(spec['steps'])} decisions. Coached stages: {st.count('worked')} worked, {st.count('hint')} hint, {st.count('alone')} alone")
    for n, (s, g) in enumerate(zip(spec["steps"], st), 1):
        print(f"\n{n}. [{s['id']}] {s['section']} ({g})")
        print(f"   Situation: {s['situation']}")
        print(f"   Question: {s['question']}")
        for k, o in enumerate(s["options"]):
            print(f"   {'*' if k == s['answer'] else ' '} {k + 1}. {o}")
        print(f"   Rule: {s['rule']}")
        print(f"   Source: {s['source']}, {s['locator']}: \"{s['evidence']}\"")
    sc = spec["scoring"]
    print(f"\nScoring: {sc['correct']} a correct answer, {sc['wrong']} a wrong one, 0 a decision the clock ran out on.")
    print(f"Clock {sc['time_limit']} seconds standard. Time bonus: {sc['time_bonus']} points a second left when every decision is answered in time, times the share answered right.")
    print(f"Best possible score (every decision right at 1 second a decision): {L.best(spec)}. Levels: " + ", ".join(f"{n} from {p}" for p, n in sc["levels"]))
    if spec.get("notes"):
        print("\nNotes on the sources (shown on the page):")
        for g in spec["notes"]:
            print(f" - {g}")
    if spec.get("gaps"):
        print("\nGaps (the source does not carry these, so the game leaves them out, shown on the page):")
        for g in spec["gaps"]:
            print(f" - {g}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--source-dir")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    try:
        spec = L.load(a.spec)
    except (OSError, ValueError) as e:
        print(f"FAIL  cannot read the spec: {e}")
        return 2
    folder = a.source_dir or os.path.dirname(os.path.abspath(a.spec))
    err, _ = L.check(spec, folder)
    if err:
        for e in err:
            print(f"FAIL  {e}")
        print(f"-> {len(err)} problem(s). Fix the spec against the source. Never edit the source or this checker.")
        return 1
    print(f"PASS  {len(spec['steps'])} decisions, each traced to a verbatim line in the source, in the source's order")
    if a.table:
        print()
        table(spec)
    return 0


if __name__ == "__main__":
    sys.exit(main())
