#!/usr/bin/env python3
"""The plan gate. Checks a plan file and its data files against references/spec.md: every layer licensed and
credited, the area at most 3 km a side, the imagery on the elevation box, every overlay inside the grid with a basis
(the user's words, a feature in a cited layer, or drawn), a typed USNG reference that lands on its point.

--table prints the layers with their licenses and every overlay with its USNG reference, and each route's length,
climb, steepest grade, and time at the plan's pace, for the user to review.

Usage: python3 plan_check.py <plan.json> [--table]
Exit 0 = passes, 1 = fails (each problem named).
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import map_lib as ML  # noqa: E402


def table(plan, base):
    layers = ML.load_layers(plan, base)
    el = layers["elevation"][1]
    zone, band = el["crs"]["zone"], el["crs"]["band"]
    print("Layers")
    for k, (_, d) in layers.items():
        s = d["source"]
        print(f"  {k}: {s['title']}. {s['publisher']}. {s['license']}. Retrieved {s['retrieved']}")
    print("Overlays")
    for kind in ML.KINDS:
        for o in (plan.get("overlays") or {}).get(kind, []):
            p = o["pts"][0]
            b = o["basis"]
            basis = {"user": f"user: {b.get('given', '')}", "layer": f"{b.get('source')} {b.get('feature')}", "drawn": "drawn by the planner"}.get(b["kind"], b["kind"])
            line = f"  {kind[:-1]} {o['id']}: {o['name']}. {ML.usng_at(p[0], p[1], zone)}. Basis: {basis}"
            if kind == "routes":
                m = ML.route_measures(el, o["pts"])
                mins = m["length"] / 1000 * plan["pace_min_per_km"]
                line += (f". {m['length']:.0f} m (map estimate), climb {m['climb']:.0f} m, descent {m['descent']:.0f} m, "
                         f"steepest about {m['max_grade']:.0f} percent, about {mins:.0f} min at {plan['pace_min_per_km']} min per km")
                steep = [f"{v:.0f} m over {k} percent" for k, v in m["steep"].items() if v > 0]
                if steep:
                    line += ". Steep: " + ", ".join(steep)
            if b["kind"] == "drawn" and b.get("given"):
                line += f" from: {b['given']}"
            if kind == "areas":
                line += f". {ML.area_m2(o['pts']):.0f} square meters"
            print(line)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("plan")
    ap.add_argument("--table", action="store_true")
    a = ap.parse_args()
    try:
        plan = json.load(open(a.plan, encoding="utf-8"))
    except (OSError, ValueError) as ex:
        print(f"FAIL  plan: cannot read it ({ex})")
        return 1
    base = os.path.dirname(os.path.abspath(a.plan))
    errs = ML.check(plan, base)
    for w, m in errs:
        print(f"FAIL  {w}: {m}")
    if errs:
        print(f"{len(errs)} problem(s). Fix them, then run the gate again")
        return 1
    n = sum(len((plan.get("overlays") or {}).get(k, [])) for k in ML.KINDS)
    print(f"PASS  {plan['title']}: {n} overlays, every layer licensed")
    if a.table:
        table(plan, base)
    return 0


if __name__ == "__main__":
    sys.exit(main())
