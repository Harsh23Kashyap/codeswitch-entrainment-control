# tests

13 tests on synthetic CHAT transcripts (8 in `test_entrain.py`, 5 in `test_run_eval.py`); no corpus download is needed. They cover tokenization and spelling variants, Equation 1, the cohort filter and split, the statistics helpers (`mean_ci`, the Fieller interval), the runner's refusals and one full run on a synthetic corpus.

Run from the package folder: `environment/.venv/bin/python -B -m pytest -q -p no:cacheprovider tests`.

The three files are sealed in `results/freeze.json`.
