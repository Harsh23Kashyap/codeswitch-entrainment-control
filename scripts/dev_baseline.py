"""Pre-seal development run: baseline reproduction and discriminating-power check on the development slice only."""
import json
import os
import platform
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

import entrain as e  # noqa: E402
from prt import integrity  # noqa: E402

CORPUS = os.environ.get("MIAMI_DIR", os.path.join(PKG, "..", "..", "cache", "bangor-miami", "unpacked", "miami"))
N_DEV = 7
K_MATCH = 5
N_BOOT = 10000
SEED = 20261201
N_EVAL_PLANNED = 28
FLOOR_HALF_WIDTH = 0.20
CLASSES = ["top100_corpus", "top25_corpus", "top25_conv", "filled_pauses", "affirmative"]


def main(out_dir):
    started = time.time()
    corpus = e.load_corpus(CORPUS)
    cohort = e.dyadic_cohort(corpus)
    dev, ev = e.split_dev_eval(cohort, N_DEV)
    recs = e.scores(corpus, dev, list(corpus), K_MATCH)
    result = {"slice": "development", "dev_conversations": dev, "n_cohort": len(cohort), "n_eval_untouched": len(ev),
              "k_match": K_MATCH, "classes": {}}
    for cls in CLASSES:
        part = [r["classes"][cls]["partner"] for r in recs]
        ctrl = [r["classes"][cls]["nonpartner_all"] for r in recs]
        cp, cc = e.conv_level(recs, cls, "nonpartner_all")
        result["classes"][cls] = {
            "speaker_level": e.paired_t(part, ctrl),
            "conversation_level": e.paired_t(list(cp), list(cc)),
            "mean_partner": float(np.mean(part)), "mean_nonpartner": float(np.mean(ctrl)),
            "conversations_entraining": int(sum(e.entraining_conversation(recs, c, cls) for c in dev)),
        }
    ratio, adv_all, adv_m = e.retained_fraction(recs)
    boot = e.cluster_bootstrap_ratio(adv_all, adv_m, N_BOOT, SEED)
    projected_se = boot["se"] * np.sqrt(N_DEV / N_EVAL_PLANNED)
    rows = e.speaker_table(corpus, dev)
    result["discriminating_power"] = {
        "endpoint": "retained fraction R, top-100 corpus words, conversation level",
        "R_dev": ratio, "bootstrap_dev": boot,
        "matched_advantage_dev": e.paired_t(list(adv_m), [0.0] * len(adv_m)),
        "projected_se_at_eval": float(projected_se), "projected_half_width_at_eval": float(1.96 * projected_se),
        "floor_half_width": FLOOR_HALF_WIDTH,
        "resolves_at_eval_size": bool(1.96 * projected_se <= FLOOR_HALF_WIDTH),
        "smallest_cohort_clearing_floor": int(np.ceil(N_DEV * (1.96 * boot["se"] / FLOOR_HALF_WIDTH) ** 2)),
        "direction_all_classes": all(result["classes"][c]["mean_partner"] > result["classes"][c]["mean_nonpartner"] for c in CLASSES),
        "eshare_partner_spearman": e.stats.spearmanr([r["eshare"] for r in recs], [r["partner_eshare"] for r in recs])[0].item(),
    }
    top100 = e.top_words(corpus, list(corpus), 100)
    result["mechanism_dev"] = e.mechanism_rho(rows, dev, top100)
    result["speakers"] = [{k: v for k, v in r.items()} for r in recs]
    result["runtime_seconds"] = round(time.time() - started, 2)
    result["python"] = platform.python_version()
    result["numpy"] = np.__version__
    with integrity.open_new(os.path.join(out_dir, "baseline-dev.json"), "x") as f:
        json.dump(result, f, indent=1)
    summary = {cls: {"t_spk": round(v["speaker_level"]["t"], 2), "d_spk": round(v["speaker_level"]["d"], 2),
                     "t_conv": round(v["conversation_level"]["t"], 2), "entraining": v["conversations_entraining"]}
               for cls, v in result["classes"].items()}
    print(json.dumps({"summary": summary, "discriminating_power": result["discriminating_power"],
                      "mechanism_dev": result["mechanism_dev"], "runtime_seconds": result["runtime_seconds"]}, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "dev"))
