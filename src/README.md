# src

`entrain.py`: the sealed measurement code. It parses the Bangor Miami CHAT files, builds the five word classes, computes Equation 1 for every speaker pair, and scores each speaker against the paper's control (all non-partners) and the matched control (the 5 non-partners nearest the partner's English share). It also holds the statistics helpers (`mean_ci`, `fieller_ratio`).

It is one of the 8 files sealed in `results/freeze.json`; any edit breaks the seal and the runner refuses to start. It is run through `scripts/run_eval.py`, not on its own.
