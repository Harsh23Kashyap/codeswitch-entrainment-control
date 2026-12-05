# scripts

- `run_eval.py`: the sealed evaluation runner. It checks the seal, refuses to overwrite `results/eval/` and refuses any cohort other than 35. Usage: `environment/.venv/bin/python -B scripts/run_eval.py [package_dir] [corpus_dir]` (corpus default `../../cache/bangor-miami/unpacked/miami`, or set `MIAMI_DIR`). It ran once, and its outputs are in `results/eval/`.
- `dev_baseline.py`: the development run on the 7-conversation slice, used before the seal for the baseline and the power check. Its outputs are in `results/dev/` (the first attempt, exit 1) and `results/dev-2/` (the fixed run).
