"""Sealed evaluation run (PROTOCOL.md): the 28 evaluation conversations, language-mix-matched control.

Usage: python scripts/run_eval.py [package_dir] [corpus_dir]
Refuses to start when the seal in results/freeze.json is missing or broken, and refuses to overwrite results/eval/.
"""
import json
import os
import platform
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG_DEFAULT = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG_DEFAULT, "src"))
sys.path.insert(0, os.path.join(PKG_DEFAULT, "..", "..", "toolkit"))

import entrain as e  # noqa: E402
from prt import integrity  # noqa: E402

N_DEV = 7
N_EVAL = 28
K_MATCH = 5
ALPHA = 0.05
PRIMARY_CLASS = "top100_corpus"
CLASSES = ["top100_corpus", "top25_corpus", "top25_conv", "filled_pauses", "affirmative"]


class Refused(Exception):
    pass


def preflight(pkg, out_dir):
    if not os.path.exists(os.path.join(pkg, "results", "freeze.json")):
        raise Refused("no seal: results/freeze.json is missing")
    broken = integrity.check_seal(pkg)
    if broken:
        raise Refused("seal check failed: " + "; ".join(broken))
    if os.path.exists(out_dir):
        raise Refused(f"refusing to overwrite existing results in {out_dir}")


def conv_arrays(recs, cls):
    part, ctrl_all = e.conv_level(recs, cls, "nonpartner_all")
    _, ctrl_m = e.conv_level(recs, cls, "nonpartner_matched")
    return part - ctrl_all, part - ctrl_m, ctrl_m - ctrl_all


def analyse(corpus, ev):
    recs = e.scores(corpus, ev, list(corpus), K_MATCH)
    adv_all, adv_m, gap = conv_arrays(recs, PRIMARY_CLASS)
    out = {
        "primary": {"endpoint": "mean over conversations of partner minus matched non-partner score, top-100 corpus words",
                    **e.mean_ci(adv_m, ALPHA)},
        "secondary": {
            "paper_style_advantage": e.mean_ci(adv_all, ALPHA),
            "control_gap_matched_minus_all": e.mean_ci(gap, ALPHA),
            "retained_fraction_R": e.fieller_ratio(adv_m, adv_all, ALPHA),
            "classes": {},
        },
    }
    for cls in CLASSES:
        part = [r["classes"][cls]["partner"] for r in recs]
        ctrl = [r["classes"][cls]["nonpartner_all"] for r in recs]
        ctrl_m = [r["classes"][cls]["nonpartner_matched"] for r in recs]
        a_all, a_m, _ = conv_arrays(recs, cls)
        out["secondary"]["classes"][cls] = {
            "speaker_level_paper_control": e.paired_t(part, ctrl),
            "speaker_level_matched_control": e.paired_t(part, ctrl_m),
            "conversation_level_paper_control": e.mean_ci(a_all, ALPHA),
            "conversation_level_matched_control": e.mean_ci(a_m, ALPHA),
            "conversations_entraining": int(sum(e.entraining_conversation(recs, c, cls) for c in ev)),
        }
    rows = e.speaker_table(corpus, ev)
    out["mechanism"] = e.mechanism_rho(rows, ev, e.top_words(corpus, list(corpus), 100))
    out["eshare_partner_spearman"] = float(e.stats.spearmanr([r["eshare"] for r in recs],
                                                             [r["partner_eshare"] for r in recs])[0])
    out["speakers"] = recs
    return out


def main(pkg=PKG_DEFAULT, corpus_dir=None):
    corpus_dir = corpus_dir or os.environ.get(
        "MIAMI_DIR", os.path.join(pkg, "..", "..", "cache", "bangor-miami", "unpacked", "miami"))
    out_dir = os.path.join(pkg, "results", "eval")
    preflight(pkg, out_dir)
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    started = time.time()
    integrity.append_progress(progress, {"event": "start", "time": started})
    corpus = e.load_corpus(corpus_dir)
    cohort = e.dyadic_cohort(corpus)
    dev, ev = e.split_dev_eval(cohort, N_DEV)
    if len(cohort) != N_DEV + N_EVAL:
        raise Refused(f"cohort has {len(cohort)} conversations, the protocol fixed {N_DEV + N_EVAL}")
    integrity.append_progress(progress, {"event": "cohort", "n_cohort": len(cohort), "n_eval": len(ev)})
    result = {"slice": "evaluation", "eval_conversations": ev, "dev_conversations_excluded": dev, "k_match": K_MATCH,
              **analyse(corpus, ev)}
    result["runtime_seconds"] = round(time.time() - started, 2)
    result["python"] = platform.python_version()
    result["numpy"] = np.__version__
    with integrity.open_new(os.path.join(out_dir, "extension-eval.json"), "x") as f:
        json.dump(result, f, indent=1)
    integrity.append_progress(progress, {"event": "done", "seconds": result["runtime_seconds"]})
    print(json.dumps({"primary": result["primary"], "mechanism": result["mechanism"],
                      "R": result["secondary"]["retained_fraction_R"]}, indent=1))
    return result


if __name__ == "__main__":
    try:
        main(*sys.argv[1:3])
    except Refused as exc:
        print(f"refused: {exc}", file=sys.stderr)
        sys.exit(2)
