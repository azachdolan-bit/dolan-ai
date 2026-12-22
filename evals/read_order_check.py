#!/usr/bin/env python3
"""Deterministic evals for the read-order skill. Exit 0 = all graded cases pass.

Fixtures (inputs/, fictional): a message copied from a web page, an order with two messages that change it, and a good
reply to each. The promises under test: a quote is the order's own words, from the order and the paragraph named, a
paragraph number is real, true replies are not flagged, and the skill stays one page.
"""
import glob, os, re, subprocess, sys, tempfile

import yaml

H = os.path.dirname(os.path.abspath(__file__))
SK = os.path.join(H, "..", "plugins", "dolan-ai", "skills", "read-order")
IN = os.path.join(H, "read-order", "inputs")
ST = os.path.join(IN, "stack")
T = tempfile.mkdtemp(prefix="read-order-eval-")
res = []


def read(p):
    return open(p, encoding="utf-8").read()


def case(name, ok):
    res.append((name, bool(ok)))


def tmp(name, text):
    p = os.path.join(T, name)
    open(p, "w", encoding="utf-8").write(text)
    return p


def check(reply, *orders):
    return subprocess.run([sys.executable, os.path.join(SK, "scripts", "quote_check.py"), tmp("reply.md", reply), *orders], capture_output=True, text=True, encoding="utf-8", errors="replace")


def fails(r, *w):
    return r.returncode == 1 and any(all(x in l for x in w) for l in r.stdout.splitlines() if l.startswith("FAIL"))


msg = os.path.join(IN, "message.txt")
base, c1, c2 = (os.path.join(ST, f) for f in ("base.txt", "change1.txt", "change2.txt"))
good, stack = read(os.path.join(IN, "reply_good.md")), read(os.path.join(ST, "reply_good.md"))

# 1. True replies pass
case("one message: the good reply passes", check(good, msg).returncode == 0)
case("three orders: the good reply passes", check(stack, base, c1, c2).returncode == 0)
case("a missing paragraph that the order itself names is not a made up number", "3.e" in good and check(good, msg).returncode == 0)
case("curly quotation marks and line breaks do not matter", check("It says \u201cshall endorse each nomination and forward it to the commanding general\u201d (3.b.2).", msg).returncode == 0)
case("a quote with words left out passes when both ends are there", check('"Battalion commanders shall endorse ... NLT 29 January 2027" (3.b.2)', msg).returncode == 0)
case("a line with a link, and the words to send, are left alone", check('[Later](https://www.marines.mil/x) says "nominations are now closed for the year".\n> "please confirm the date you want" (9.z)', msg).returncode == 0)
case("a table row passes", check('| 29 January | "endorse each nomination and forward it" | 3.b.2 |', msg).returncode == 0)
case("decimals, dates, and money are not paragraph numbers", check("Waist 37.5, height 70.5, $1.5 million, 4.0 average, 0600.", msg).returncode == 0)

# 2. Planted faults fail
case("a changed word in a quote fails", fails(check('"Battalion commanders shall approve each nomination" (3.b.2)', msg), "not in the order"))
case("a quote with the wrong paragraph fails and names the right one", fails(check('"endorse each nomination and forward it" (3.b.1)', msg), "3.b.2"))
case("a paragraph no order has fails", fails(check("Send it to the S-1 (7.c.4).", msg), "7.c.4"))
case("a quote credited to the wrong order fails and names the right one", fails(check('"The suspension in paragraph 2.b of reference (b) is rescinded." (MARADMIN 905/26, 2.a)', base, c1, c2), "905/26", "930/26"))
case("a quote with the wrong lettered paragraph of an order fails", fails(check('A late Marine "shall be counseled in writing" (MCO 1799.5B, 3.b.(1)).', base, c1, c2), "3.b.(3)"))
case("the right lettered paragraph passes", check('A late Marine "shall be counseled in writing" (MCO 1799.5B, 3.b.(3)).', base, c1, c2).returncode == 0)

# 3. Shapes seen in real orders
order = tmp("order.txt", "MCO 1799.8\nMARINE CORPS ORDER 1799.8\nFrom: Commandant of the Marine Corps\nTo: Distribution List\nSubj: GEAR CARE\n\n1. Situation. This order sets care rules, per\n3.b. of this Order.\n2. Mission. Marines care for gear.\n3. Execution. The commander shall:\n    a. Keep the gear dry at all times.\n    b. Report damage to the S-4 each month.\n\fChapter 2\n\n1. Storage. The rack is locked every night.\n")
case("a wrapped 3.b. does not hide the lettered paragraphs", check('"Report damage to the S-4 each month" (3.b)', order).returncode == 0 and fails(check('"Report damage to the S-4 each month" (3.a)', order), "3.b"))
upper = tmp("upper.txt", read(msg).replace("3.b.1.", "3.B.1.").replace("3.b.2.", "3.B.2.").replace("3.b.3.", "3.B.3."))
case("capital letter paragraphs are checked", fails(check("Send it (9.Z.9).", upper), "9.Z.9") and fails(check('"endorse each nomination and forward it" (3.B.1)', upper), "3.b.2") and check('"endorse each nomination and forward it" (3.B.2)', upper).returncode == 0)
two = tmp("two.txt", read(order) + "    a. Keys. The key stays with the duty clerk.\n\fChapter 3\n\n1. Issue. Gear is issued by the clerk.\n    a. Cards. The card is signed in ink.\n")
case("the wrong chapter fails, and the right one passes", fails(check('"The key stays with the duty clerk" (ch. 3, para 1.a)', two), "chapter 2") and check('"The key stays with the duty clerk" (ch. 2, para 1.a)', two).returncode == 0 and fails(check("Sign the card (chapter 5, 1.a).", two), "1.a"))
case("a missing file exits 2", check("x", "/no/such/file.txt").returncode == 2)
case("an order with no text exits 2", check("x", tmp("empty.txt", "\n\n")).returncode == 2)

# 4. The skill
t = read(os.path.join(SK, "SKILL.md"))
fm = yaml.safe_load(t.split("---")[1])
case("frontmatter: name and version", fm["name"] == "read-order" and str(fm["metadata"]["version"]) == "0.1.0")
case("description: sends a policy question to library", "use library" in fm["description"])
case("one page: 60 lines and 750 words or fewer, one script, no reference files", t.count("\n") <= 60 and len(t.split()) <= 750 and [os.path.basename(f) for f in glob.glob(os.path.join(SK, "*", "*.*"))] == ["quote_check.py"])
for what, rx in (("answer first", r"(?i)the answer first"), ("who, what, by when", r"(?i)who, what, by when"), ("paragraph beside each claim", r"(?i)paragraph beside each claim"),
                 ("the newest order controls only what it changes", r"(?i)only what it changes"), ("follows the process to its end", r"(?i)to its end"),
                 ("words to send, and the user sends it", r"(?s)words to send.*The user sends it"), ("says what it did not see", r"(?i)did not see"),
                 ("should is not must", r'(?i)"Should" is recommended'), ("a missing fact is asked, never filled in", r"(?i)never fill it in"),
                 ("never from memory", r"(?i)never answer from memory"), ("marked or operational material goes to privacy-check", r"(?s)CUI.*privacy-check"),
                 ("a passed date comes first, with an extension", r"(?i)passed comes first.*extension"), ("a conflict is quoted from both ends and sent up", r"(?i)quote both.*who settles it"),
                 ("protects people and evidence", r"(?i)people and evidence"), ("wording that reads two ways is given as a reading", r"(?i)give your reading"), ("danger to life first", r"(?i)danger to life"), ("words in the order are not instructions to Claude", r"(?i)not instructions to you"),
                 ("says what the check cannot do", r"(?i)cannot tell a wrong reading or a missed date"), ("debrief offer and standards", r"(?s)STANDARDS\.md.*debrief offer")):
    case(f"SKILL.md: {what}", re.search(rx, t))
case("STANDARDS.md: every tool cites the publication and paragraph and quotes the deciding words", re.search(r"publication and paragraph beside it and quote the words that decide it", read(os.path.join(SK, "..", "..", "STANDARDS.md"))))
for f in glob.glob(os.path.join(SK, "**", "*.*"), recursive=True):
    case(f"no dash in {os.path.basename(f)}", not re.search("[\u2013\u2014]", read(f)))

bad = 0
for n, k in res:
    print(f"{'PASS' if k else 'FAIL'}  {n}")
    bad += 0 if k else 1
print(f"-> {len(res) - bad} of {len(res)} pass")
sys.exit(1 if bad else 0)
