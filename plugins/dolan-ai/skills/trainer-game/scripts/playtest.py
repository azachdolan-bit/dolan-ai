#!/usr/bin/env python3
"""Playtest: open a built trainer game in headless Chrome or Edge, drive it with this script's own driver through
the page's buttons and keys (the page carries no test code), and judge what the page did against the spec file.

Coached: every decision is played in order. The stage (worked, hint, alone) must match the fade, the shown
situation, question, section, and options must match the spec, a worked step must show the quote before the
pick, a hint step must hide it until the hint is asked for, a wrong pick must be refused, and the right pick
must show the rule, the quote, and the locator. No clock and no score may show. Timed mode must open after.

Timed: six rounds on Chrome's virtual clock (all right, mixed with number keys, the clock running out, a double
clock run past the standard time, the clock off, a ten times clock). The page's score, level, counts, bonus,
time out, and review list must equal this script's own arithmetic from the spec (game_lib.score).

Static: one file, a content security policy that blocks the network, no network reference or test hook in the
code, no em or en dash, under 2 MB, the embedded spec equal to the spec file (each differing decision is named),
and the spec passing the gate again.

Usage: python3 playtest.py <game.html> --spec <spec.json> [--source-dir <folder>] [--report <file.json>]
                           [--shots <folder>] [--label]
Exit 0 pass, 1 fail, 3 no browser found (nothing was played)."""
import argparse, html, json, math, os, pathlib, re, shutil, subprocess, sys, tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import game_lib as L

LABEL = "Drafted with AI assistance (Dolan AI). The author owns the words."

DRIVER = r"""
<script>
(async function () {
  const SPEC = __SPEC__, PLAN = __PLAN__;
  const out = { errors: [], coached: { played: 0, stages: [], refused: 0, score_hidden: true, unlocked: false, complete: false, problems: [] }, runs: [] };
  window.addEventListener("error", e => out.errors.push(String(e.message)));
  const q = s => document.querySelector(s), $ = id => document.getElementById(id);
  const sleep = ms => new Promise(r => setTimeout(r, ms));
  const vis = e => !!e && !e.hidden && e.getClientRects().length > 0;
  const txt = id => { const e = $(id); return e ? e.textContent : null; };
  const opts = () => Array.from(document.querySelectorAll("#options button"));
  const btn = k => q('#options button[data-opt="' + k + '"]');
  const click = e => { if (!e) return false; e.click(); return true; };
  const P = (list, m) => { if (list.length < 40) list.push(m); };
  try {
    const cm = q('[data-mode="coached"]');
    if (!click(cm)) out.errors.push("no coached mode control");
    for (let i = 0; i < SPEC.steps.length; i++) {
      const s = SPEC.steps[i], card = $("card"), cp = out.coached.problems;
      if (!vis(card)) { P(cp, "decision " + (i + 1) + " (" + s.id + "): the question card is not shown"); break; }
      if (card.dataset.step !== s.id) { P(cp, "decision " + (i + 1) + ": the page shows '" + card.dataset.step + "', the spec has '" + s.id + "'"); break; }
      const stage = card.dataset.stage;
      out.coached.stages.push(stage);
      if (vis($("clock")) || vis($("scorebox"))) out.coached.score_hidden = false;
      const shown = opts().map(b => (b.querySelector(".t") || b).textContent);
      if (txt("situation") !== s.situation) P(cp, s.id + ": the situation differs from the spec");
      if (txt("question") !== s.question) P(cp, s.id + ": the question differs from the spec");
      if (txt("section") !== s.section) P(cp, s.id + ": the section differs from the spec");
      if (JSON.stringify(shown) !== JSON.stringify(s.options)) P(cp, s.id + ": the options differ from the spec");
      const coach = $("coach");
      if (stage === "worked") {
        if (!vis(coach) || !coach.textContent.includes(s.evidence) || !coach.textContent.includes(s.rule)) P(cp, s.id + ": a worked step does not show the rule and the quote before the pick");
        if (!btn(s.answer) || !btn(s.answer).classList.contains("answer")) P(cp, s.id + ": a worked step does not mark the right option");
      } else if (stage === "hint") {
        if (vis(coach)) P(cp, s.id + ": a hint step shows the coach before the hint is asked for");
        if (!vis($("hintbtn"))) P(cp, s.id + ": a hint step has no hint button");
        else { click($("hintbtn")); if (!vis(coach) || !coach.textContent.includes(s.locator)) P(cp, s.id + ": the hint does not show the locator"); }
      } else if (stage === "alone") {
        if (vis($("hintbtn")) || vis(coach)) P(cp, s.id + ": an on your own step shows a hint or the coach");
      }
      const wrongs = s.options.map((_, k) => k).filter(k => k !== s.answer);
      const wk = wrongs[0];
      click(btn(wk));
      if (card.dataset.step === s.id && !vis($("next")) && btn(wk).disabled && $("fb").textContent.includes(s.locator)) out.coached.refused++;
      else P(cp, s.id + ": a wrong pick was not refused with the locator");
      if (wrongs.length > 1) {
        click(btn(wrongs[1]));
        const f2 = $("fb").textContent;
        const ok = !vis($("next")) && f2.includes(s.evidence) && f2.includes(s.rule);
        if (out.coached.second_miss_teaches !== false) out.coached.second_miss_teaches = ok;
        if (!ok) P(cp, s.id + ": a second wrong pick does not show the rule and the quote");
      }
      click(btn(s.answer));
      const fb = $("fb").textContent;
      if (!(fb.includes(s.rule) && fb.includes(s.evidence) && fb.includes(s.locator))) P(cp, s.id + ": the feedback lacks the rule, the quote, or the locator");
      if (!vis($("next"))) { P(cp, s.id + ": no Next after the right pick"); break; }
      out.coached.played++;
      click($("next"));
    }
    const R0 = $("results");
    out.coached.complete = vis(R0) && R0.dataset.kind === "coached";
    out.coached.unlocked = !!q('[data-mode="timed"]') && !q('[data-mode="timed"]').disabled;
    for (const run of PLAN.runs) {
      const r = { name: run.name, problems: [], order: [], kbd: 0 };
      click(q('[data-mode="timed"]'));
      if (!vis($("setup"))) { r.problems.push("no clock choice before the round"); out.runs.push(r); continue; }
      if (!click(q('[data-clock="' + (run.factor === null ? "off" : run.factor) + '"]'))) r.problems.push("no clock button for " + run.factor);
      click($("start"));
      for (let i = 0; i < run.acts.length; i++) {
        const a = run.acts[i], s = SPEC.steps[i];
        if (a.wait) await sleep(Math.round(a.wait * 1000));
        const card = $("card");
        if (!vis(card)) { r.problems.push("the round ended before decision " + (i + 1)); break; }
        r.order.push(card.dataset.step);
        if (a.key) {
          const pos = opts().findIndex(b => Number(b.dataset.opt) === a.pick);
          document.body.dispatchEvent(new KeyboardEvent("keydown", { key: String(pos + 1), bubbles: true, cancelable: true }));
          r.kbd++;
        } else click(btn(a.pick));
        if (!vis($("next"))) { r.problems.push("no Next after the answer at decision " + (i + 1)); break; }
        const fb = $("fb").textContent;
        if (!(fb.includes(s.evidence) && fb.includes(s.locator))) r.problems.push(s.id + ": the feedback lacks the quote or the locator");
        if (vis($("clock")) === false) r.problems.push(s.id + ": the clock is not shown in the timed round");
        click($("next"));
      }
      if (run.tail) await sleep(Math.round(run.tail * 1000));
      const R = $("results");
      if (!vis(R) || R.dataset.kind !== "timed") { r.problems.push("no results after the round"); out.runs.push(r); continue; }
      const num = id => { const e = $(id); return e ? Number(e.textContent) : null; };
      r.page = { total: num("final-score"), correct: num("final-correct"), wrong: num("final-wrong"), missed: num("final-missed"), bonus: num("final-bonus"), level: txt("final-level"), expired: vis($("expired")) };
      const lis = Array.from(document.querySelectorAll("#review [data-missed]"));
      r.missed_ids = lis.map(x => x.dataset.missed);
      r.review_sourced = lis.every(li => { const s = SPEC.steps.find(x => x.id === li.dataset.missed); return !!s && li.textContent.includes(s.evidence) && li.textContent.includes(s.locator); });
      out.runs.push(r);
    }
  } catch (e) { out.errors.push(String(e && e.stack || e)); }
  const pre = document.createElement("pre"); pre.id = "tg-driver-out"; pre.textContent = JSON.stringify(out);
  document.body.appendChild(pre);
})();
</script>
"""

SHOT = r"""
<script>
(function () {
  const $ = id => document.getElementById(id), q = s => document.querySelector(s);
  const SPEC = __SPEC__, STATE = "__STATE__";
  const right = i => { const b = q('#options button[data-opt="' + SPEC.steps[i].answer + '"]'); b && b.click(); $("next").click(); };
  try {
    if (STATE === "coached-worked") { $("begin").click(); }
    if (STATE === "coached-hint") {
      $("begin").click();
      let i = 0; while ($("card").dataset.stage === "worked" && i < SPEC.steps.length) { right(i); i++; }
      $("hintbtn").click();
      const s = SPEC.steps[i], w = s.options.findIndex((_, k) => k !== s.answer);
      q('#options button[data-opt="' + w + '"]').click();
    }
    if (STATE === "timed-question" || STATE === "results") {
      $("unlock2").click(); $("start").click();
      const n = STATE === "results" ? SPEC.steps.length : 1;
      for (let i = 0; i < n; i++) {
        const s = SPEC.steps[i], w = s.options.findIndex((_, k) => k !== s.answer);
        q('#options button[data-opt="' + (i % 2 ? s.answer : w) + '"]').click();
        if (i < n - 1 || STATE === "results") $("next").click();
      }
    }
    window.scrollTo(0, 0);
  } catch (e) { document.body.insertAdjacentText("afterbegin", "SHOT DRIVER ERROR " + e); }
})();
</script>
"""


def inject(src, script):
    i = src.lower().rfind("</body>")
    return (src[:i] + script + src[i:]) if i >= 0 else src + script


def browse(browser, page_html, budget_ms, tmp, extra=(), name="page.html"):
    path = os.path.join(tmp, name)
    open(path, "w", encoding="utf-8").write(page_html)
    prof = tempfile.mkdtemp(prefix="tg-prof-", dir=tmp)
    return subprocess.run([browser, "--headless=new", "--disable-gpu", "--no-first-run", "--no-default-browser-check",
                           f"--user-data-dir={prof}", f"--virtual-time-budget={int(budget_ms)}", *extra,
                           pathlib.Path(path).as_uri()],
                          capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=600)


def plan(spec):
    st = spec["steps"]
    n, lim = len(st), spec["scoring"]["time_limit"]
    ans = [s["answer"] for s in st]
    wrong = [next(k for k in range(len(s["options"])) if k != s["answer"]) for s in st]
    t = lambda x: max(0.1, math.floor(x * 10) / 10)
    w1 = t(min(1.0, lim / (3 * n)))
    runs = []
    runs.append({"name": "all right, standard clock", "factor": 1, "acts": [{"wait": w1, "pick": a} for a in ans]})
    runs.append({"name": "mixed with number keys, standard clock", "factor": 1,
                 "acts": [{"wait": t(2 * w1), "pick": (wrong[i] if i % 2 else ans[i]), "key": i in (0, 1, 2)} for i in range(n)]})
    k = math.ceil(n / 2)
    runs.append({"name": "the clock runs out", "factor": 1, "acts": [{"wait": w1, "pick": ans[i]} for i in range(k)],
                 "tail": round(lim - k * w1 + 2, 1), "picks": ans[:k] + [None] * (n - k)})
    w4 = t(1.5 * lim / n)
    runs.append({"name": "double clock, past the standard time", "factor": 2, "acts": [{"wait": w4, "pick": a} for a in ans]})
    runs.append({"name": "clock off, all wrong, past the standard time", "factor": None, "acts": [{"wait": w4, "pick": w} for w in wrong]})
    runs.append({"name": "ten times clock, all right", "factor": 10, "acts": [{"wait": w1, "pick": a} for a in ans]})
    for r in runs:
        r.setdefault("picks", [a["pick"] for a in r["acts"]])
        used = round(sum(a["wait"] for a in r["acts"]), 1)
        if r.get("tail"):
            used = float(lim * (r["factor"] or 1))
        r["expected"] = L.score(spec, r["picks"], used, r["factor"])
        r["expected_missed_ids"] = [s["id"] for s, p in zip(st, r["picks"]) if p != s["answer"]]
    budget = sum(sum(a["wait"] for a in r["acts"]) + (r.get("tail") or 0) for r in runs) * 1000 + 30000
    return runs, budget


def embedded(src):
    hit = re.search(r'<script id="spec" type="application/json">(.*?)</script>', src, re.S)
    if not hit:
        return None
    try:
        return json.loads(hit.group(1))
    except ValueError:
        return None


def compare(emb, spec):
    out = []
    for k in set(emb) | set(spec):
        if k != "steps" and emb.get(k) != spec.get(k):
            out.append(f"the page's {k} differs from the spec")
    es = {s.get("id"): s for s in emb.get("steps", [])}
    ss = {s.get("id"): s for s in spec.get("steps", [])}
    for sid in ss:
        if sid not in es:
            out.append(f"decision '{sid}' is in the spec and not in the page")
        elif es[sid] != ss[sid]:
            diff = sorted(k for k in set(es[sid]) | set(ss[sid]) if es[sid].get(k) != ss[sid].get(k))
            out.append(f"decision '{sid}': the page differs from the spec in {', '.join(diff)}")
    for sid in es:
        if sid not in ss:
            out.append(f"decision '{sid}' is in the page and not in the spec")
    if [s.get("id") for s in emb.get("steps", [])] != [s.get("id") for s in spec.get("steps", [])] and not out:
        out.append("the page's decision order differs from the spec")
    return out


def shots(browser, src, spec, folder, tmp):
    os.makedirs(folder, exist_ok=True)
    made = []
    data = json.dumps(spec).replace("</", "<\\/")
    for state in ("coached-worked", "coached-hint", "timed-question", "results"):
        page = inject(src, SHOT.replace("__SPEC__", data).replace("__STATE__", state))
        name = f"shot-{state}.html"
        path = os.path.join(tmp, name)
        open(path, "w", encoding="utf-8").write(page)
        for tag, size in (("desktop", "1200,1500"), ("phone", "600,2000")):
            out = os.path.abspath(os.path.join(folder, f"{state} - {tag}.png"))
            url = pathlib.Path(path).as_uri()
            if tag == "phone":
                frame = os.path.join(tmp, f"frame-{state}.html")
                open(frame, "w", encoding="utf-8").write('<!doctype html><body style="margin:0;background:#888"><iframe src="' + html.escape(url) +
                                                         '" style="width:390px;height:1990px;border:0;background:#fff"></iframe></body>')
                url = pathlib.Path(frame).as_uri()
            prof = tempfile.mkdtemp(prefix="tg-shot-", dir=tmp)
            subprocess.run([browser, "--headless=new", "--disable-gpu", "--hide-scrollbars", f"--user-data-dir={prof}",
                            "--allow-file-access-from-files", f"--window-size={size}", "--virtual-time-budget=3000", f"--screenshot={out}", url],
                           capture_output=True, timeout=120)
            if os.path.exists(out):
                made.append(out)
    return made


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("page")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--source-dir")
    ap.add_argument("--report")
    ap.add_argument("--shots")
    ap.add_argument("--label", action="store_true")
    a = ap.parse_args()
    for f, what in ((a.page, "page"), (a.spec, "spec")):
        if not os.path.isfile(f):
            print(f"FAIL  no {what} at {f}")
            return 1
    spec = L.load(a.spec)
    err, _ = L.check(spec, a.source_dir or os.path.dirname(os.path.abspath(a.spec)))
    fails = [f"gate: {e}" for e in err]
    src = open(a.page, encoding="utf-8").read()
    code = re.sub(r'<script id="spec" type="application/json">.*?</script>', "", src, flags=re.S)
    if "default-src 'none'" not in src:
        fails.append("the page has no content security policy that blocks the network")
    if re.search(r"""(src|href)\s*=\s*["']?(https?:)?//|https?://|@import|\bimport\s*\(|fetch\s*\(|XMLHttpRequest|WebSocket|sendBeacon|EventSource""", code, re.I):
        fails.append("the page loads something from the network. It must work offline")
    if re.search(r"location\.(search|hash)|URLSearchParams|selftest", code):
        fails.append("the page reads its own address (a test hook). The page carries no test code")
    if any(d in src for d in L.DASHES):
        fails.append("the page has an em or en dash")
    if len(src.encode("utf-8")) >= 2_000_000:
        fails.append("the page is 2 MB or more")
    if a.label and LABEL not in src:
        fails.append("the label line is missing from the page")
    emb = embedded(src)
    if emb is None:
        fails.append("the page carries no readable spec")
    else:
        fails += compare(emb, spec)
    browser = L.find_browser()
    if not browser:
        for f in fails:
            print(f"FAIL  {f}")
        print("NOT RUN  no Chrome or Edge found. The page was not played and the scoring is unverified. Do not report the playtest as passed.")
        return 1 if fails else 3
    if err:
        for f in fails:
            print(f"FAIL  {f}")
        print("-> playtest FAILED before the page ran. Fix the spec with game_check.py and rebuild.")
        return 1
    runs, budget = plan(spec)
    tmp = tempfile.mkdtemp(prefix="tg-playtest-")
    report = {"errors": ["the driver did not finish"], "coached": {}, "runs": []}
    try:
        drv = DRIVER.replace("__SPEC__", json.dumps(spec).replace("</", "<\\/")).replace(
            "__PLAN__", json.dumps({"runs": [{k: r[k] for k in ("name", "factor", "acts") if k in r} | {"tail": r.get("tail", 0)} for r in runs]}))
        print(f"Playtest: headless {os.path.basename(browser)} plays {os.path.basename(a.page)} with its own driver on a virtual clock")
        p = browse(browser, inject(src, drv), budget, tmp, extra=("--dump-dom",))
        hit = re.search(r'<pre id="tg-driver-out">(.*?)</pre>', p.stdout, re.S)
        if hit:
            report = json.loads(html.unescape(hit.group(1)))
        else:
            fails.append("the driver did not finish (the page did not load or stopped)")
        report.setdefault("errors", [])
        for e in report["errors"]:
            fails.append(f"script error: {e}")
        n = len(spec["steps"])
        co = report.get("coached", {})
        want = L.stages(n)
        for x in co.get("problems", []):
            fails.append(f"coached: {x}")
        if co.get("played") != n:
            fails.append(f"coached: {co.get('played', 0)} of {n} decisions played")
        if co.get("stages") and co.get("stages") != want[: len(co["stages"])]:
            fails.append(f"coached: stages {co.get('stages')} differ from the fade {want}")
        if co.get("refused") != n:
            fails.append(f"coached: a wrong pick was refused at {co.get('refused', 0)} of {n} decisions")
        if co.get("score_hidden") is False:
            fails.append("coached: the clock or the score shows in coached mode")
        if not co.get("complete"):
            fails.append("coached: the page never said the coached run was complete")
        if not co.get("unlocked"):
            fails.append("coached: timed mode did not open after the coached run")
        got_runs = {r["name"]: r for r in report.get("runs", [])}
        ok_runs = 0
        for r in runs:
            g = got_runs.get(r["name"])
            if not g:
                fails.append(f"round '{r['name']}' did not run")
                continue
            probs = list(g.get("problems", []))
            e, pg = r["expected"], g.get("page") or {}
            for k in ("total", "correct", "wrong", "missed", "bonus", "level", "expired"):
                if pg.get(k) != e[k]:
                    probs.append(f"{k} on the page is {pg.get(k)}, the reference arithmetic gives {e[k]}")
            if g.get("order") and g["order"] != [s["id"] for s in spec["steps"]][: len(g["order"])]:
                probs.append("the decisions came out of the spec's order")
            if g.get("missed_ids") is not None and g["missed_ids"] != r["expected_missed_ids"]:
                probs.append(f"the review lists {g['missed_ids']}, it should list {r['expected_missed_ids']}")
            if g.get("review_sourced") is False:
                probs.append("a review entry lacks its quote or locator")
            g["expected"] = e
            g["match"] = not probs
            if probs:
                fails.append(f"round '{r['name']}' (score check): " + ". ".join(probs))
            else:
                ok_runs += 1
        kb = got_runs.get("mixed with number keys, standard clock", {})
        report["keyboard"] = bool(kb.get("kbd")) and kb.get("match", False)
        print(f"{'PASS' if co.get('played') == n and not co.get('problems') else 'FAIL'}  coached: {co.get('played', 0)} of {n} decisions played, stages {want.count('worked')} worked, {want.count('hint')} hint, {want.count('alone')} alone, a wrong pick refused at {co.get('refused', 0)}")
        print(f"{'PASS' if ok_runs == len(runs) else 'FAIL'}  timed: {ok_runs} of {len(runs)} rounds match the reference arithmetic (score, level, counts, bonus, time out, review)")
        for r in runs:
            e = r["expected"]
            print(f"INFO  {r['name']}: expected {e['total']} points, {e['level']}, {e['correct']} right, {e['wrong']} wrong, {e['missed']} missed, bonus {e['bonus']}{', time out' if e['expired'] else ''}")
        if a.shots:
            made = shots(browser, src, spec, a.shots, tmp)
            print(f"INFO  {len(made)} screenshots in {a.shots} for the visual reviewer")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    fails = list(dict.fromkeys(fails))
    report["fails"] = fails
    if a.report:
        os.makedirs(os.path.dirname(os.path.abspath(a.report)), exist_ok=True)
        json.dump(report, open(a.report, "w", encoding="utf-8"), indent=1)
    for f in fails:
        print(f"FAIL  {f}")
    print("-> playtest " + ("FAILED. Fix the spec or rebuild. Never edit the page or this report." if fails else "passed"))
    return 1 if fails else 0


if __name__ == "__main__":
    sys.exit(main())
