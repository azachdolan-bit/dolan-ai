"""Shared checks for the add-exemplar scrub. Kept in this skill's folder so the skill stays self contained."""
import re

# Content about a person that never belongs in a stored pattern, even when the original carried it.
BLOCKED = {
    "ID number": r"\b\d{3}-\d{2}-\d{4}\b",
    "health": r"\b(?:injur\w*|counsel(?:ing|ling|or|ors|ed)|treatment\w*|diagnos\w*|surgery|surgeries|pregnan\w*|mental health|therap(?:y|ist)\w*|medication\w*|illness|disabilit\w*|hospitali[sz]ed|sick leave|medical (?:leave|condition|history|record)s?)\b",
    "legal or disciplinary": r"\b(?:disciplinary|probation|suspended from|fired for|terminated for|arrest\w*|police report|lawsuit|criminal|misconduct|harass\w*|under investigation|investigated for|grievance|written up)\b",
    "family or personal": r"\b(?:divorce\w*|custody|spouse|wife|husband|girlfriend|boyfriend|marital|family (?:problem|situation|issue|emergency)s?|personal (?:problem|situation|issue)s?|hardship|single parent)\b",
    "money trouble": r"\b(?:debt|bankrupt\w*|garnish\w*|credit score|pay band|financial (?:trouble|problem|hardship)s?)\b",
    "substance": r"\b(?:alcohol\w*|DUI|DWI|drunk driving|substance abuse|drug test\w*|rehab)\b",
}


def blocked_hits(text, allow=()):
    hits = []
    for name, pat in BLOCKED.items():
        if name in allow:
            continue
        m = re.search(pat, text, re.I)
        if m:
            hits.append(f"{name} ('{m.group(0)}')")
    return hits

