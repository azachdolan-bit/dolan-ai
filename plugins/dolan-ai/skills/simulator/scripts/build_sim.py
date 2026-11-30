#!/usr/bin/env python3
"""Build one offline HTML simulator from a screen map that passes the gate.

Usage: python3 build_sim.py <screen-map.json> --out <folder> [--source <manual or transcription>] [--label] [--keep-dashes]
Writes "<device> - simulator.html". Refuses a map that fails map_check. Exit 0 built, 1 refused."""
import argparse, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import sim_lib as L

LABEL_LINE = "Drafted with AI assistance (Dolan AI). The author owns the words."


def safe_name(s):
    s = re.sub(r'[<>:"/\\|?*]+', " ", s)
    return re.sub(r"\s+", " ", s).strip() or "device"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("map")
    ap.add_argument("--out", required=True)
    ap.add_argument("--source")
    ap.add_argument("--label", action="store_true")
    ap.add_argument("--keep-dashes", action="store_true", help="the user's override says device text is quoted verbatim, dashes included")
    a = ap.parse_args()
    m = L.load(a.map)
    src = open(a.source, encoding="utf-8").read() if a.source else None
    err, st = L.check(m, src)
    if err:
        for e in err:
            print(f"FAIL  {e}")
        print("-> not built. Fix the map with the user first. Never invent a screen or key.")
        return 1
    dev = m.get("device", "Device")
    title = f"{dev} simulator"
    footer = html.escape(f"Built from your screen map ({m.get('source', 'your source')}).")
    if a.label:
        footer += "<br>" + html.escape(LABEL_LINE)
    tpl = open(os.path.join(HERE, "engine.html"), encoding="utf-8").read()
    data = json.dumps(m, ensure_ascii=False).replace("</", "<\\/")
    page = tpl.replace("{{TITLE}}", html.escape(title)).replace("{{FOOTER}}", footer).replace("{{MAP}}", data)
    if ("\u2014" in page or "\u2013" in page) and not a.keep_dashes:
        print("FAIL  the map quotes an em or en dash from the device. Ask the user: keep it verbatim (record it in "
              "Overrides/simulator.md, then build with --keep-dashes) or write it as a hyphen in the map. The source check treats them alike.")
        return 1
    os.makedirs(a.out, exist_ok=True)
    out = os.path.join(a.out, f"{safe_name(dev)} - simulator.html")
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print(f"Built {out}: {st['screens']} screens, {st['transitions']} transitions, {st['paths']} guided tasks")
    print("Next: python3 autopilot.py on this file with --map, before it is saved")
    return 0


if __name__ == "__main__":
    sys.exit(main())
