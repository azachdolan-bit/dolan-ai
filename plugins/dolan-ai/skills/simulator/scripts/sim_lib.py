#!/usr/bin/env python3
"""Shared code for the simulator scripts: load a screen map, check it, walk its graph, find a browser."""
import json, os, re, shutil
from collections import deque


def find_browser():
    env = os.environ.get("SIMULATOR_BROWSER")
    if env and os.path.exists(env):
        return env
    for n in ("google-chrome", "chrome", "chromium", "chromium-browser", "msedge", "microsoft-edge"):
        p = shutil.which(n)
        if p:
            return p
    for p in (r"C:\Program Files\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
              r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
              r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
              "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
              "/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge"):
        if os.path.exists(p):
            return p
    return None


def load(path):
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def norm(s):
    s = str(s).replace("\u2014", "-").replace("\u2013", "-")
    return re.sub(r"\s+", " ", s).strip().lower()


def in_source(text, src_norm):
    """True when the text occurs in the source as whole words: LOCK is not found inside CLOCK."""
    t = norm(text)
    if not t:
        return False
    pat = (r"(?<![a-z0-9])" if t[0].isalnum() else "") + re.escape(t) + (r"(?![a-z0-9])" if t[-1].isalnum() else "")
    return re.search(pat, src_norm) is not None


def keypad_ids(m):
    return [k.get("id") for row in m.get("keypad", []) for k in row]


def moves(scr):
    """Every way out of a screen: documented keys and documented events, as (name, target)."""
    out = list((scr.get("keys") or {}).items())
    out += [("event:" + e, t) for e, t in (scr.get("events") or {}).items()]
    return out


def reach(edges, start):
    seen, q = {start}, deque([start])
    while q:
        s = q.popleft()
        for t in edges.get(s, ()):
            if t not in seen:
                seen.add(t)
                q.append(t)
    return seen


def press(m, screen, entry, key):
    """The reference engine. Returns (screen, entry, documented)."""
    scr = m["screens"][screen]
    ent = scr.get("entry")
    if ent and key in ent.get("keys", []) and len(entry) < int(ent.get("max", 1)):
        return screen, entry + key, True
    if key.startswith("event:"):
        t = (scr.get("events") or {}).get(key[6:])
    else:
        t = (scr.get("keys") or {}).get(key)
    if t is None:
        return screen, entry, False
    return t, "", True


def check(m, source_text=None):
    """Return (errors, stats). Every error names the screen, key, or path."""
    err = []
    screens = m.get("screens") or {}
    if not isinstance(screens, dict) or not screens:
        return ["no screens"], {}
    start = m.get("start")
    if start not in screens:
        err.append(f"start screen '{start}' is not in the map")
    ids = keypad_ids(m)
    for k in m.get("keypad", []):
        for key in k:
            if not key.get("id") or not str(key.get("label", "")).strip():
                err.append(f"keypad key {key} needs an id and a label")
    dup = {i for i in ids if ids.count(i) > 1}
    if dup:
        err.append(f"keypad ids used twice: {sorted(dup)}")
    n_trans = 0
    for sid, s in screens.items():
        if not s.get("display") or not all(isinstance(x, str) and x.strip() for x in s["display"]):
            err.append(f"screen '{sid}': display needs one or more lines of text")
        if not str(s.get("source", "")).strip():
            err.append(f"screen '{sid}': no source locator (the page, step, or photo it came from)")
        for key, t in (s.get("keys") or {}).items():
            n_trans += 1
            if key not in ids:
                err.append(f"screen '{sid}': key '{key}' is not on the keypad")
            if t not in screens:
                err.append(f"screen '{sid}': key '{key}' leads to '{t}', a screen not in the map")
        for e, t in (s.get("events") or {}).items():
            n_trans += 1
            if t not in screens:
                err.append(f"screen '{sid}': event '{e}' leads to '{t}', a screen not in the map")
        ent = s.get("entry")
        if ent:
            for key in ent.get("keys", []):
                if key not in ids:
                    err.append(f"screen '{sid}': entry key '{key}' is not on the keypad")
            if int(ent.get("max", 0)) < 1:
                err.append(f"screen '{sid}': entry needs a max of 1 or more")
    edges = {sid: [t for _, t in moves(s) if t in screens] for sid, s in screens.items()}
    if start in screens:
        got = reach(edges, start)
        for sid in screens:
            if sid not in got:
                err.append(f"screen '{sid}' is unreachable from '{start}'")
        back = {sid for sid in screens if start in reach(edges, sid)}
        for sid in screens:
            if sid not in back:
                why = "no documented key or event leaves it" if not edges[sid] else "no documented key path leads back"
                err.append(f"screen '{sid}' is a dead end: {why} to '{start}'")
    paths = m.get("paths") or []
    if not paths:
        err.append("no paths: guided mode needs one or more documented tasks")
    for p in paths:
        pid = p.get("id", "?")
        if not p.get("name") or not str(p.get("source", "")).strip():
            err.append(f"path '{pid}': needs a name and a source locator")
        if not p.get("steps"):
            err.append(f"path '{pid}': no steps")
            continue
        if start not in screens:
            continue
        cur, entry = start, ""
        for i, st in enumerate(p["steps"], 1):
            keys = st.get("keys") or []
            if not keys or not str(st.get("say", "")).strip():
                err.append(f"path '{pid}' step {i}: needs keys and the step text (say)")
                break
            ok = True
            for k in keys:
                nxt, entry, documented = press(m, cur, entry, k)
                if not documented:
                    err.append(f"path '{pid}' step {i}: key '{k}' is not documented on screen '{cur}'")
                    ok = False
                    break
                cur = nxt
            if not ok:
                break
            if st.get("expect") != cur:
                err.append(f"path '{pid}' step {i}: lands on '{cur}', the step expected '{st.get('expect')}'")
                break
    if source_text is not None:
        src = norm(source_text)
        for sid, s in screens.items():
            for line in s.get("display", []):
                if not in_source(line, src):
                    err.append(f"screen '{sid}': display line '{line}' is not in the source")
            if (s.get("entry") or {}).get("hint") and not in_source(s["entry"]["hint"], src):
                err.append(f"screen '{sid}': entry hint '{s['entry']['hint']}' is not in the source")
            for e in (s.get("events") or {}):
                if not in_source(e, src):
                    err.append(f"screen '{sid}': event '{e}' is not in the source")
        for row in m.get("keypad", []):
            for key in row:
                lab = str(key.get("label", ""))
                if not in_source(lab, src):
                    err.append(f"keypad label '{lab}' is not in the source")
        for p in paths:
            for i, st in enumerate(p.get("steps") or [], 1):
                if st.get("say") and not in_source(st["say"], src):
                    err.append(f"path '{p.get('id')}' step {i}: step text is not in the source: '{st['say']}'")
    stats = {"screens": len(screens), "transitions": n_trans, "paths": len(paths), "keys": len(ids)}
    return err, stats


def covered(m):
    """Transitions that no guided path uses, as (screen, key)."""
    used = set()
    for p in m.get("paths") or []:
        cur, entry = m["start"], ""
        for st in p.get("steps") or []:
            for k in st.get("keys") or []:
                nxt, entry2, doc = press(m, cur, entry, k)
                if nxt != cur or entry2 == "":
                    used.add((cur, k))
                cur, entry = nxt, entry2
    return [(sid, k) for sid, s in m["screens"].items() for k, _ in moves(s) if (sid, k) not in used]
