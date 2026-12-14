#!/usr/bin/env python3
"""Says whether the live site serves the new build. A merge is not a deploy.

Fetches the live address and its service worker (sw.js, then service-worker.js) with caching turned off and looks
for the marker: the new cache id, a commit hash, or a version string the build writes. Prints LIVE when a fetched
file carries it, NOT LIVE when none does, and NOT RUN when the address cannot be reached.

Usage: python3 live_check.py <address> --expect <marker> [--path <extra path> ...]
Exit 0 = LIVE, 1 = NOT LIVE, 2 = usage, 3 = NOT RUN.
"""
import argparse
import sys
import time
import urllib.error
import urllib.parse
import urllib.request


def fetch(url, timeout=20):
    sep = "&" if "?" in url else "?"
    bust = url if url.startswith("file:") else f"{url}{sep}_lc={int(time.time())}"
    req = urllib.request.Request(bust, headers={"Cache-Control": "no-cache", "Pragma": "no-cache", "User-Agent": "live-check"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", errors="replace")


def main():
    for s in (sys.stdout, sys.stderr):  # Windows consoles default to a code page that cannot print every character
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser()
    ap.add_argument("address")
    ap.add_argument("--expect", required=True)
    ap.add_argument("--path", action="append", default=[])
    a = ap.parse_args()
    base = a.address if a.address.endswith("/") else a.address + "/"
    targets = [a.address] + [urllib.parse.urljoin(base, p) for p in ("sw.js", "service-worker.js", *a.path)]
    reached, found = [], []
    for t in targets:
        try:
            body = fetch(t)
        except (urllib.error.URLError, OSError, ValueError):
            continue
        reached.append(t)
        if a.expect in body:
            found.append(t)
    if not reached:
        print(f"NOT RUN: {a.address} could not be reached. Do not report the change as live.")
        return 3
    if found:
        print(f"LIVE: '{a.expect}' is served at {found[0]}")
        return 0
    print(f"NOT LIVE: '{a.expect}' is not in {', '.join(reached)}. Check the deployment on main; the build may have been refused.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
