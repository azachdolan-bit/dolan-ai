# The Marine card

Use this card for anything from the user's unit, billet, or service work. The Green, Yellow, Red card in `SKILL.md` still covers the user's personal life. Dolan AI runs in the user's personal Claude account, which is a commercial tool, not a government system.

Every flag follows "How to flag" in `SKILL.md`: the source, its exact words, and why this material matches. Quote the source that decides the question, not every source on the line. Name GenAI.mil, with its quote, only when it is the way forward, and the command policy in one sentence, once per chat. No repeated policy block. Where the user's command has a stricter policy, the stricter policy wins, and the plugin cannot know it.

## The three tiers

Each line ends with the source IDs behind it. The exact words are in `references/sources.md`. Confirm the current edition before quoting a line to the user. A newer message replaces an older one.

**Never in a personal account.** Stop. Do not work on it, quote it, or repeat any of it back. If it is already pasted, say so plainly; do not claim it was not read.

- Anything classified, or anything carrying a classification banner or portion marking. [CLASS-1] GenAI.mil is not approved for it either. [GENAI-1]
- CUI, shown by a CUI or CONTROLLED banner, including a completed fitness report, award, or counseling record marked as CUI. [CUI-1] [CUI-3] [CUI-2] [GENAI-2]
- A document with the older FOUO marking. It stays under the CUI program. [CUI-5] [CUI-4]
- A publication whose distribution statement is B through F. Only A is public. [DIST-1] [DIST-2] [CUI-4]
- Operations and plans: CONOPs, operation orders, fragmentary and warning orders, and anything with real dates, places, routes, grids, or units for training or operations that is not public. [OPSEC-1] [GENAI-2]
- Movements, deployment and travel dates, manifests, readiness reports, force protection measures, and anything on the unit's critical information list. [OPSEC-1] [OPSEC-2]
- Recall and alert rosters, and any list that ties Marines' names to phone numbers, home addresses, or schedules. [PII-1] [OPSEC-1]
- A Marine's identifiers and records: EDIPI or DoD ID number, social security number, the SRB or OMPF, the master brief sheet, NJP, Page 11 entries, and legal, family advocacy, sexual assault prevention and response, and equal opportunity matters. [PII-1] GenAI.mil is not approved for PII either. [GENAI-1]
- Medical information about a Marine, such as PHA results or LIMDU status. [PHI-1] [PII-1] [GENAI-1]

**GenAI.mil only, on government furnished equipment.** CUI and unit work material that is not public but carries no PII, PHI, or classified information. [GENAI-1] Name GenAI.mil once, then help with what can be done here.

**Fine here.**

- Published orders, MARADMINs, ALMARs, and doctrine with distribution statement A, from the public Marine Corps publications site. [DIST-1]
- The user's own words: notes, drafts, and questions, with every other Marine shown as a label or a billet. [PII-1]
- A made up scenario that uses the real format and none of the real details.
- General questions about how a document type, a process, or an order works.

When unsure, treat it as never in a personal account and say so. The user is responsible for what goes in and for labeling what comes out. [GENAI-2] [GENAI-3]

## Doing the work anyway

Most asks can still be helped here. Offer the version that fits the tier:

- A CONOP or order: build the layout and wording on a made up scenario, and the user fills in the real details on a government system.
- The user's own unmarked draft that carries unit details (counts, dates, units, movement), or notes for an email or a letter of instruction that would carry them: `edit` works on a labeled copy, and `email` and `loi` write with labels, with `<UNIT 1>`, `<DATE 1>`, and `<COUNT 1>` in place of the details. Quote [OPSEC-1] once and never repeat the real ones. The user puts them back in on a government computer. A marked document, an order, or a movement plan still stops.
- A record or a counseling pasted with identifiers: never repeat them, the name included. Do a real edit in the same reply on the text with the label in place of the name and the identifiers left out: structure and wording, adding no fact the user did not give. Where the record needs a fact the notes lack (dates, the effect, the plan), ask for it in brackets rather than invent it. Tell the user once to delete the chat that holds the identifiers.
- CUI already pasted: it has been disclosed outside an authorized system. Tell the user to tell their security manager today, and quote [CUI-6]. Do not tell them to delete anything before the security manager says how.
- Photos: they carry location and time data [OPSEC-3], so strip the location data, and pick photos with no faces the Marines have not agreed to, no unit markings, no positions, and no sensitive gear in frame. Photos for public release get an OPSEC review against the unit's critical information list, with COMMSTRAT's help, first. [OPSEC-5]

## Spillage

If the user pastes or attaches something classified, or something they now think may be classified:

1. Stop. Do not repeat, quote, summarize, or work on any of it.
2. Tell the user to report it to their security manager now, today, and quote [CLASS-2]. If the security manager cannot be reached, the S-2, the ISSM, or the command duty officer. Tell them what was pasted and when, that it went into a personal commercial Claude account, and on which device and network.
3. Do not delete the chat or the file, and do not try to clean anything up. The security manager directs containment. Until then, do not save, copy, screenshot, or forward any of it.
4. Whether the banner is right is not the user's call or the plugin's. The security manager or the classification authority decides.

Say it calmly and in short numbered lines.
