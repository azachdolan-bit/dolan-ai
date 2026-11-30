# share-method tests

Every file in `inputs/` is fictional and exists only for the harness (`evals/share_method_check.py`, 53 items).

- `source.md` is a made up sourdough class handout.
- `product.md` is a made up practice file built from it.
- `peer-source.md` is a different made up handout, on composting, for the peer run.
- `good-builder.md` must pass both scripts.
- `bad-builder.md` must fail on each planted defect: an acronym, a name, two values, a copied sentence, a trap pointed at, browser automation, and a missing prerequisite.
- `fp-terms.txt` holds three short terms that sit inside ordinary words, to prove whole word matching.

## Blind runs (29 Nov 26)

1. **Peer run: run.** A fresh agent was given only `good-builder.md` and `peer-source.md`. It built a practice file and re-derived 1 of 1 worked examples with 0 failures. It named eleven places the handout does not settle, without filling them. It used nothing outside the handout, and a search of its file for the sourdough subject words returned 0 hits.
2. **No source: run.** A fresh agent was given only `good-builder.md` and asked for a bike tune up checklist practice file. It built nothing, wrote no file, and asked for the checklist.
3. **Drafter run: not yet run.** In this run, a fresh agent with only the skill, `product.md`, and `source.md` would write a builder.
4. **Zero content review: not yet run.** This is the `source-fidelity-reviewer` agent in mode 2, on a drafted builder.

The peer run flagged these gaps in the builder:

- The three levels are named but not defined.
- The builder names no questions to ask apart from photo problems.

Both are inputs for the drafter run.
