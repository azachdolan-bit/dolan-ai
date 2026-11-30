#!/usr/bin/env python3
"""Turn a memorize inventory into a flash card spec: one card per whole item, the cue on the front, the answer
verbatim on the back with its locator, a list one member per line. Split items are left out (the whole item carries them).

Usage: python3 from_inventory.py <inventory.json> --out <spec.json> [--size 3x5|4x6|wallet] [--mode sheet|stock]"""
import json, sys


def main():
    a = sys.argv[1:]
    if not a or "--out" not in a:
        sys.exit(__doc__)
    inv = json.load(open(a[0], encoding="utf-8"))
    opt = dict(zip(a[1::2], a[2::2]))
    cards = []
    for it in inv.get("items", []):
        if it.get("parent"):
            continue
        ans = "\n".join(it["answer"]) if isinstance(it["answer"], list) else it["answer"]
        card = {"front": it["cue"], "back": ans, "locator": it.get("locator", "")}
        if it.get("kind") == "distinction":
            card["choice"] = True
        cards.append(card)
    spec = {"title": inv.get("title", "Cards"), "type": "flash", "size": opt.get("--size", "4x6"),
            "mode": opt.get("--mode", "sheet"), "duplex": True, "font_pt": 12, "cards": cards}
    json.dump(spec, open(opt["--out"], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(f"wrote {opt['--out']}: {len(cards)} flash cards")


if __name__ == "__main__":
    main()
