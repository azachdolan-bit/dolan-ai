# The library standard

Chosen 29 Nov 26 under the build rule that each rewritten skill is researched before it is built. The user asked for the build to run on its own while they were away, so this standard was chosen here and is recorded for their review rather than waiting for an okay.

## What the research changed

| Finding | Source | What the tool does |
|---|---|---|
| Library material kept for reference, and duplicate copies kept for convenience, are not records. The record copy stays with whoever issued it. | 44 U.S.C. 3301(a)(1)(B). NARA records management key terms | The copy on disk is a reference copy. The tool states its date and never calls it the publisher's current edition unless the publisher's own page was checked, and the register records the date of that check. |
| Document control means the revision status of each document can be identified, the current version is available where it is used, and obsolete versions are kept from unintended use and marked when they are retained. | ISO 9001:2015, clause 7.5.3, Control of documented information (cited by name) | Every hit reports its edition and its status. A superseded edition stays on disk, is reported as superseded, and is never cited as current. |
| A record is trustworthy when it is authentic, reliable, complete and unaltered, and usable, which means it can be found, retrieved, and presented. Metadata describes a record's context and management over time. | ISO 15489-1:2016, Records management, Part 1 (cited by name) | A register keeps each document's identifier, title, date of issue, status, where the copy came from, and when it was last checked. A large folder is searched through its own index, and the index is checked for files it misses. |
| Supersession is a named relationship in both directions, "replaces" and "isReplacedBy", beside "issued", the date of formal issuance. | DCMI Metadata Terms (CC BY 4.0) | The register carries `replaces` and `is_replaced_by` columns and an `issued` date, so either edition points to the other. |
| A catalog records the edition statement as the item gives it, and tells "supersedes" apart from "supersedes in part". | MARC 21 Bibliographic, fields 250, 780, and 785, Library of Congress | The edition is recorded as the document states it. An amendment, addendum, errata, or change is recorded as amending its base, never as replacing it, and the two are read together. |
| A dated reference means that edition only. An undated reference means the latest edition, including its amendments. | ISO/IEC Directives, Part 2, the clauses on dated and undated references (cited by name) | A request that names a year or date is answered from that edition only. A request with no date is answered from the latest edition on disk, read with its amendments. |
| A note cites the specific place in the source, a locator such as a page or section. | The Chicago Manual of Style, 18th edition, chapter 13 (cited by name) | Every citation names the title, the edition or date, and the locator: the section or rule number and the page. The search prints the page and the nearest heading for every match. |

**What changed from the earlier version.** The earlier version built a starter library of one government's publications from that government's download site, offered a companion plugin that downloaded the whole collection, and found a publication by its number. The research kept its core: read from the user's own folder first, say plainly when a document is not on disk, and only then go to the web. It replaced the rest. The download lists and the companion plugin are gone, because the user's own documents are the library. Added: an edition and a status on every hit, the dated and undated reference rule, amendments read with their base, the reference copy that is not the publisher's record, a register with supersession recorded both ways, use of a large folder's own index with a freshness check, and locators with the page and the heading.

## The standard

1. **Reference first.** Search the rules file's Reference folder, any `Library path:` line, and any folder the AI policy line names. A folder outside the working folder is read where it is. Nothing from it is copied into the working folder, a product, or a fixture.
2. **Every hit carries its edition and status.** The file, its edition or date as the document states it, and one status: current, superseded, amendment, canceled per the folder's own index, withdrawn per the register, or undated.
3. **Dated and undated.** A request with no date is answered from the latest edition on disk, read with its amendments. A request that names a year or date is answered from that edition only. When that edition is superseded, say so and name the newer one.
4. **Amendments travel with their base.** An amendment, addendum, errata, or change is read with the document it amends. Where they differ, the amendment governs the parts it changes.
5. **Nothing is deleted or moved.** Issued sources in Reference are never replaced, archived, renamed, or deleted. A superseded edition stays where it is and the register marks it.
6. **Not on disk is an answer.** When a document is not on disk, say "not in your Reference folder", name the folders searched, and ask for a copy. Go to the web only after that, and mark what came from the web with its address and the date read. Never answer from memory.
7. **Cite by locator.** Title, edition or date, and locator (section, clause, or rule number, and page). Quote the words verbatim. A page with no text layer is rendered and read as an image before it is quoted.
8. **A reference copy is not the publisher's record.** State the date of the copy on disk. Never call it the current edition per the publisher unless the publisher's page was checked, and record the date of that check in the register.
9. **A large folder keeps its own index.** Use it. Report files it lists that are missing, files on disk it does not list, and whether it is older than the newest file. Never rebuild it or write into it.
10. **The register.** `Reference/_library/register.csv`, one row per document: file, identifier, title, issued, status, replaces, is_replaced_by, amends, source, checked, notes. A status the script inferred is marked "inferred" until the user confirms it. A rerun keeps what the user wrote.
11. **Adding a document.** Save it under its issued title with its date or edition as the document gives it, as "(adopted 12 Mar 26)" or "(2nd edition)", from `00 Inbox` into Reference through `save_product.py`. The name never carries a version word.
12. **Policy first.** Before employer or school material goes into a session, read the rules file's AI policy line (standard 13).

## Sources

- 44 U.S.C. 3301, Definition of records. https://www.law.cornell.edu/uscode/text/44/3301
- National Archives and Records Administration, Records Management Key Terms and Acronyms. https://www.archives.gov/records-mgmt/rm-glossary-of-terms.pdf
- ISO 9001:2015, Quality management systems, Requirements, clause 7.5.3. Copyrighted. Cited by name. https://www.iso.org/standard/62085.html
- ISO 15489-1:2016, Information and documentation, Records management, Part 1: Concepts and principles. Copyrighted. Cited by name. https://www.iso.org/standard/62542.html
- DCMI Metadata Terms, Dublin Core Metadata Initiative, CC BY 4.0. https://www.dublincore.org/specifications/dublin-core/dcmi-terms/
- MARC 21 Format for Bibliographic Data, field 250 Edition Statement. https://www.loc.gov/marc/bibliographic/bd250.html
- MARC 21 field 780 Preceding Entry. https://www.loc.gov/marc/bibliographic/bd780.html
- MARC 21 field 785 Succeeding Entry. https://www.loc.gov/marc/bibliographic/bd785.html
- ISO/IEC Directives, Part 2, Principles and rules for the structure and drafting of ISO and IEC documents. Cited by name. https://www.iso.org/sites/directives/current/part2/index.xhtml
- The Chicago Manual of Style, 18th edition, chapter 13, Source Citations: Overview. Copyrighted. Cited by name. https://www.chicagomanualofstyle.org/book/ed18/part3/ch13/toc.html
