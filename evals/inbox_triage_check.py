#!/usr/bin/env python3
"""Deterministic evals for the inbox-triage skill. The skill carries no script, so these check its wiring: the
mailbox scope, the four buckets, drafts only, never delete, the saved triage list, and the house steps.
Exit 0 = all pass."""
import json, os, re, sys

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "inbox-triage")
P = os.path.join(SK, "SKILL.md")
t = open(P, encoding="utf-8").read() if os.path.exists(P) else ""
fm = yaml.safe_load(t.split("---")[1]) if t.startswith("---") else {}
desc = str(fm.get("description", ""))
res = []


def order(*xs):
    return all(x in t for x in xs) and [t.index(x) for x in xs] == sorted(t.index(x) for x in xs)


res.append(("frontmatter well formed, version 0.2.0", fm.get("name") == "inbox-triage" and 0 < len(desc) < 1024
            and "triage my inbox" in desc and str((fm.get("metadata") or {}).get("version")) == "0.2.0"))
res.append(("house Standards paragraph", "## Standards" in t and "../../STANDARDS.md" in t and "thirteen standards" in t))
res.append(("reads its override file first", "Overrides/inbox-triage.md" in t and "what it changed" in t))
res.append(("reads exemplars for reply form", "Reference/Exemplars/inbox-triage/" in t))
res.append(("searches INDEX.md first (standard 11)", "INDEX.md" in t and "standard 11" in t))
res.append(("checks the AI policy line before a work or school mailbox (standard 13)",
            "AI policy" in t and "standard 13" in t and "work or school mailbox" in t and "stop" in t.lower()))

# scope: a connected mailbox, as the source skill has it
res.append(("needs a connected mailbox and stops without one", "connected mailbox" in t
            and "say what to connect and stop" in t))
res.append(("does not sort folder files", "apply_moves" not in t and "triage_scan" not in t
            and t.count("save_product.py") >= 1 and "Inbox Triage.md" in t))
res.append(("default window is the last seven days", "last seven days" in t))

# the method
res.append(("drafts only line, stated once at the start", "\"I'll draft, you send.\"" in t and "once at the start" in t))
res.append(("four buckets in order", order("Needs a reply from me", "Needs an action but no reply",
            "Read and file", "Ignore or unsubscribe")))
res.append(("each list capped at ten", "at ten" in t and "and N more" in t))
res.append(("never sends", "Never send" in t))
res.append(("never deletes, housekeeping only on a go", "Never delete" in t and "without a go" in t))
res.append(("actions only on a go", "calendar entries" in t and "only on a go" in t))
res.append(("sensitive mail lists the sender only", all(x in t for x in ["medical", "legal", "financial", "family"])
            and "sender only" in t))
res.append(("confidential marking is flagged and skipped", "confidential" in t and "flag it and skip it" in t))
res.append(("names stay out of the saved list (standard 13)", "working label" in t and "by role" in t))

res.append(("every date, deadline, and commitment is quoted from the message",
            "quoted from the message" in t and all(x in t for x in ["gist", "draft", "calendar entry"])))
res.append(("a missing fact is marked for the user", "[fill in:" in t and "unclear date" in t))
res.append(("a draft never promises what the user did not give", "never promises" in t))
res.append(("unsubscribe only through the mailbox's own control, per sender",
            "mailbox's own unsubscribe control" in t and "for each sender" in t
            and "Never unsubscribe by sending a message or by opening a link" in t))
res.append(("calendar entries have no guests", "no guests" in t))
res.append(("inline drafts greet by the working label", "greets the reader by the rules file's working label" in t))
res.append(("label: footer on the list, top for drafts bound for the mailbox (standard 13)",
            "last line" in t and "at its top" in t and "text bound for another system" in t and "record the answer" in t))
res.append(("a named AI policy is read, not assumed", "names a policy" in t and "Reference" in t))
res.append(("fallback archive name carries version and date", "(<version>, <DD Mon YY>)" in t))
res.append(("no explanation clauses (standard 10)", not re.search(r"so (the|that|it)|which means|this ensures", t)))

# the saved triage list
res.append(("save gate: inbox then save_product.py --move (standard 1)", "00 Inbox" in t
            and 'python3 _build/save_product.py "00 Inbox/Inbox Triage.md" "<topic folder>" --move' in t
            and "standard 1" in t))
res.append(("save fallback without save_product.py archives first", "_archive" in t and "no `_build/save_product.py`" in t))
res.append(("label line when the rules file asks", "Label assisted work: yes" in t
            and "Drafted with AI assistance (Dolan AI). The author owns the words." in t and "ask once" in t))
res.append(("weekly pairing names week-ahead, which exists", "week-ahead" in t
            and os.path.isdir(os.path.join(SK, "..", "week-ahead"))))

# house writing
res.append(("no old kit wording", not re.search(r"workshop|command allows", t)))
prose = re.sub(r"`[^`]*`", "", t)
res.append(("no dashes or semicolons in prose", bool(t) and not re.search("[" + chr(0x2013) + chr(0x2014) + ";]", prose)))
res.append(("American spelling", not re.search(r"\b(normalis|summaris|neighbour|colour|organis|prioritis|labelled)", t, re.I)))
res.append(("SKILL.md under 500 lines", 0 < t.count("\n") < 500))

cases = json.load(open(os.path.join(H, "inbox-triage", "cases.json"), encoding="utf-8"))
res.append(("cases in house format", all(c.get("skills") == ["dolan-ai:inbox-triage"] and c.get("id")
            and c.get("query") and isinstance(c.get("files"), list) and c.get("expected_behavior") for c in cases)))
res.append(("at least three judgment cases", sum(1 for c in cases if not c.get("grader")) >= 3))

bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
