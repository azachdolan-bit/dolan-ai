#!/usr/bin/env python3
"""Fail if a pattern file still carries a name, an identifier, or blocked content.

Usage:  python3 scrub_check.py pattern.md

Names: a capitalized word after an honorific (Mr., Ms., Dr., Coach), after "Dear", or under a closing
(Sincerely, Best wishes, Warm regards), blank lines skipped. A first and last name in prose after a verb or a
preposition ("trained with Maria Okonkwo"), beside a role ("the director, Dana Whitfield"), or before a verb
("Dana Whitfield said"). Any first and last name or possessive name on the Source or Approved by line, and an
Approved by line that does not start with "the", "a", or a placeholder. Identifiers: email addresses, phone
numbers, street addresses, and ID numbers of eight digits or more. Blocked content: health and treatment,
legal or disciplinary, family, money trouble, and substance details about a person. A line that starts with
"Dropped:" is exempt from the blocked scan. It records what was removed. A placeholder in angle brackets
(<PERSON>, <PERSON 2>, <LAST>, or the rules file's own label) is never a name. Exit 1 on any hit.

A pass is not proof. Read the Source line and every capitalized word after it runs.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common_checks import blocked_hits  # noqa: E402

HONORIFIC = r"\b(?:Mr|Mrs|Ms|Mx|Miss|Dr|Prof|Professor|Coach|Chef|Pastor|Rev|Judge|Nurse|Aunt|Uncle)\.?"
CLOSING = re.compile(r"^\s*-?\s*(?:Sincerely|Sincerely yours|Respectfully|Yours truly|Yours|Best|Best regards|Best wishes|"
                     r"Kind regards|Warm regards|Warmest regards|Warmly|Regards|With thanks|With gratitude|Thank you|"
                     r"Thanks|Many thanks|All the best|Cheers|Fondly),?\s*$", re.I)
GENERIC = {"Committee", "Selection", "Hiring", "Admissions", "Scholarship", "Board", "Panel", "Members", "Manager",
           "Sir", "Madam", "Neighbor", "Neighbors", "Friends", "Friend", "Team", "Colleagues", "Volunteers",
           "Parents", "Families", "Coordinator", "Chair", "Director", "Editor", "Reader", "Readers", "Organizers", "All", "The"}
# Words that make a capitalized pair a place, a body, a folder, or a date, not a person.
NOT_A_NAME = GENERIC | {
    "Street", "Avenue", "Road", "Lane", "Drive", "Park", "Parks", "Library", "School", "Garden", "Gardens", "Center",
    "Club", "Society", "Council", "City", "County", "State", "Community", "Department", "Office", "Pantry", "Food",
    "Bank", "Church", "Hall", "Market", "Clinic", "Bike", "Bake", "Sale", "Plot", "Projects", "Work", "Study",
    "Reference", "Exemplars", "Inbox", "Overrides", "Proposals", "Dolan", "AI", "Monday", "Tuesday", "Wednesday",
    "Thursday", "Friday", "Saturday", "Sunday", "January", "February", "March", "April", "May", "June", "July",
    "August", "September", "October", "November", "December", "Spring", "Summer", "Fall", "Winter", "Elementary",
    "High", "Middle", "University", "College", "Association", "Foundation", "Fund", "Group", "Circle", "Shop"}
NAME_PAIR = r"([A-Z][a-z]+(?:\s+[A-Z]\.)?\s+[A-Z][a-z]+(?:-[A-Z][a-z]+)?)"
BEFORE = re.compile(r"\b(?:with|by|from|to|for|and|thanked|trained|told|asked|helped|met|joined|named|called|praised|"
                    r"of|under|beside|thank|thanks|nominated|recommended|recommend|introduced|hired|mentored|coached)\s+" + NAME_PAIR)
ROLE_THEN_NAME = re.compile(r"\b(?:the|our|a|an|my)\s+[a-z]+(?:\s+[a-z]+){0,2},\s+" + NAME_PAIR)
NAME_THEN = re.compile(NAME_PAIR + r"(?:,\s+(?:the|our|a|an|my)\s+[a-z]|\s+(?:said|wrote|asked|led|ran|signed|approved|"
                       r"thanked|told|helped|organized|coordinated|stayed|set|brought|baked|counted)\b)")
POSSESSIVE = re.compile(r"\b([A-Z][a-z]+)'s\b")
PATHLIKE = re.compile(r"(?:\d+\s+)?[A-Z][\w]*(?:\s+[A-Z][\w]*)*(?:/[A-Z][\w]*(?:\s+[A-Z][\w]*)*)+")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\(?\b\d{3}\)?[-. ]\d{3}[-. ]\d{4}\b")
STREET = re.compile(r"\b\d{1,5}\s+(?:[A-Z][a-z]+\s+){1,3}(?:Street|St|Avenue|Ave|Road|Rd|Lane|Ln|Drive|Dr|Court|Ct|Boulevard|Blvd|Way|Place|Pl|Terrace)\b\.?")
LONG_ID = re.compile(r"(?<![\d$])(?<!\d[,.])\d{8,}(?!\d|[,.]\d)")
PLACEHOLDER = re.compile(r"<[^<>\n]{1,40}>")


def is_name(pair):
    return not any(w.strip(".") in NOT_A_NAME for w in pair.split())


def scrub(text):
    fails = []
    lines = text.splitlines()
    for i, line in enumerate(lines, 1):
        bare = PLACEHOLDER.sub("", line)
        for m in re.finditer(HONORIFIC + r"\s+([A-Z][a-z]+)", bare):
            fails.append(f"line {i}: a name may remain after an honorific ('{m.group(0)}')")
        for m in re.finditer(r"\bDear\s+([A-Z][a-z]+)", bare):
            if m.group(1) not in GENERIC:
                fails.append(f"line {i}: a name may remain after Dear ('{m.group(0)}')")
        if CLOSING.match(line):
            j = i
            while j < len(lines) and not lines[j].strip():
                j += 1
            if j < len(lines):
                nxt = PLACEHOLDER.sub("", lines[j]).strip(" -")
                if re.match(r"[A-Z][a-z]+", nxt) and nxt.split()[0] not in GENERIC:
                    fails.append(f"line {j + 1}: a name may remain under a closing ('{nxt}')")
        for rx in (BEFORE, ROLE_THEN_NAME, NAME_THEN):
            for m in rx.finditer(bare):
                if is_name(m.group(1)):
                    fails.append(f"line {i}: a name may remain in prose ('{m.group(1)}')")
        head = re.match(r"\s*(Source|Approved by):\s*(.*)", line)
        if head:
            val = PATHLIKE.sub("", PLACEHOLDER.sub("", head.group(2)))
            for m in re.finditer(NAME_PAIR, val):
                if is_name(m.group(1)):
                    fails.append(f"line {i}: the {head.group(1)} line names a person ('{m.group(1)}'). Write the role")
            for m in POSSESSIVE.finditer(val):
                if m.group(1) not in NOT_A_NAME:
                    fails.append(f"line {i}: the {head.group(1)} line names a person ('{m.group(0)}'). Write the role")
            if head.group(1) == "Approved by" and not re.match(r"(?:the|a|an)\s|<", head.group(2).strip(), re.I):
                fails.append(f"line {i}: Approved by names a person, write the role ('{head.group(2).strip().split('   ')[0]}')")
        if EMAIL.search(line):
            fails.append(f"line {i}: email address present")
        if PHONE.search(line):
            fails.append(f"line {i}: phone number present")
        if STREET.search(line):
            fails.append(f"line {i}: street address present ('{STREET.search(line).group(0)}')")
        if LONG_ID.search(line):
            fails.append(f"line {i}: ID number present")
        if not re.match(r"\s*-?\s*Dropped:", line):
            for b in blocked_hits(line):
                fails.append(f"line {i}: blocked content, {b}")
    return list(dict.fromkeys(fails))


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    text = open(sys.argv[1], encoding="utf-8").read()
    fails = scrub(text)
    print(f"SCRUB CHECK: {sys.argv[1]}")
    for f in fails:
        print(f"  FAIL  {f}")
    if not fails:
        print("  clean. Now read the Source line and every capitalized word for a name this check cannot see")
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
