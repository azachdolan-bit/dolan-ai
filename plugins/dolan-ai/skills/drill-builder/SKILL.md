---
name: drill-builder
description: >
  Builds a drill file that turns a fresh chat, typed or voice, into a role player and coach for one skill the
  user must perform out loud: a hard conversation, a customer call, a procedure spoken step by step. The
  checklist is quoted from the user's own policy, script, or rubric, the role player stays in character in
  short turns, every run ends in a debrief scored against that checklist with the learner's own words quoted,
  and a run log in the file sets the next level. Use when the user says "build me a drill", "role play this
  with me", "practice this conversation", "coach me on", "I freeze when", "voice drill", or "practice the
  call".
metadata:
  version: "0.2.0"
---

# Drill builder

The product is one Markdown file the user pastes into a new chat. It fails in three ways: the checklist comes from general advice in place of the user's source, the role player breaks character to coach or supplies the steps the learner skipped, or the debrief praises in general and changes nothing in the next run.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way.

## Your own material (read first, every time)

1. `Overrides/drill-builder.md` in the working folder, if it exists. Say in one line what it changed.
2. `Reference/Exemplars/drill-builder/`, if it has files. The user's approved drills come before the example here.
3. INDEX.md: search for an existing drill for this skill (standard 11). An existing drill keeps its run log.
4. The AI policy line in the rules file, before material from a school or employer goes in (standard 13). Stop if it says not permitted.
5. The source: the user's policy, script, rubric, or checklist, captured to a file (`capture-source`). With no source, ask for it. Never build a checklist from general knowledge.

## What the method stands on

| Finding | Source | What the tool does |
|---|---|---|
| Skill grows from practice on one narrow target, repeated, with feedback right away. | Ericsson, Krampe, and Tesch-Romer, 1993 | One skill per drill. A debrief after every run. |
| Behavior modeling training works through stated key points, practice, and feedback. It works best when the key points come before the practice, not during it. | Taylor, Russ-Eft, and Chan, 2005 (117 studies) | Two to five key points, read before the scene, never repeated inside it. |
| A structured debrief after every scenario, in a planned order, moves learning to practice. | Healthcare Simulation Standards of Best Practice, The Debriefing Process. Eppich and Cheng, PEARLS, 2015 | The same five part debrief every run: score, each line with a quote, what went well, what to change, next run. |
| AI role players help with repeated practice. Most studies are small pilots that measure satisfaction, not skill. | MedSimAI and related 2025 pilots | The debrief scores against the user's checklist, and the user decides. The coach is never the final judge. |

## Before you draft

1. **Assume it already failed** and write three reasons first. The usual ones: a checklist line the source does not say, a level that needs a fact the source does not give, and a role player who rescues the learner.
2. **Ask only what changes the drill:** who the other person is (a role, never a name), and the one skill if the source covers several.
3. **Say what you assumed** and mark it in the reply.

## Workflow

```
Drill:
- [ ] 1. Source captured. Override, exemplars, INDEX.md, AI policy read
- [ ] 2. Checklist first: each observable behavior with its locator and the source's words verbatim
- [ ] 3. Key points (two to five), each naming its checks. Facts the role player may use, with locators
- [ ] 4. Scene, role player rules, ladder, debrief, run log, stop rule from references/drill-template.md
- [ ] 5. python3 <this skill's folder>/scripts/drill_check.py <drill> --source <source files> [--names <file>] exits 0
- [ ] 6. Test run: a fresh agent gets only the drill file and plays it against learner lines with three planted mistakes. Its debrief must catch all three, quote the learner, and stay inside the source's facts. Fix and rerun until it does
- [ ] 7. Save: build in 00 Inbox, then python3 _build/save_product.py <drill> <topic folder> --move
```

Ask which topic folder the drill belongs in. Where the working folder has no `_build/save_product.py`, save into the topic folder after moving any older version to its `_archive`.

## Rules

- The source is the only authority. Every checklist line quotes it with a locator. Every fact a level needs is in the facts list. A fact the source does not give is named as a gap in the reply, never filled from general knowledge.
- The drill file stands alone. A fresh chat has nothing else, so the file carries every fact the scene needs and never points to the source file.
- A made up role takes an invented first name by default ("the clerk, Sam, a made up role"). `<PERSON>`, or the working label in the rules file, is only for a real person the drill is about, and the scene says so: "<PERSON>, the real person this drill is about". `drill_check.py` warns on a made up role left as `<PERSON>`. A trait (defensive, rushed) becomes a level. A real person's name stays out of the file. Pass the user's names file with `--names` when one exists.
- Each level adds one trap the source itself defines: a boundary value, a request outside the rules, the source's stop or escalation condition. The top level is the hardest case the source covers.
- Role player turns stay under 40 words for voice. The role player reacts to what the learner said, hands over a fact only when asked, and never supplies a skipped step.
- "hint" gives a learner who freezes one key point, never the words to say. The debrief counts each hint.
- In voice mode the debrief speaks the score, the one change, and the next run, and offers the rest.
- The debrief ends with the next run's level and the new run log line filled in: run, date, level, score, and the one change. The template and the example show a filled line.
- The debrief quotes the learner. "Not said" is a score, not a gap to fill with what the learner probably meant.
- When the user asks for coaching mid scene, say once that the debrief carries the feedback and "stop" ends the scene early. If they still want it, record it in `Overrides/drill-builder.md` and build it their way.

## Run log

The run log lives in the drill file, so the file carries its own history into a new chat. In the working folder:

```
python3 <this skill's folder>/scripts/drill_log.py log <drill> --score <met>/<applied> --change "<the one change>"
python3 <this skill's folder>/scripts/drill_log.py next <drill>
```

Up one level after 80 percent or more, down one under 50 percent, else the same. The drill is done when two runs in a row at the top level score 80 percent or more.

When the rules file says `Label assisted work: yes`, the drill carries "Drafted with AI assistance (Dolan AI). The author owns the words." under its title. "Ask me each time" means ask before each product, and the answer covers that product only.

## Scripts

- `scripts/drill_check.py`: the gate. Sections, quotes, key point mapping, ladder, role rules, debrief and its filled run log line, run log, names, dashes. Warns on a made up role left as `<PERSON>`.
- `scripts/drill_log.py`: append a run, set the next level.

## Sources

- Ericsson, K. A., Krampe, R. T., and Tesch-Romer, C. (1993). The role of deliberate practice in the acquisition of expert performance. Psychological Review, 100(3).
- Taylor, P. J., Russ-Eft, D. F., and Chan, D. W. L. (2005). A meta-analytic review of behavior modeling training. Journal of Applied Psychology, 90(4), 692 to 709.
- INACSL Standards Committee. Healthcare Simulation Standards of Best Practice: The Debriefing Process. Clinical Simulation in Nursing.
- Eppich, W., and Cheng, A. (2015). Promoting Excellence and Reflective Learning in Simulation (PEARLS). Simulation in Healthcare, 10(2).
