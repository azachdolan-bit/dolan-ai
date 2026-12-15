"""Shared checks for after-action (Dolan AI). Copied from capture-lesson so each skill stays self contained. Standard 13: no
other person's personal data, no account or ID numbers, no health, legal, family, or money details about anyone."""
import re

STRIKE = [
    "outstanding", "exceptional", "exceptionally", "superb", "phenomenal", "amazing", "awesome", "chaotic",
    "a mess", "tireless", "invaluable", "instrumental", "pivotal", "above and beyond", "truly", "utmost",
    "lessons were learned", "lessons learned were", "more attention to detail", "better planning",
    "improve communication",
]

BLOCKED = {
    "ID number pattern": r"\b\d{3}-\d{2}-\d{4}\b",
    "card number": r"\b(?:\d{4}[ -]){3}\d{4}\b",
    "account or ID number": r"\b\d{9,19}\b",
    "email address": r"\b[\w.+-]+@[\w-]+(?:\.[\w-]+)+\b",
    "phone number": r"(?:\(\d{3}\)\s?|\b\d{3}[-. ])\d{3}[-. ]\d{4}\b",
    "titled name": r"\b(?:Mr|Mrs|Ms|Mx|Dr|Prof)\.?\s+[A-Z][a-z]+",
    "health": r"\b(?:medical|diagnos\w*|injur\w*|surgery|pregnan\w*|mental health|therap\w*|medication|prescription\w*|disabilit\w*)\b",
    "complaint or investigation": r"\b(?:harass(?:ment|ed|ing)?|sexual (?:assault|misconduct)|under investigation|investigated for|disciplinary|grievance|HR complaint|lawsuit)\b",
    "family or personal": r"\b(?:divorce\w*|custody|spouse|wife|husband|girlfriend|boyfriend|marriage|marital|family (?:problem|situation|issue)s?|personal (?:problem|situation|issue)s?|hardship)\b",
    "money trouble": r"\b(?:debt|bankrupt\w*|garnish\w*|credit score|financial (?:trouble|problem|hardship)s?)\b",
    "substance": r"\b(?:alcohol|DUI|DWI|drug|drugs|substance abuse)\b",
}


def blocked_hits(text, allow=()):
    hits = []
    for name, pat in BLOCKED.items():
        if name in allow:
            continue
        m = re.search(pat, text, 0 if name == "titled name" else re.I)
        if m:
            hits.append(f"{name} ('{m.group(0)}')")
    return hits


ROLE = r"(?i:chair|chairperson|teacher|professor|instructor|manager|supervisor|boss|coach|editor|director|coordinator|treasurer|secretary|president|neighbor|landlord|client|customer|tutor|advisor|mentor|reviewer|reader)"
PAIR = r"[A-Z][a-z]+(?:[-'][A-Z]?[a-z]+)?\s+[A-Z][a-z]+(?:[-'][A-Z]?[a-z]+)?"
ROLE_NAME = [
    re.compile(r"\b" + ROLE + r"s?,?\s+(" + PAIR + r")\b"),
    re.compile(r"\b(" + PAIR + r"),?\s+(?:(?i:the|our|my|a|an)\s+)?" + ROLE + r"\b"),
]


def name_hits(text, names=()):
    """Common forms only: a two word capitalized name beside a role word, and any name from the user's list.
    The user reads the rest."""
    hits = []
    for rx in ROLE_NAME:
        m = rx.search(text)
        if m:
            hits.append(f"name beside a role ('{m.group(1)}')")
            break
    for nm in names:
        if re.search(r"(?<![A-Za-z])" + re.escape(nm).replace(r"\ ", r"\s+") + r"(?![A-Za-z])", text, re.I):
            hits.append(f"name from the names file ('{nm}')")
    return hits


def strike_hits(text):
    low = text.lower()
    return [w for w in STRIKE if re.search(r"\b" + re.escape(w) + r"\b", low)]


def numbers(text):
    return re.findall(r"\$?\d[\d,]*(?:\.\d+)?%?", text)


def dashes(text):
    return "—" in text or "–" in text


def words(text):
    return len(re.findall(r"\S+", text))
