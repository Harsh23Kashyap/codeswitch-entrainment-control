"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
EVAL = "results/eval/extension-eval.json"
CLASSES = [
    ("top100_corpus", "Top-100 corpus words"),
    ("top25_corpus", "Top-25 corpus words"),
    ("top25_conv", "Top-25 words per conversation"),
    ("filled_pauses", "Filled pauses"),
    ("affirmative", "Affirmative cues"),
]
TOL = 1e-12


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def cases_from(ev):
    """Per conversation: both speakers' saved scores and the conversation-level advantage under each control.

    The conversation-level rule matches run_eval.conv_arrays: the partner score (shared by both speakers)
    minus the mean of the two speakers' control scores.
    """
    out = []
    for conv in ev["eval_conversations"]:
        recs = [r for r in ev["speakers"] if r["conv"] == conv]
        assert len(recs) == 2, f"{conv} has {len(recs)} speakers"
        speakers = [{
            "spk": r["spk"], "eshare": r["eshare"], "partner_eshare": r["partner_eshare"], "n_tokens": r["n_tokens"],
            "classes": {k: {f: r["classes"][k][f] for f in ("partner", "nonpartner_matched", "nonpartner_all", "n_nonpartner")}
                        for k, _ in CLASSES},
        } for r in recs]
        adv = {}
        for k, _ in CLASSES:
            part = recs[0]["classes"][k]["partner"]
            adv[k] = {
                "matched": part - (recs[0]["classes"][k]["nonpartner_matched"] + recs[1]["classes"][k]["nonpartner_matched"]) / 2,
                "paper": part - (recs[0]["classes"][k]["nonpartner_all"] + recs[1]["classes"][k]["nonpartner_all"]) / 2,
            }
        out.append({"conv": conv, "speakers": speakers, "adv": adv})
    return out


def check_against_saved(ev, cases):
    """The projected per-conversation advantages must average to the saved, validated conversation-level means."""
    n = len(cases)
    assert n == ev["primary"]["n"], "case count differs from the primary n"
    mean = lambda k, ctrl: sum(c["adv"][k][ctrl] for c in cases) / n
    assert abs(mean("top100_corpus", "matched") - ev["primary"]["mean"]) < TOL, "primary mean differs"
    assert abs(mean("top100_corpus", "paper") - ev["secondary"]["paper_style_advantage"]["mean"]) < TOL, "paper-style mean differs"
    for k, _ in CLASSES:
        saved = ev["secondary"]["classes"][k]
        assert abs(mean(k, "matched") - saved["conversation_level_matched_control"]["mean"]) < TOL, f"{k} matched mean differs"
        assert abs(mean(k, "paper") - saved["conversation_level_paper_control"]["mean"]) < TOL, f"{k} paper mean differs"


def build():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    ev = json.load(open(os.path.join(PKG, EVAL)))
    cases = cases_from(ev)
    check_against_saved(ev, cases)
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "display_values")} for c in claims],
        "source": {"results": EVAL, "results_sha256": sha256(os.path.join(PKG, EVAL)), "validation": "results/extension-eval-validation.json"},
        "k_match": ev["k_match"],
        "classes": [{"key": k, "label": label} for k, label in CLASSES],
        "cases": cases,
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    return data


def main():
    data = build()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), "with", len(data["cases"]), "conversations")


if __name__ == "__main__":
    main()
