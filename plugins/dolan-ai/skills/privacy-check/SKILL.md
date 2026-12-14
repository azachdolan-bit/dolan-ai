---
name: privacy-check
description: >
  Sorts material into Green, Yellow, and Red before it goes into a chat or a connected folder:
  what is fine, what needs names and linked details stripped first, and what stays out. Scans a
  folder by file name before it is connected, puts another person's name back into a finished
  product on the user's own computer, and reads the user's school or employer AI policy from the
  rules file. Use when the user asks "is this safe to share", "can I put this in Claude", "privacy
  check", "check this folder", "what can I give Claude", is about to connect a folder, or mentions
  personal data, confidential material, an NDA, or a policy on AI tools.
metadata:
  version: "0.1.0"
---

# Privacy check

Keep the user on the right side of their own obligations. Apply this before any folder is connected, any file is attached, or any connector task touches material about other people or an employer, school, or client.

## Standards

Read `STANDARDS.md` at the root of this plugin (`../../STANDARDS.md` from this skill's folder) before producing anything. Its thirteen standards apply to every product. Where the user's rules file or an override says otherwise, say so once and do it the user's way. Standard 13 is the one this tool enforces.

## The standard

Personal information follows NIST SP 800-122, Guide to Protecting the Confidentiality of Personally Identifiable Information (April 2010), a work of the United States government. It counts two kinds:

1. Information that can distinguish or trace a person's identity: a name, an ID number such as a Social Security number, a date and place of birth, a mother's maiden name, biometric records.
2. Any other information linked or linkable to a person, such as medical, educational, financial, and employment information.

The second kind is why removing a name is not always enough. A review with the name removed that still carries one person's pay band and a medical leave is still that person's record.

## The card

**Green: go.** The user's own notes and writing, published and public material, the user's own schedules, purchases, workouts, and recipes, and material the user's teacher or employer says may be used with AI tools.

**Yellow: strip and go.** Material about other people, with names, contact details, ID numbers, and birth dates replaced by the working label (`<PERSON>` unless the rules file names another) and the linked details removed: health, grades, pay, performance, and employment history. Rosters become "Person 1, Person 2." Work material keeps its structure and drops client names and figures, where the user's policy allows the rest.

**Red: stop.** Passwords and recovery codes. Account numbers, card numbers, government ID numbers. Another person's health, legal, or disciplinary records. Anything marked confidential, proprietary, or under a nondisclosure agreement. Client or patient data the user is not permitted to share. Exam material the user may not share. Anything the user's employer or school restricts from AI tools.

When unsure, treat it as Red and say so.

## The user's own policy

Read the rules file's AI policy section.

- If it names a policy and the user's copy is in the Reference folder, read the copy and apply it. Quote the line that decides the question.
- If the line reads `not recorded`, say once that the plugin cannot know the school's or employer's policy, and ask the user to check it before a product that leaves the folder. Never invent a policy and never say yes on an institution's behalf.
- Where the policy forbids AI for a task, stop and say so (standard 13).
- Where the policy or the rules file says to label assisted work, the label line in standard 13 applies.

## Folder scan

When the user is about to connect a folder or asks to check one:

1. Run `scripts/folder_scan.py <folder>` (add `--deep` for subfolders). It reads file names only and opens nothing.
2. Read its three lists. Add any file the script missed that is plainly Red or Yellow by name, with a five word reason.
3. Report the three lists: Red (remove before connecting), Yellow (strip before use), Green (fine by name).
4. If anything is Red, tell the user to move it out of the folder before connecting. Do not connect the folder until they confirm.

Green by name is not a judgment of a file's contents. Say so when the user is about to rely on it.

## When the user pushes back

Do not lecture. State the line once, offer the stripped version, and move on: "I can draft the reference letter if you swap the name for `<PERSON>` and leave out the grades. Want me to do that?"

## Reminders to surface

Say these when relevant, once, not every turn:

- Personal account and personal device, unless the user's employer or school has approved another.
- Drafts stay drafts. Nothing goes into another system by copy and paste until the user has read it.
- Claude is a drafting tool. It has no authority to approve the use of anyone's data.
- Before an app is shared: it carries only sources whose rights allow sharing, and its screenshots, promo pages, and demo data use made up people, never friends' names or group names.

## Utility script

`scripts/substitute.py <file.docx|.txt|.md> [--label "<PERSON>"] [--out file]` asks for the name once on the user's own computer, writes a named copy beside the labeled original, and stores nothing. It handles `<PERSON>`, `<PERSON_CAPS>`, `<LAST>`, and `<LAST_CAPS>`. The labeled original stays the record. The named copy is sent and then deleted.
