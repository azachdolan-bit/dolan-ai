#!/usr/bin/env python3
"""Builds one offline HTML trainer game from a spec that passes the decision gate, using engine.html.

Usage: python3 build_game.py <spec.json> --out <folder> [--source-dir <folder>] [--label]
Writes "<title>.html" in the out folder. Refuses a spec that fails the gate. Exit 0 built, 1 refused."""
import argparse, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import game_lib as L

LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("spec")
    ap.add_argument("--out", required=True)
    ap.add_argument("--source-dir")
    ap.add_argument("--label", action="store_true", help="put the assisted work label in the page footer")
    a = ap.parse_args()
    try:
        spec = L.load(a.spec)
    except (OSError, ValueError) as e:
        print(f"REFUSED  cannot read the spec: {e}")
        return 1
    err, _ = L.check(spec, a.source_dir or os.path.dirname(os.path.abspath(a.spec)))
    if err:
        for e in err:
            print(f"FAIL  {e}")
        print("REFUSED  the spec fails the decision gate. Run game_check.py and fix the spec first.")
        return 1
    eng = open(os.path.join(HERE, "engine.html"), encoding="utf-8").read()
    data = json.dumps(spec, ensure_ascii=False).replace("</", "<\\/").replace("<!--", "<\\!--")
    invented = any(s.get("invented") for s in spec["sources"])
    page = (eng.replace("__TITLE__", html.escape(spec["title"]))
               .replace("__INVENTED__", '<div class="invented">Invented example: this procedure is made up for practice.</div>' if invented else "")
               .replace("__LABEL__", f'<p class="label">{LABEL}</p>' if a.label else "")
               .replace("__SPEC__", data))
    name = re.sub(r'[\\/:*?"<>|]+', "", spec["title"]).strip() + ".html"
    os.makedirs(a.out, exist_ok=True)
    path = os.path.join(a.out, name)
    with open(path, "w", encoding="utf-8") as f:
        f.write(page)
    print(f"BUILT  {path} ({len(spec['steps'])} decisions, {len(page.encode('utf-8')) // 1024} KB, opens offline)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
