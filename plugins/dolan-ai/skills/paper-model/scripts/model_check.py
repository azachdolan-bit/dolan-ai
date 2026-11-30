#!/usr/bin/env python3
"""The paper-model gate. Checks a model spec before anything renders: the fields, the scale against one letter
sheet, the smallest part against the fold minimum, every door and window inside its face, the roof label, and the
folded model closing in three dimensions with the print outside.

Usage: python3 model_check.py <spec.json> [--label] [--json]
Pass --label whenever the build will get --label: the label line takes room at the foot.
Exit 0 = the spec builds. Exit 1 = it does not, with each reason on its own line."""
import json, math, os, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import model_lib as M


def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def check(spec):
    """(fails, info). info carries the scale and sizes when the spec is sound enough to measure."""
    fails, info = [], {}
    if not isinstance(spec, dict):
        return ["the spec must be a JSON object"], info
    for k in ("name", "units", "length", "width", "wall_height", "roof"):
        if k not in spec:
            fails.append(f"missing field: {k}")
    if fails:
        return fails, info
    if not isinstance(spec["name"], str) or not spec["name"].strip():
        fails.append("name must be text")
    lab = spec.get("roof_label")
    if lab is not None and not isinstance(lab, str):
        fails.append("roof_label must be text, or left out")
    for k in ("name", "roof_label"):
        v = spec.get(k)
        if isinstance(v, str) and ("—" in v or "–" in v):
            fails.append(f"{k} carries an em or en dash. Rewrite it without one")
    if not isinstance(spec["units"], str) or spec["units"] not in M.UNIT_MM:
        fails.append(f"units must be one of {', '.join(M.UNIT_MM)}, not {spec['units']}")
    if spec["roof"] not in ("gable", "flat"):
        fails.append(f"roof must be gable or flat, not {spec['roof']}. The method builds box shaped buildings only")
        return fails, info
    nums = ["length", "width", "wall_height"] + (["ridge_height"] if spec["roof"] == "gable" else [])
    for k in nums:
        v = spec.get(k)
        if not _num(v):
            fails.append(f"{k} must be a number" + (" (a gable roof needs ridge_height, measured from the ground)" if k == "ridge_height" else ""))
        elif v <= 0:
            fails.append(f"{k} must be more than zero")
    if not fails and spec["roof"] == "gable" and spec["ridge_height"] <= spec["wall_height"]:
        fails.append("ridge_height must be above wall_height. It is measured from the ground")
    if len(M.roof_label(spec)) > M.LABEL_MAX:
        fails.append(f"roof_label is {len(M.roof_label(spec))} characters, the most is {M.LABEL_MAX}")
    if "seam_letters" in spec and not isinstance(spec["seam_letters"], bool):
        fails.append("seam_letters must be true or false")
    if "label" in spec and not isinstance(spec["label"], bool):
        fails.append("label must be true or false")
    feats = spec.get("features", [])
    if feats is None:
        feats = []
    if not isinstance(feats, list) or not all(isinstance(f, dict) for f in feats):
        fails.append("features must be a list of objects, one per door or window")
    sc = str(spec.get("scale", "fit")).strip()
    if sc.lower() != "fit" and M.parse_scale(sc) is None:
        fails.append(f"scale must be fit or 1:N with N above zero, such as 1:96, not {sc}")
    if fails:
        return fails, info

    best = M.largest_fit(spec)
    d = M.resolve_scale(spec)
    info["largest_fit"] = best
    if d is None:
        fails.append("the building does not fit one letter sheet at any standard scale up to 1:1000")
        return fails, info
    info["scale"] = d
    if not M.fits(spec, d):
        fails.append(f"at 1:{d} the net does not fit one letter sheet inside the printer margin. "
                     f"The largest standard scale that fits is 1:{best}. Use that, or larger paper. The net is never split or shrunk to fit")
        return fails, info
    part, mm = M.min_fold(spec, d)
    if mm < M.MIN_FOLD_MM:
        if d == best:
            fails.append(f"at 1:{d}, the largest scale that fits one letter sheet, the {part} print {mm:.1f} mm, under the "
                         f"{M.MIN_FOLD_MM:.0f} mm minimum to fold and tape. No scale both fits and folds. Offer larger paper")
        else:
            fails.append(f"at 1:{d} the {part} print {mm:.1f} mm, under the {M.MIN_FOLD_MM:.0f} mm minimum to fold and tape. "
                         f"The largest scale that fits is 1:{best}")
    for i, f in enumerate(feats, 1):
        if f.get("face") not in M.FACES:
            fails.append(f"feature {i}: face must be one of {', '.join(M.FACES)}, not {f.get('face')}")
            continue
        if f.get("kind") not in M.KINDS:
            fails.append(f"feature {i}: kind must be door or window, not {f.get('kind')}")
            continue
        try:
            rect = M.feature_rect(f)
        except (KeyError, TypeError, ValueError):
            fails.append(f"feature {i}: needs from_left, width, and height as numbers")
            continue
        if not all(_num(f.get(k, 0)) for k in ("from_left", "width", "height", "sill")):
            fails.append(f"feature {i}: needs from_left, width, and height as numbers")
            continue
        if f["width"] <= 0 or f["height"] <= 0 or f.get("sill", 0) < 0 or f["from_left"] < 0:
            fails.append(f"feature {i}: width and height must be more than zero, from_left and sill zero or more")
            continue
        poly = M.face_poly(spec, f["face"])
        x0f, z0, x1f, z1 = rect[0][0], rect[0][1], rect[2][0], rect[2][1]
        fw = poly[1][0]
        if not all(M.inside(poly, p) for p in rect):
            fails.append(f"feature {i} ({f['kind']} on the {f['face']}) runs outside its face")
        elif x0f <= 0 or x1f >= fw or any(M.on_edge(poly, p) for p in rect[2:]):
            fails.append(f"feature {i} ({f['kind']} on the {f['face']}) touches a corner or the eaves. Keep it clear of every fold and taped edge")
    net = M.build_net(spec, d)
    lab = M.roof_label(spec)
    if lab and M.label_size(net, lab) is None:
        fails.append(f"the roof label {lab} does not fit its roof at 1:{d} clear of the seam letters. Ask the user for a shorter label")
    pw = M.usable(M.placement(spec, d, net)[0])[0] if M.placement(spec, d, net) else 0
    room = pw - 2 * M.MARGIN - 1
    if M.text_mm(M.title_line(spec, d), M.TITLE_MM, M.PLAIN_EM) > room - M.text_mm(M.CAPTION, M.CAPTION_MM, M.PLAIN_EM) - 4:
        fails.append("the name is too long for the sheet's top line beside the scale check. Ask the user for a shorter name")
    for p in M.closure(net):
        fails.append(f"the folded model does not close: {p}")
    for n in M.outward(net):
        fails.append(f"the {n} panel folds with its print inside")
    place = M.placement(spec, d, net)
    x0, y0, x1, y1 = net["bbox"]
    info.update(orientation=place[0], net_mm=(round(x1 - x0, 1), round(y1 - y0, 1)),
                smallest=(part, round(mm, 1)), panels=len(net["panels"]), layout=net["layout"],
                folded=tuple(round(v * M.UNIT_MM[spec["units"]] / d / (10.0 if spec["units"] == "m" else 25.4), 2) for v in
                                (spec["length"], spec["width"], spec.get("ridge_height", spec["wall_height"]))))
    return fails, info


def main():
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    try:
        spec = M.load_spec(a[0])
    except (OSError, ValueError) as e:
        print(f"Does not build: the spec cannot be read ({e})")
        sys.exit(1)
    if "--label" in a and isinstance(spec, dict):
        spec["label"] = True     # the label line takes a band at the foot, as the build will print it
    fails, info = check(spec)
    fu = "cm" if isinstance(spec, dict) and spec.get("units") == "m" else "in"
    if "--json" in a:
        print(json.dumps({"fails": fails, "info": info}, indent=1))
    elif fails:
        print("Does not build:")
        for f in fails:
            print(f"- {f}")
    else:
        print(f"Builds at 1:{info['scale']} on a {info['orientation']} letter sheet. Net {info['net_mm'][0]} by {info['net_mm'][1]} mm, "
              f"{info['panels']} panels in one piece, smallest part ({info['smallest'][0]}) {info['smallest'][1]} mm. "
              f"The folded model closes with the print outside. "
              f"Folded: {info['folded'][0]} {fu} long, {info['folded'][1]} {fu} deep, {info['folded'][2]} {fu} tall.")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
