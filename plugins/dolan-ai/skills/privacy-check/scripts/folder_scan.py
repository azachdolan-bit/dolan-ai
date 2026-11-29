#!/usr/bin/env python3
"""Sort a folder's files into Red, Yellow, and Green by file name alone, before the folder is connected.

Usage:  python3 folder_scan.py <folder> [--deep]
Opens no file. Reads names and extensions only. --deep walks subfolders (default: top level only).
Exit 0 when nothing is Red, 1 when anything is Red.

Red (stop): credentials, account and ID numbers, pay, health, legal, discipline, and anything marked
confidential or under a nondisclosure agreement. Yellow (strip and go): rosters, reviews, evaluations,
letters about a named person, contact lists. Everything else is Green by name, which is not a judgment of
the file's contents. The person reads the Yellow and Green files they will use.
"""
import os, re, sys

RED = [
    (r"pass(?:word|wd|code)s?|credential|login|2fa|recovery code|api[ _-]?key|secret key|\.pem$|\.key$|\.kdbx$", "credentials"),
    (r"\bssn\b|social security|passport|driver'?s? licen[cs]e|tax id|\bitin\b|\bein\b|\bw-?2\b|\b1099\b", "ID or tax numbers"),
    (r"bank statement|bank account|routing|account number|credit card", "account numbers"),
    (r"payroll|salary|salaries|compensation|pay ?stub|offer letter", "pay"),
    (r"medical|health|diagnos|prescription|therapy|patient|hipaa|insurance claim", "health"),
    (r"legal|lawsuit|settlement|subpoena|court|disciplin|grievance|investigation|incident report", "legal or discipline"),
    (r"confidential|proprietary|internal only|do not distribute|\bnda\b|non ?disclosure|privileged|restricted", "marked confidential"),
    (r"exam (?:key|answers)|answer key|test bank", "exam material"),
]
YELLOW = [
    (r"roster|directory|contact|phone list|address|attendance|sign ?in sheet|class list|members?\b", "names of people"),
    (r"review|evaluation|appraisal|feedback|performance|reference letter|recommendation|transcript|grades?\b", "about a named person"),
    (r"resume|cv\b|application", "personal history"),
    (r"(?:for|about|re) [A-Z][a-z]+ [A-Z][a-z]+", "names a person"),
]


def classify(name):
    low = name.lower()
    for pat, why in RED:
        if re.search(pat, low):
            return "Red", why
    for pat, why in YELLOW:
        if re.search(pat, name if pat.startswith("(?:for") else low):
            return "Yellow", why
    return "Green", ""


def main():
    if len(sys.argv) < 2 or not os.path.isdir(sys.argv[1]):
        sys.exit(__doc__)
    root, deep = sys.argv[1], "--deep" in sys.argv
    out = {"Red": [], "Yellow": [], "Green": []}
    for dp, dn, fn in os.walk(root):
        dn[:] = [d for d in dn if not d.startswith(".")] if deep else []
        for f in sorted(fn):
            if f.startswith("."):
                continue
            tier, why = classify(f)
            out[tier].append((os.path.relpath(os.path.join(dp, f), root), why))
    n = sum(len(v) for v in out.values())
    print(f"FOLDER SCAN: {root}, {n} files by name, opened 0 files")
    for tier, head in (("Red", "remove before connecting"), ("Yellow", "strip before use"), ("Green", "fine by name")):
        print(f"\n## {tier} ({head})")
        for rel, why in out[tier]:
            print(f"- {rel}" + (f": {why}" if why else ""))
        if not out[tier]:
            print("- none")
    return 1 if out["Red"] else 0


if __name__ == "__main__":
    sys.exit(main())
