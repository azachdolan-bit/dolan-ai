# A tool for the plugin itself

When the task is a product with a standard behind it that other Dolan AI users would want (a report an employer prescribes, a form a public agency publishes), do not build it into the plugin. Write `Proposals/<YYYY-MM-DD> <tool>.md` for the user to send on:

- The seven part shape: the standard, exemplars, an intake, the quantification ladder (action, scope, result, comparison, consequence), a voice file, a mechanical check, and a learning hook through `LEARNINGS.md`.
- The standard it would cite, by title, edition, and where the user's copy sits in Reference. A public domain standard can ship as a verbatim extract. A copyrighted one is cited by name only.
- Its evals: three cases or more on an everyday subject outside the tool's own domain, and the record of the run with no skill.

Build it in `00 Inbox` and save it with `python3 _build/save_product.py "00 Inbox/<YYYY-MM-DD> <tool>.md" "Proposals" --move`.
