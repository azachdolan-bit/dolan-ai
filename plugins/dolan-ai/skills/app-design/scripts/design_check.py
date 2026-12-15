#!/usr/bin/env python3
"""Static design gate for an app's screens, run on the files a change touched (or the whole app).

Fails on: text set under 13px (outside a chart), an emoji or an exclamation mark in text the user reads, a color
hard coded outside the theme block, a font named outside a variable, a font or style loaded from the network, no
dark theme anywhere in the app's styles, and for a tool app (--kind tool) a badge, streak, confetti, medal, or
achievement in the interface. A line marked with the comment `design-ok: <reason>` is skipped and listed.

Usage: python3 design_check.py <file or folder> [...] [--kind tool|study] [--json]
Exit 0 = pass, 1 = a failure, 2 = usage.
"""
import json
import os
import re
import sys

SKIP_DIRS = {".git", "node_modules", ".next", ".vercel", "dist", "build", "out", "coverage", "source", "tests", "__tests__", "e2e", "_archive"}
CSS_EXT = {".css", ".scss"}
UI_EXT = {".html", ".htm", ".js", ".mjs", ".jsx", ".ts", ".tsx", ".vue", ".svelte"}
EMOJI = re.compile("[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF\U0001F900-\U0001F9FF⭐⬆↔-↪⌚⏩-⏺️]")
COLOR = re.compile(r"#[0-9a-fA-F]{3,8}\b|\b(?:rgb|rgba|hsl|hsla|oklch|lab)\(")
PX = re.compile(r"font-size\s*:\s*(\d+(?:\.\d+)?)(px|rem|em)\b")
TW_SMALL = re.compile(r"\btext-(?:\[(?:\d+(?:\.\d+)?)px\]|xs)\b")
TW_ARB_COLOR = re.compile(r"\b(?:bg|text|border|from|to|via|fill|stroke)-\[#[0-9a-fA-F]{3,8}\]")
NET = re.compile(r"fonts\.googleapis\.com|fonts\.gstatic\.com|use\.typekit\.net|@import\s+url\(\s*['\"]?https?:")
DARK = re.compile(r"prefers-color-scheme\s*:\s*dark|light-dark\(|\[data-theme=[\"']?dark|\.dark\b|darkMode")
REWARD = re.compile(r"\b(badge|badges|streak|streaks|confetti|medal|medals|achievement|achievements|trophy|leaderboard)\b", re.I)
UI_STRING = re.compile(r"(?<![\w$])([\"'`])((?:(?!\1)[^\n\\]|\\.){0,200}?[A-Za-z][^\"'`\n]*?!)\1")
JSX_TEXT = re.compile(r">([^<>{}\n]*[A-Za-z][^<>{}\n]*!)\s*<")
OK_MARK = re.compile(r"design-ok:\s*(.+?)\s*(?:\*/|-->|$)")


def files_of(paths):
    for p in paths:
        if os.path.isfile(p):
            yield p
            continue
        for d, dirs, fs in os.walk(p):
            dirs[:] = [x for x in dirs if x not in SKIP_DIRS and not x.startswith(".")]
            for f in fs:
                yield os.path.join(d, f)


def strip_theme_blocks(css):
    """Blank out :root, [data-theme], .dark, .light, prefers-color-scheme, and @font-face blocks, keeping line numbers."""
    css = re.sub(r"@font-face\s*\{[^}]*\}", lambda m: re.sub(r"[^\n]", " ", m.group(0)), css)
    out = list(css)
    for m in re.finditer(r"(?:@media[^{]*prefers-color-scheme[^{]*\{|(?:^|[},;]\s*)(?::root|html|\[data-theme[^\]]*\]|\.dark|\.light|\.theme-[\w-]+)[^{,]*\{)", css, re.M):
        start, depth, i = m.end(), 1, m.end()
        while i < len(css) and depth:
            depth += {"{": 1, "}": -1}.get(css[i], 0)
            i += 1
        for k in range(start, i):
            if out[k] != "\n":
                out[k] = " "
    return "".join(out)


def main():
    for s in (sys.stdout, sys.stderr):  # Windows consoles default to a code page that cannot print every character
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    kind = "study"
    if "--kind" in sys.argv:
        i = sys.argv.index("--kind")
        kind = sys.argv[i + 1] if i + 1 < len(sys.argv) else ""
        args = [a for a in args if a != kind]
    if not args or kind not in ("tool", "study") or not all(os.path.exists(a) for a in args):
        print("usage: design_check.py <file or folder> [...] [--kind tool|study] [--json]")
        return 2
    fails, skipped, styles_seen, dark_seen = [], [], 0, False
    base = os.path.commonpath([os.path.abspath(a) if os.path.isdir(a) else os.path.dirname(os.path.abspath(a)) for a in args])
    for p in files_of(args):
        ext = os.path.splitext(p)[1].lower()
        if ext not in CSS_EXT | UI_EXT:
            continue
        rel = os.path.relpath(p, base).replace(os.sep, "/")
        text = open(p, encoding="utf-8", errors="replace").read()
        lines = text.splitlines()

        def flag(n, what):
            ln = lines[n - 1] if 0 < n <= len(lines) else ""
            mk = OK_MARK.search(ln)
            if mk:
                skipped.append(f"{rel}:{n}: {what} (design-ok: {mk.group(1)})")
            else:
                fails.append(f"{rel}:{n}: {what}")

        if DARK.search(text):
            dark_seen = True
        css_parts = []
        if ext in CSS_EXT:
            css_parts.append((0, text))
            styles_seen += 1
        else:
            for m in re.finditer(r"<style[^>]*>(.*?)</style>", text, re.S | re.I):
                css_parts.append((text[:m.start(1)].count("\n"), m.group(1)))
                styles_seen += 1
        for off, css in css_parts:
            body = strip_theme_blocks(css)
            for i, ln in enumerate(body.splitlines(), 1):
                n = off + i
                for m in PX.finditer(ln):
                    v = float(m.group(1)) * (16 if m.group(2) != "px" else 1)
                    if v < 13 and "chart" not in ln.lower():
                        flag(n, f"text set at {m.group(0).split(':')[1].strip()} (under 13px)")
                if COLOR.search(ln) and not re.search(r"^\s*--", ln):
                    flag(n, f"color hard coded outside the theme block ({COLOR.search(ln).group(0)})")
                fm = re.search(r"font-family\s*:\s*([^;}]+)", ln)
                if fm and "var(" not in fm.group(1) and fm.group(1).strip() not in ("inherit", "initial", "unset"):
                    flag(n, f"font named outside a variable ({fm.group(1).strip()[:40]})")
        for i, ln in enumerate(lines, 1):
            if NET.search(ln):
                flag(i, "font or style loaded from the network; bundle it so the app works offline")
            if ext in UI_EXT:
                code = re.sub(r"//.*$", "", ln) if ext != ".html" else ln
                if EMOJI.search(code):
                    flag(i, f"emoji in the interface ({EMOJI.search(code).group(0)})")
                for m in list(UI_STRING.finditer(code)) + list(JSX_TEXT.finditer(code)):
                    s = m.group(2) if m.re is UI_STRING else m.group(1)
                    if re.search(r"[A-Za-z]{2,}[^!]*!\s*$", s) and " " in s.strip():
                        flag(i, f"exclamation mark in text the user reads ('{s.strip()[:50]}')")
                        break
                for m in TW_SMALL.finditer(code):
                    flag(i, f"text set at {m.group(0)} (under 13px)")
                for m in TW_ARB_COLOR.finditer(code):
                    flag(i, f"color hard coded outside the theme ({m.group(0)})")
                if ext != ".html" and re.search(r"style\s*=\s*\{\{[^}]*#[0-9a-fA-F]{3,8}", code):
                    flag(i, "color hard coded in an inline style")
                if kind == "tool":
                    for m in REWARD.finditer(code):
                        if not re.search(r"\b(import|require)\b", code):
                            flag(i, f"'{m.group(1)}' in a tool app (no badges, streaks, or praise)")
                            break
    if styles_seen and not dark_seen:
        fails.append("no dark theme: no prefers-color-scheme, light-dark(), or dark theme block in the app's styles")
    if "--json" in sys.argv:
        print(json.dumps({"fail": fails, "skipped": skipped}, indent=1))
    else:
        print(f"DESIGN CHECK ({kind} app)")
        for f in fails:
            print(f"  FAIL  {f}")
        for s in skipped:
            print(f"  SKIP  {s}")
        print(f"-> {len(fails)} fail, {len(skipped)} skipped by design-ok")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
