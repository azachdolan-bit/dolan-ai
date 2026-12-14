#!/usr/bin/env python3
"""The app repository's own gate, run before every pull request.

Fails on: no rules file (CLAUDE.md) or one without Stack, Never, and Before saying done; a secret in a variable the
browser can read or in a committed file; a committed .env file with values; a web manifest missing a field the install
criteria name; an installable plain app with no manifest or no service worker; a service worker whose cache name
carries no version; build sources (source/) shipped in the deploy; no tests.

Usage: python3 repo_check.py <repo> [--json]      Exit 0 = pass, 1 = a failure, 2 = not a folder.
"""
import json
import os
import re
import sys

SKIP_DIRS = {".git", "node_modules", ".next", ".vercel", "dist", "build", "out", ".turbo", "coverage", "_archive"}
TEXT_EXT = {".js", ".mjs", ".cjs", ".ts", ".tsx", ".jsx", ".json", ".html", ".css", ".md", ".env", ".toml", ".yml", ".yaml", ".py", ".sh", ".txt", ""}
PUBLIC_SECRET = re.compile(r"\b(?:NEXT_PUBLIC|VITE|EXPO_PUBLIC|REACT_APP|PUBLIC)_[A-Z0-9_]*(?:SECRET|SERVICE_ROLE|PRIVATE|PASSWORD|TOKEN|API_KEY)[A-Z0-9_]*\b")
KEY_SHAPES = [
    ("a private key block", re.compile(r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----")),
    ("a live payment secret key", re.compile(r"\bsk_live_[A-Za-z0-9]{16,}")),
    ("an API secret key", re.compile(r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{24,}")),
    ("a GitHub token", re.compile(r"\bgh[pousr]_[A-Za-z0-9]{30,}")),
    ("a cloud access key id", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("a service role key assigned in code", re.compile(r"service_role[\"']?\s*[:=]\s*[\"']eyJ[A-Za-z0-9_-]{20,}")),
]
DISPLAY_OK = {"fullscreen", "standalone", "minimal-ui", "window-controls-overlay"}
CACHE_VERSIONED = re.compile(r"(?i)\b(?:const|let|var)\s+\w*cache\w*\s*=\s*[\"'`][^\"'`]*(?:\d|\$\{)[^\"'`]*[\"'`]")


def walk(root):
    for d, dirs, files in os.walk(root):
        dirs[:] = [x for x in dirs if x not in SKIP_DIRS]
        for f in files:
            yield os.path.join(d, f)


def read(p):
    try:
        with open(p, encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def main():
    for s in (sys.stdout, sys.stderr):  # Windows consoles default to a code page that cannot print every character
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    as_json = "--json" in sys.argv
    if not args or not os.path.isdir(args[0]):
        print("usage: repo_check.py <repo> [--json]")
        return 2
    root = os.path.abspath(args[0])
    fails, passes = [], []

    def ok(cond, label, why):
        (passes if cond else fails).append(label if cond else f"{label}: {why}")

    rel = lambda p: os.path.relpath(p, root).replace(os.sep, "/")
    files = list(walk(root))

    # 1. The app's rules file
    rules = read(os.path.join(root, "CLAUDE.md"))
    ok(bool(rules), "rules file", "no CLAUDE.md at the repository root (references/setups.md has the sections)")
    if rules:
        for sec in ("Stack", "Never", "Before saying done"):
            ok(re.search(r"^#{2,3}\s*" + re.escape(sec) + r"\b", rules, re.M | re.I), f"rules file has {sec}", f"CLAUDE.md has no '## {sec}' section")

    # 2. Secrets
    for p in files:
        name = os.path.basename(p)
        ext = os.path.splitext(name)[1].lower()
        if name.startswith(".env"):
            if name.endswith((".example", ".sample", ".template")):
                continue
            vals = [ln for ln in read(p).splitlines() if re.match(r"^\s*[A-Z0-9_]+\s*=\s*\S", ln)]
            ok(not vals, f"no committed env file ({rel(p)})", f"{rel(p)} holds {len(vals)} value(s); keep it out of the repository and list it in .gitignore")
            continue
        if ext not in TEXT_EXT or os.path.getsize(p) > 2_000_000:
            continue
        text = read(p)
        for m in PUBLIC_SECRET.finditer(text):
            ok(False, "no secret in a browser variable", f"{rel(p)} uses {m.group(0)}, which the browser can read")
        for what, rx in KEY_SHAPES:
            if rx.search(text):
                ok(False, "no secret in a committed file", f"{rel(p)} carries {what}")

    # 3. Install and offline
    manifests = [p for p in files if os.path.basename(p) in ("manifest.webmanifest", "manifest.json", "site.webmanifest")
                 and "/source/" not in "/" + rel(p) + "/"]
    gen_manifest = [p for p in files if re.search(r"(^|/)app/manifest\.(ts|js)$", rel(p))]
    plain = os.path.isfile(os.path.join(root, "index.html"))
    if manifests:
        try:
            m = json.loads(read(manifests[0]))
        except ValueError:
            m = None
            ok(False, "manifest parses", f"{rel(manifests[0])} is not valid JSON")
        if m is not None:
            sizes = " ".join(str(i.get("sizes", "")) for i in m.get("icons", []) if isinstance(i, dict))
            ok(m.get("name") or m.get("short_name"), "manifest has a name", "add name or short_name")
            ok("192x192" in sizes and "512x512" in sizes, "manifest has 192 and 512 icons", f"icon sizes are '{sizes.strip() or 'none'}'")
            ok(bool(m.get("start_url")), "manifest has start_url", "add start_url")
            ok(m.get("display") in DISPLAY_OK, "manifest display", f"display is '{m.get('display')}', use standalone")
            ok(m.get("prefer_related_applications") in (None, False), "manifest does not prefer a store app", "remove prefer_related_applications")
    elif gen_manifest:
        passes.append("manifest generated by the framework (fields not read)")
    else:
        ok(not plain, "manifest", "an installable app needs manifest.webmanifest")
    sws = [p for p in files if os.path.basename(p) in ("sw.js", "service-worker.js") and "/source/" not in "/" + rel(p) + "/"]
    if plain:
        ok(bool(sws), "service worker", "an installable plain app needs sw.js for offline use")
    for p in sws:
        ok(bool(CACHE_VERSIONED.search(read(p))), f"versioned cache name ({rel(p)})", "set a cache name that carries the version or commit, and change it on every release")

    # 4. Build sources stay out of the deploy
    if os.path.isdir(os.path.join(root, "source")) and plain:
        ign = read(os.path.join(root, ".vercelignore"))
        ok(re.search(r"^/?source/?\s*$", ign, re.M), "source/ kept out of the deploy", "list source/ in .vercelignore")

    # 5. Tests
    tests = [p for p in files if re.search(r"(^|/)(tests?|__tests__|e2e)/", rel(p)) or re.search(r"\.(test|spec)\.[cm]?[jt]sx?$", p)]
    ok(bool(tests), "tests exist", "no tests found (a tests folder or *.test.* or *.spec.* files)")

    if as_json:
        print(json.dumps({"pass": passes, "fail": fails}, indent=1))
    else:
        print(f"REPO CHECK: {root}")
        for f in fails:
            print(f"  FAIL  {f}")
        print(f"-> {len(passes)} pass, {len(fails)} fail")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
