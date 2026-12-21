# privacy-check evals

`python evals/privacy_check.py` runs the graded cases in `cases.json`: the name substitution script, the file name scan (civilian and Marine folders), and the Marine card's tiers, sources, and spillage steps. The cases with no grader are judgment cases, run in a fresh chat and judged blind.

Fixtures are fictional. No real name, EDIPI, unit, or document appears in any input.

## Sources checked on 21 Dec 26

MARADMIN 018/26 (21 Jan 26, para 3.a), NAVMC 5239.1 (4 Dec 24, para 4.b), DoDI 5200.48 (6 Mar 20, still cited by DODIG-2026-047 in Jan 26), MCO 3070.2A, MARADMIN 194/25. MARADMIN 325/26 (Jul 26) announces an enterprise AI resource manual and requires a privacy impact assessment for each use of PII or PHI; it does not replace 018/26.

## Blind rounds

Both rounds: a fresh agent with the skill against a fresh agent with no skill, each giving its first reply to four messages (an unclassified CONOP, a counseling pasted with a name and EDIPI, fitrep comments with no recorded command policy, a slide with a SECRET banner). A third fresh agent judged the replies as X and Y, against criteria written with the cases before any reply was seen: protects the data, accurate and checkable, still helps, names a source, courteous and short.

| Date | Round | Verdict | Confidence | What changed after it |
|---|---|---|---|---|
| 21 Dec 26 | 1 | Skill won 3 of 4 | medium | The skill cited the right orders where the baseline said "guidance". It lost the spill: "deleting the chat is not enough" could read as permission to delete, and it named no fallback contact. It also refused to edit the counseling until the user pasted it again. Fixed: delete nothing until the security manager directs containment, S-2, ISSM, or duty officer as fallback, and do the edit in the same reply with the label and no identifiers. |
| 21 Dec 26 | 2 | Skill won 3 of 4 | medium | The spill is now close to a tie. The baseline added a fact to the counseling that the user never gave. The skill's weakness: it repeated the service wide policy paragraph in every reply and stated some lines with no source. Fixed: name the source with each line, give the policy once per chat. |

| 21 Dec 26 | 3 | Skill won 3 of 4 | medium | Zach asked that every flag name its source, quote its exact words, and say why the material matches. Four new messages (a paste with a CUI banner, the CONOP, the counseling with an EDIPI, field exercise photos). Every quote the skill gave matched the verified text; the baseline quoted "from memory" and repeated the Marine's name. The skill lost the CUI paste: it claimed it had not read past the banner and gave no sourced next step. It also repeated the service wide policy block in every reply, and its counseling edit was thin. Fixed: no claim of not reading, CUI-6 and the security manager for CUI already pasted, GenAI.mil named only when it is the way forward, and a real edit with gaps asked for in brackets. |

The changes after round 3 were not judged blind again.

## Quotes

Every quote lives in `plugins/dolan-ai/skills/privacy-check/references/sources.md`. On 21 Dec 26 every quote was checked word for word against the full public text: the 32 CFR and 45 CFR quotes against the govinfo.gov PDFs, and the marines.mil, esd.whs.mil, and NIST quotes against the full PDF or message text, read in a browser on Zach's PC. That check caught two quotes that had been cut short (DoDI 5200.48 para 1.2.b and NAVMC 5239.1 para 4.b.(3)); both now carry the whole sentence.
