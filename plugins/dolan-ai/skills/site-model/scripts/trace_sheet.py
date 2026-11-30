#!/usr/bin/env python3
"""Makes a tracing sheet: the orthophoto (or a crop of it) enlarged with a labeled pixel grid, as a PNG to read
corner coordinates from. With --site, the footprints already traced are drawn on it, numbered, for a second look.

Usage: python3 trace_sheet.py <ortho.png> --out <sheet.png> [--crop x0,y0,x1,y1] [--scale 3] [--grid 10] [--site <site.json>]
Coordinates on the sheet are the orthophoto's own pixels, so they go straight into footprint.px.
Exit 0 = written, 1 = failed, 3 = no browser found.
The browser runs with its own temporary profile and is ended only through its own process handle.
"""
import argparse
import base64
import json
import os
import pathlib
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import page_check  # noqa: E402
import site_check  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("ortho")
    ap.add_argument("--out", required=True)
    ap.add_argument("--crop")
    ap.add_argument("--scale", type=float, default=3)
    ap.add_argument("--grid", type=int, default=10)
    ap.add_argument("--site")
    a = ap.parse_args()
    size = site_check.png_size(a.ortho)
    if not size:
        print("FAIL  the orthophoto is not a PNG")
        return 1
    W, H = size
    x0, y0, x1, y1 = (0, 0, W, H)
    if a.crop:
        try:
            x0, y0, x1, y1 = (int(v) for v in a.crop.split(","))
        except ValueError:
            print("FAIL  --crop is x0,y0,x1,y1 in orthophoto pixels")
            return 1
        x0, y0, x1, y1 = max(0, x0), max(0, y0), min(W, x1), min(H, y1)
        if x0 >= x1 or y0 >= y1:
            print("FAIL  the crop is empty")
            return 1
    k = a.scale
    cw, ch = round((x1 - x0) * k), round((y1 - y0) * k)
    if cw * ch > 4_000_000:
        k = (4_000_000 / ((x1 - x0) * (y1 - y0))) ** 0.5
        cw, ch = round((x1 - x0) * k), round((y1 - y0) * k)
        print(f"NOTE  scale lowered to {k:.2f}x to keep the sheet under 4 megapixels. Crop for a closer look")
    polys = []
    if a.site:
        d = json.load(open(a.site, encoding="utf-8"))
        polys = [(b["id"], b["footprint"]["px"]) for b in d.get("buildings", []) if "px" in b.get("footprint", {})]
    src = "data:image/png;base64," + base64.b64encode(open(a.ortho, "rb").read()).decode("ascii")
    pad = 34
    page = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><style>body{{margin:0;background:#fff;overflow:hidden}}canvas{{display:block}}</style></head><body>
<canvas id="c" width="{cw + pad}" height="{ch + pad}"></canvas><script>
var g=document.getElementById("c").getContext("2d"),im=new Image(),P={json.dumps(polys)};
im.onload=function(){{g.imageSmoothingEnabled=false;g.drawImage(im,{x0},{y0},{x1 - x0},{y1 - y0},{pad},{pad},{cw},{ch});
g.font="11px sans-serif";g.fillStyle="#000";
for(var x=Math.ceil({x0}/{a.grid})*{a.grid};x<={x1};x+={a.grid}){{var X={pad}+(x-{x0})*{k};var major=x%({a.grid}*5)===0;g.strokeStyle=major?"rgba(255,255,0,.9)":"rgba(255,255,255,.45)";g.lineWidth=major?1.5:0.7;g.beginPath();g.moveTo(X,{pad});g.lineTo(X,{pad + ch});g.stroke();if(major){{g.save();g.translate(X+3,2);g.rotate(Math.PI/2);g.fillText(String(x),0,0);g.restore()}}}}
for(var y=Math.ceil({y0}/{a.grid})*{a.grid};y<={y1};y+={a.grid}){{var Y={pad}+(y-{y0})*{k};var major=y%({a.grid}*5)===0;g.strokeStyle=major?"rgba(255,255,0,.9)":"rgba(255,255,255,.45)";g.lineWidth=major?1.5:0.7;g.beginPath();g.moveTo({pad},Y);g.lineTo({pad + cw},Y);g.stroke();if(major)g.fillText(String(y),2,Y+4)}}
P.forEach(function(b){{var p=b[1];g.beginPath();p.forEach(function(q,i){{var X={pad}+(q[0]-{x0})*{k},Y={pad}+(q[1]-{y0})*{k};if(i)g.lineTo(X,Y);else g.moveTo(X,Y)}});g.closePath();g.strokeStyle="#ff2d2d";g.lineWidth=2;g.stroke();
 var cx=0,cy=0;p.forEach(function(q){{cx+=q[0];cy+=q[1]}});cx={pad}+(cx/p.length-{x0})*{k};cy={pad}+(cy/p.length-{y0})*{k};g.font="bold 13px sans-serif";g.lineWidth=3;g.strokeStyle="#000";g.strokeText(b[0],cx,cy);g.fillStyle="#fff";g.fillText(b[0],cx,cy)}});
document.title="done"}};im.src="{src}";</script></body></html>"""
    browser = page_check.find_browser()
    if not browser:
        print("NOT MADE  no Chrome or Edge found. Read coordinates from the orthophoto itself")
        return 3
    prof = tempfile.mkdtemp(prefix="sm_sheet_")
    try:
        hp = os.path.join(prof, "sheet.html")
        open(hp, "w", encoding="utf-8").write(page)
        out = os.path.abspath(a.out)
        if os.path.exists(out):
            os.remove(out)
        page_check.headless(browser, pathlib.Path(hp).as_uri(), prof, f"{cw + pad},{ch + pad}", extra=(f"--screenshot={out}",))
    finally:
        shutil.rmtree(prof, ignore_errors=True)
    if not os.path.exists(out):
        print("FAIL  the sheet was not written")
        return 1
    print(f"Wrote {out}: pixels {x0} to {x1} across, {y0} to {y1} down, grid every {a.grid} px (labeled every {a.grid * 5}), {k}x")
    return 0


if __name__ == "__main__":
    sys.exit(main())
