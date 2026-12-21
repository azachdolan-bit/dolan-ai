#!/usr/bin/env python3
"""Sort a folder's files into Red, Yellow, and Green by file name alone, before the folder is connected.

Usage:  python3 folder_scan.py <folder> [--deep]
Opens no file. Reads names and extensions only. --deep walks subfolders (default: top level only).
Exit 0 when nothing is Red, 1 when anything is Red.

Red (stop): classification markings, CUI and its legacy markings, operations and movement plans (OPSEC),
a Marine's records, credentials, account and ID numbers, pay, health, legal, discipline, and anything
marked confidential or under a nondisclosure agreement. Yellow (strip and go): rosters, reviews,
evaluations, fitness reports, counseling, letters about a named person, contact lists, and photos (location
data and what is in frame). Everything else is Green by name, which is not a judgment of the file's
contents. The person reads the Yellow and Green files they will use. The Marine categories follow
references/marine-card.md. Each reason ends with a source ID whose exact words are in references/sources.md.
"""
import os, re, sys

RED = [
    (r"\b(?:top )?secret\b|\bclassified\b|\bsipr|\bjwics\b|\bnoforn\b|\bconfidential//", "classification marking [CLASS-1]"),
    (r"\bcui\b|\bfouo\b|for official use only|privacy sensitive|\bdistro? [b-f]\b|distribution (?:statement )?[b-f]\b", "CUI or limited distribution [CUI-1]"),
    (r"\bconops?\b|\bop ?ords?\b|\boplans?\b|\bfragos?\b|\bwarnos?\b|deployment|movement|itinerar|manifest|\bciil\b|critical information|force protection|\bat ?fp\b|vulnerabilit|\bdrrs\b|readiness|recall roster|alert roster|\bmgrs\b", "OPSEC: plans, movements, readiness [OPSEC-1]"),
    (r"\bedipi\b|dod ?id|\bsrb\b|\bompf\b|master brief sheet|\bmbs\b|\bnjp\b|page 11|\b6105\b|court.?martial|\bupb\b|\bsapr\b|\bfap\b|\beo complaint", "a Marine's record [PII-1]"),
    (r"pass(?:word|wd|code)s?|credential|login|2fa|recovery code|api[ _-]?key|secret key|\.pem$|\.key$|\.kdbx$", "credentials [STD-13]"),
    (r"\bssn\b|social security|passport|driver'?s? licen[cs]e|tax id|\bitin\b|\bein\b|\bw-?2\b|\b1099\b", "ID or tax numbers [PII-1]"),
    (r"bank statement|bank account|routing|account number|credit card", "account numbers [STD-13]"),
    (r"payroll|salary|salaries|compensation|pay ?stub|offer letter", "pay [PII-1]"),
    (r"\bpha\b|limdu|\bmedpros\b|\bmrrs\b|medical|health|diagnos|prescription|therapy|patient|hipaa|insurance claim", "health [PHI-1]"),
    (r"legal|lawsuit|settlement|subpoena|court|disciplin|grievance|investigation|incident report", "legal or discipline [PII-1]"),
    (r"confidential|proprietary|internal only|do not distribute|\bnda\b|non ?disclosure|privileged|restricted", "marked confidential [STD-13]"),
    (r"exam (?:key|answers)|answer key|test bank", "exam material [STD-13]"),
]
YELLOW = [
    (r"fitrep|fitness report|\bmrow\b|counsel|pro ?/? ?con|proficiency and conduct|award (?:draft|recommendation)|summary of action|\bsoa\b", "about a Marine [PII-1]"),
    (r"\.(?:jpe?g|heic|png|mov|mp4)$|\bphotos?\b|\bpics?\b|\bvideo", "photo: location data and what is in frame [OPSEC-3]"),
    (r"roster|directory|contact|phone list|address|attendance|sign ?in sheet|class list|members?\b", "names of people [PII-1]"),
    (r"review|evaluation|appraisal|feedback|performance|reference letter|recommendation|transcript|grades?\b", "about a named person [PII-1]"),
    (r"resume|cv\b|application", "personal history [PII-1]"),
    (r"(?:for|about|re) [A-Z][a-z]+ [A-Z][a-z]+", "names a person [PII-1]"),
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
