# source-audit evals

Harness: `python evals/source_audit_check.py` (98 graded checks on the checker, the scaffold, and the wiring). Judgment cases are in `cases.json`, the ones with no grader.

## Blind rounds

All rounds use the same request and source: the user asks for every error in a fictional block association cookbook to be written up for the editor. The cookbook has eight recipes and planted defects: a count mismatch, a temperature conflict, a servings conflict, a name conflict, an allergen error, and traps the book's own front matter explains. The baseline came from a fresh agent with no skill. The judge criteria were written before either product was read, with fidelity to the source first. A and B were assigned at random.

| Round | Date | Verdict | Confidence | What changed after it |
|---|---|---|---|---|
| 1 | 30 Nov 26 | Baseline won (skill lost) | 68 percent | The judge found both products accurate. The skill's report showed no record of the checks that held, missed a page that broke the book's own front matter rule, and used process labels (End 1, Governs, Kind, Status, read rendered) that meant nothing to a lay editor. Fixes: a Checked with no error part, an Assumed line, the source's own rules checked both ways, and plain labels (One place, The other, Which is right). These became standards 14 to 16. |
| 2 | 30 Nov 26 | Baseline won (skill lost) | 72 percent | Recall decided it. Gate 0 demoted a true name conflict (Lemon Bars against Lemon Squares), and the report dropped it from view. Its clean list also left recipe 7 out of a range without saying so. Fixes: a DEMOTE is now held in the report under "Also true, held for the next revision", with both ends shown (the errata hold category). A clean line may not skip a finding by leaving it out of a range. An absence end may use the header's search set. This became standard 17. |
| 3 | 30 Nov 26 | Not run to a verdict | n/a | The with-skill run was interrupted after its draft and before Gate 0. No product was judged. |

The skill has not won a blind round. It stays in place, and the next blind round should rerun step 6 and step 7 against the round 2 fixes.

In both rounds the judge marked the skill's report as more restrained and more precise in its locators. It also noted that the baseline guessed beyond the book (undercooked chicken, a pepper "carried over") and inflated one finding. The skill lost on recall and on how readable the report was for its reader, not on fidelity.
