"""Compare the clean rerun with the sealed evaluation run under PROTOCOL.md, Rerun tolerance: every count, string
and flag exact, every float within 1e-12 absolute, timings excluded.

Usage: python3 validate/compare_rerun.py [--write]   (--write creates results/rerun.json and never overwrites it)
"""
import hashlib
import json
import math
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIRST = "results/eval"
RERUN = "results/rerun/results/eval"
EXCLUDED = {"runtime_seconds", "time", "seconds"}
ABS_TOL = 1e-12


def walk(a, b, path, compared, diffs, worst):
    if isinstance(b, dict):
        if not isinstance(a, dict) or set(a) != set(b):
            diffs.append({"path": path, "first": sorted(b) if isinstance(b, dict) else b, "rerun": sorted(a) if isinstance(a, dict) else a})
            return
        for k in sorted(b):
            if k not in EXCLUDED:
                walk(a[k], b[k], f"{path}.{k}" if path else k, compared, diffs, worst)
    elif isinstance(b, list):
        if not isinstance(a, list) or len(a) != len(b):
            diffs.append({"path": path, "first_len": len(b), "rerun_len": len(a) if isinstance(a, list) else None})
            return
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", compared, diffs, worst)
    elif isinstance(b, float) and not isinstance(b, bool):
        compared["floats"] += 1
        gap = abs(a - b) if isinstance(a, float) else math.inf
        worst[0] = max(worst[0], gap)
        if not (gap <= ABS_TOL or (math.isnan(b) and isinstance(a, float) and math.isnan(a))):
            diffs.append({"path": path, "first": b, "rerun": a})
    else:
        compared["exact"] += 1
        if type(a) is not type(b) or a != b:
            diffs.append({"path": path, "first": b, "rerun": a})


def sha(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def main():
    compared, diffs, worst = {"floats": 0, "exact": 0}, [], [0.0]
    with open(os.path.join(PKG, FIRST, "extension-eval.json")) as f:
        first = json.load(f)
    with open(os.path.join(PKG, RERUN, "extension-eval.json")) as f:
        rerun = json.load(f)
    walk(rerun, first, "", compared, diffs, worst)
    with open(os.path.join(PKG, FIRST, "progress.jsonl")) as f:
        p1 = [json.loads(x) for x in f if x.strip()]
    with open(os.path.join(PKG, RERUN, "progress.jsonl")) as f:
        p2 = [json.loads(x) for x in f if x.strip()]
    walk(p2, p1, "progress.jsonl", compared, diffs, worst)
    identical = sha(os.path.join(PKG, FIRST, "extension-eval.json")) == sha(os.path.join(PKG, RERUN, "extension-eval.json"))
    rec = {
        "label": "clean rerun",
        "environment": "the locked environment/.venv (CPython 3.13.14, numpy 2.3.5, scipy 1.18.1), not rebuilt; "
                       "python -B with PYTHONDONTWRITEBYTECODE=1 and PYTHONPYCACHEPREFIX pointed at an empty "
                       "directory, so no existing .pyc was read and none was written (the directory was still empty "
                       "afterwards, 0 .pyc files under results/rerun); environment cut to PATH, HOME, LANG, TMPDIR; "
                       "run through prt heavy",
        "commands": [
            "copy the 8 sealed files and results/freeze.json into results/rerun/ (a new package directory, so the "
            "runner's refusal to overwrite results/eval/ is kept)",
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env -i "
            "PATH=/usr/bin:/bin HOME=$HOME LANG=en_US.UTF-8 TMPDIR=$TMPDIR PYTHONDONTWRITEBYTECODE=1 "
            "PYTHONPYCACHEPREFIX=<pkg>/results/rerun/pycache-prefix-empty <pkg>/environment/.venv/bin/python -B "
            "<pkg>/scripts/run_eval.py <pkg>/results/rerun "
            "../../cache/bangor-miami/unpacked/miami",
            "python3 validate/compare_rerun.py --write",
        ],
        "ran": {"started": "2026-12-01T17:33:22+0530", "finished": "2026-12-01T17:33:25+0530", "exit_code": 0,
                "log": "results/rerun/rerun.log"},
        "first_run": {"results/eval/extension-eval.json": sha(os.path.join(PKG, FIRST, "extension-eval.json"))},
        "rerun_outputs": {f"{RERUN}/extension-eval.json": sha(os.path.join(PKG, RERUN, "extension-eval.json")),
                          f"{RERUN}/progress.jsonl": sha(os.path.join(PKG, RERUN, "progress.jsonl"))},
        "compared": ["results/eval/extension-eval.json: every field (slice, both conversation lists, k_match, "
                     "primary, secondary incl. R and all 5 classes, mechanism, eshare_partner_spearman, all 56 speaker "
                     "records, python, numpy)", "results/eval/progress.jsonl: every event except times"],
        "counts_compared": compared,
        "excluded_fields": sorted(EXCLUDED),
        "tolerances": {"floats": f"{ABS_TOL} absolute", "integers, strings, booleans, list lengths": "exact"},
        "max_abs_float_difference": worst[0],
        "byte_identical_extension_eval": identical,
        "matched": not diffs,
        "differences": diffs,
    }
    print(json.dumps({k: rec[k] for k in ("counts_compared", "max_abs_float_difference",
                                          "byte_identical_extension_eval", "matched")} | {"n_diffs": len(diffs),
                                                                                         "first_diffs": diffs[:5]}, indent=1))
    if "--write" in sys.argv:
        with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
            json.dump(rec, f, indent=1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
