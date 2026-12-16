# naval-letter evals

`python evals/naval_letter_check.py` runs the graded cases in `cases.json` against the skill's scripts: the build, Gate 2a (`qc_letter.py`), Gate 2b (`measure_pdf.py`, with pdftotext and with pypdf), and `endorsement_check.py`. The page cases need LibreOffice or Microsoft Word to render. Without one they print SKIP and the harness exits 1. The two cases with no grader are judgment cases, run in a fresh chat and judged blind.

Fixtures are fictional: a training officer's request for range time (`inputs/letter_spec.json`) and three endorsements on a supply chief's special liberty request. The one name in `endorsement_bad.json` is invented and exists to be caught.

## Blind rounds

Not yet run.
