"""Separately implemented validation of the sealed evaluation run (PROTOCOL.md, Validation scope).

Parses the raw Bangor Miami .cha files with its own code, recomputes every per-speaker score, both controls,
the primary endpoint, the secondary measures and every reported count, compares them with the saved outputs,
and confirms that planted corruptions of those outputs are rejected. Imports neither src/entrain.py nor
scripts/run_eval.py; scipy is used only for the t distribution.

Usage: environment/.venv/bin/python -B validate/validate_eval.py [package_dir]
"""
import copy
import hashlib
import json
import math
import os
import re
import sys
import tarfile
from collections import Counter

from scipy.stats import t as t_dist

PKG = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
ARCHIVE = os.path.join(ROOT, "cache", "bangor-miami", "miami_chats.tar.gz")
CHA_DIR = os.path.join(ROOT, "cache", "bangor-miami", "unpacked", "miami")
ARCHIVE_SHA = "74b744585a69869b1f81ca80b2f486b201113ec48b3be68b8197615521bece68"
DEV_NAMES = ["herring11", "herring15", "herring17", "sastre10", "sastre4", "sastre8", "zeledon6"]
N_DEV, N_EVAL, K = 7, 28, 5
CLASS_NAMES = ["top100_corpus", "top25_corpus", "top25_conv", "filled_pauses", "affirmative"]
REL_TOL, ABS_TOL = 1e-9, 1e-15

# Appendix lists and spellings as fixed by PROTOCOL.md (Methods), written out again here.
CUES = ["alright", "gotcha", "huh", "mm-hm", "okay", "right", "uh-huh", "yeah", "yep", "yes", "yup",
        "aja", "claro", "dale", "ooh", "s\u00ed", "vale", "venga"]
FILLERS = ["ah", "ahem", "ay", "eh", "ehm", "er", "hmm", "hmf", "mm", "pues", "uff", "uh", "um"]
SPELLINGS = {"uhuh": "uh-huh", "uhhuh": "uh-huh", "aha": "uh-huh", "yah": "yeah", "mhm": "mm-hm",
             "mmhm": "mm-hm", "mhmm": "mm-hm", "mmhmm": "mm-hm", "aj\u00e1": "aja", "ok": "okay",
             "all_right": "alright", "erm": "ehm"}


def norm(w):
    if w in SPELLINGS:
        return SPELLINGS[w]
    for base in CUES + FILLERS:
        tail = w[len(base):]
        if w == base or (w.startswith(base) and tail and set(tail) == {base[-1]}):
            return base
    return w


def words_of(text):
    text = re.sub("\x15[^\x15]*\x15", " ", text)
    default = "spa" if "[- spa]" in text else "eng"
    text = re.sub(r"\[[^\]]*\]", " ", text)
    text = re.sub(r"\(\d*\.+\d*\)", " ", text)
    text = text.replace("<", " ").replace(">", " ")
    out = []
    for raw in text.split():
        if raw[0] in "&+0" or raw in ("xxx", "yyy", "www"):
            continue
        lang = default
        tag = re.search(r"@s:([a-z&+]+)$", raw)
        if tag:
            code = tag.group(1)
            if code in ("eng", "spa"):
                lang = code
            elif "&" in code and "+" not in code:
                lang = "und"
            else:
                lang = "mix"
            raw = raw[:tag.start()]
        raw = re.sub(r"@[a-z:&+]*$", "", raw)
        for ch in "():^":
            raw = raw.replace(ch, "")
        w = re.sub("[.,?!;\"\u201e\u2021]+", "", raw.lower())
        if w and re.search(r"\w", w):
            out.append((norm(w), lang))
    return out


def read_cha(path):
    with open(path, encoding="utf-8") as f:
        physical = f.read().split("\n")
    logical = []
    for line in physical:
        if line.startswith("\t") and logical:
            logical[-1] += " " + line.strip()
        else:
            logical.append(line)
    named, turns = [], []
    for line in logical:
        if line.startswith("@Participants:"):
            for entry in line[len("@Participants:"):].split(","):
                parts = entry.split()
                if parts and not parts[0].startswith("OS"):
                    named.append(parts[0])
        elif line.startswith("*"):
            code, _, text = line[1:].partition(":")
            turns.append((code.strip(), words_of(text)))
    return named, turns


def load(cha_dir):
    corpus = {}
    for fname in sorted(os.listdir(cha_dir)):
        if not fname.endswith(".cha"):
            continue
        named, turns = read_cha(os.path.join(cha_dir, fname))
        toks = {s: [] for s in named}
        n_cs = 0
        for code, ws in turns:
            if code in toks:
                toks[code] += ws
                langs = {lang for _, lang in ws}
                n_cs += ("mix" in langs) or ({"eng", "spa"} <= langs)
        corpus[fname[:-4]] = (named, toks, n_cs)
    return corpus


def ranked(counter, n):
    return [w for w, _ in sorted(counter.items(), key=lambda kv: (-kv[1], kv[0]))][:n]


def eq1(a, b, words):
    (ca, na), (cb, nb) = a, b
    return -sum(abs(ca[w] / na - cb[w] / nb) for w in words)


def eng_share(tokens):
    e = sum(lang == "eng" for _, lang in tokens)
    s = sum(lang == "spa" for _, lang in tokens)
    return e / (e + s) if e + s else float("nan")


def mean(x):
    return math.fsum(x) / len(x)


def sd(x):
    m = mean(x)
    return math.sqrt(math.fsum((v - m) ** 2 for v in x) / (len(x) - 1))


def one_sample(x):
    n, m, s = len(x), mean(x), sd(x)
    se = s / math.sqrt(n)
    half = float(t_dist.ppf(0.975, n - 1)) * se
    tt = m / se
    return {"mean": m, "se": se, "lo": m - half, "hi": m + half, "t": tt,
            "p_two_sided": float(2 * t_dist.sf(abs(tt), n - 1)), "df": n - 1, "n": n, "d_z": m / s}


def paired(x, y):
    r = one_sample([a - b for a, b in zip(x, y)])
    return {"t": r["t"], "p_two_sided": r["p_two_sided"], "df": r["df"], "n": r["n"], "d": r["t"] / math.sqrt(r["n"])}


def ranks(x):
    order = sorted(range(len(x)), key=lambda i: x[i])
    r = [0.0] * len(x)
    i = 0
    while i < len(x):
        j = i
        while j + 1 < len(x) and x[order[j + 1]] == x[order[i]]:
            j += 1
        for k in range(i, j + 1):
            r[order[k]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(x, y):
    rx, ry = ranks(x), ranks(y)
    mx, my = mean(rx), mean(ry)
    sxy = math.fsum((a - mx) * (b - my) for a, b in zip(rx, ry))
    rho = sxy / math.sqrt(math.fsum((a - mx) ** 2 for a in rx) * math.fsum((b - my) ** 2 for b in ry))
    n = len(x)
    tt = rho * math.sqrt((n - 2) / (1 - rho * rho))
    return rho, float(2 * t_dist.sf(abs(tt), n - 2))


def fieller(num, den):
    n = len(num)
    m1, m2 = mean(num), mean(den)
    v11 = sd(num) ** 2 / n
    v22 = sd(den) ** 2 / n
    v12 = math.fsum((a - m1) * (b - m2) for a, b in zip(num, den)) / (n - 1) / n
    q = float(t_dist.ppf(0.975, n - 1)) ** 2
    a, b, c = m2 * m2 - q * v22, -2 * (m1 * m2 - q * v12), m1 * m1 - q * v11
    disc = b * b - 4 * a * c
    out = {"ratio": m1 / m2, "n": n, "bounded": bool(a > 0 and disc >= 0)}
    if out["bounded"]:
        out["lo"] = (-b - math.sqrt(disc)) / (2 * a)
        out["hi"] = (-b + math.sqrt(disc)) / (2 * a)
    return out


def recompute(corpus):
    cohort = sorted(c for c, (named, toks, n_cs) in corpus.items()
                    if len(named) == 2 and all(toks[s] for s in named) and n_cs > 0)
    by_hash = sorted(cohort, key=lambda c: hashlib.sha256(c.encode()).hexdigest())
    dev, ev = sorted(by_hash[:N_DEV]), sorted(by_hash[N_DEV:])
    top100 = ranked(Counter(w for _, toks, _ in corpus.values() for ts in toks.values() for w, _ in ts), 100)
    lists = {"top100_corpus": top100, "top25_corpus": top100[:25], "affirmative": CUES, "filled_pauses": FILLERS}
    conv_top = {c: ranked(Counter(w for ts in corpus[c][1].values() for w, _ in ts), 25) for c in ev}
    spk = []
    for c in ev:
        named, toks, _ = corpus[c]
        for s, p in ((named[0], named[1]), (named[1], named[0])):
            spk.append({"conv": c, "spk": s, "partner": p, "share": eng_share(toks[s]),
                        "prof": (Counter(w for w, _ in toks[s]), len(toks[s]))})
    key = {(r["conv"], r["spk"]): r for r in spk}
    recs = {}
    for r in spk:
        mate = key[(r["conv"], r["partner"])]
        pool = [o for o in spk if o["conv"] != r["conv"]]
        near = sorted(pool, key=lambda o: (abs(o["share"] - mate["share"]), o["conv"], o["spk"]))[:K]
        cls = {}
        for name in CLASS_NAMES:
            words = conv_top[r["conv"]] if name == "top25_conv" else lists[name]
            allv = [eq1(r["prof"], o["prof"], words) for o in pool]
            cls[name] = {"partner": eq1(r["prof"], mate["prof"], words), "nonpartner_all": mean(allv),
                         "nonpartner_all_sd": sd(allv), "n_nonpartner": len(allv),
                         "nonpartner_matched": mean([eq1(r["prof"], o["prof"], words) for o in near])}
        recs[(r["conv"], r["spk"])] = {"eshare": r["share"], "partner_eshare": mate["share"],
                                       "n_tokens": r["prof"][1], "classes": cls}
    dists, dissim = [], []
    for i, a in enumerate(spk):
        for b in spk[i + 1:]:
            if a["conv"] != b["conv"]:
                dists.append(abs(a["share"] - b["share"]))
                dissim.append(-eq1(a["prof"], b["prof"], top100))
    rho, p = spearman(dists, dissim)
    order = [(r["conv"], r["spk"]) for r in spk]
    return {"cohort": cohort, "dev": dev, "eval": ev, "order": order, "recs": recs,
            "mechanism": {"rho": rho, "p": p, "n_pairs": len(dists)},
            "eshare_partner_spearman": spearman([recs[k]["eshare"] for k in order],
                                                [recs[k]["partner_eshare"] for k in order])[0]}


def conv_series(records, convs, cls, control):
    """Per conversation: partner score and the mean of the two speakers' control scores, from a list of records."""
    part, ctrl = [], []
    for c in convs:
        rs = [r for r in records if r["conv"] == c]
        part.append(rs[0]["classes"][cls]["partner"])
        ctrl.append(mean([r["classes"][cls][control] for r in rs]))
    return part, ctrl


def entrains(records, conv, cls):
    ok = True
    for r in (x for x in records if x["conv"] == conv):
        c = r["classes"][cls]
        se = c["nonpartner_all_sd"] / math.sqrt(c["n_nonpartner"])
        diff = c["partner"] - c["nonpartner_all"]
        p = float(t_dist.sf(diff / se, c["n_nonpartner"] - 1)) if se > 0 else (0.0 if diff > 0 else 1.0)
        ok = ok and diff > 0 and p < 0.05
    return ok


def summaries(records, convs):
    """Every reported statistic, computed from per-speaker records (saved or recomputed)."""
    part, m_ctrl = conv_series(records, convs, "top100_corpus", "nonpartner_matched")
    _, a_ctrl = conv_series(records, convs, "top100_corpus", "nonpartner_all")
    adv_m = [p - c for p, c in zip(part, m_ctrl)]
    adv_a = [p - c for p, c in zip(part, a_ctrl)]
    out = {"primary": one_sample(adv_m), "positive": sum(v > 0 for v in adv_m),
           "paper_style_advantage": one_sample(adv_a),
           "control_gap_matched_minus_all": one_sample([m - a for m, a in zip(m_ctrl, a_ctrl)]),
           "retained_fraction_R": fieller(adv_m, adv_a), "classes": {}}
    for cls in CLASS_NAMES:
        pa = [r["classes"][cls]["partner"] for r in records]
        p_c, a_c = conv_series(records, convs, cls, "nonpartner_all")
        _, mc = conv_series(records, convs, cls, "nonpartner_matched")
        out["classes"][cls] = {
            "speaker_level_paper_control": paired(pa, [r["classes"][cls]["nonpartner_all"] for r in records]),
            "speaker_level_matched_control": paired(pa, [r["classes"][cls]["nonpartner_matched"] for r in records]),
            "conversation_level_paper_control": one_sample([p - c for p, c in zip(p_c, a_c)]),
            "conversation_level_matched_control": one_sample([p - c for p, c in zip(p_c, mc)]),
            "conversations_entraining": sum(entrains(records, c, cls) for c in convs)}
    return out


def same(a, b):
    if isinstance(b, bool) or isinstance(b, int) or isinstance(b, str):
        return type(a) is type(b) and a == b
    if isinstance(b, float):
        return isinstance(a, float) and math.isclose(a, b, rel_tol=REL_TOL, abs_tol=ABS_TOL)
    return False


def compare(prefix, saved, ref, bad):
    for k, v in ref.items():
        if isinstance(v, dict):
            compare(f"{prefix}.{k}", saved.get(k, {}) if isinstance(saved, dict) else {}, v, bad)
        elif not isinstance(saved, dict) or k not in saved or not same(saved[k], v):
            bad.append(f"{prefix}.{k}: saved {saved.get(k) if isinstance(saved, dict) else None!r}, expected {v!r}")


def decision(primary, paper, rho):
    if paper["lo"] <= 0 or rho <= 0:
        return "uninterpretable"
    if primary["hi"] < 0:
        return "reversal"
    return "survives matching" if primary["lo"] > 0 else "inconclusive"


def check_outputs(out, run, prog, R):
    checks = []

    def add(name, bad):
        checks.append({"name": name, "ok": not bad, "detail": "; ".join(bad[:5]) if bad else "all match"})

    bad = []
    if len(R["cohort"]) != N_DEV + N_EVAL:
        bad.append(f"cohort {len(R['cohort'])}")
    if R["dev"] != DEV_NAMES:
        bad.append(f"recomputed development slice {R['dev']}")
    if out.get("dev_conversations_excluded") != R["dev"]:
        bad.append("saved development list differs")
    if out.get("eval_conversations") != R["eval"] or len(R["eval"]) != N_EVAL:
        bad.append("saved evaluation list differs")
    if out.get("k_match") != K:
        bad.append(f"k_match {out.get('k_match')}")
    cohort_ev = [e for e in prog if e.get("event") == "cohort"]
    if not cohort_ev or cohort_ev[0].get("n_cohort") != 35 or cohort_ev[0].get("n_eval") != 28:
        bad.append(f"progress cohort record {cohort_ev}")
    add("split: cohort 35, development 7 as named in PROTOCOL.md, evaluation 28, k 5", bad)

    speakers = out.get("speakers", [])
    order = [(r.get("conv"), r.get("spk")) for r in speakers]
    add("speaker records: 56 in cohort order (conversation, then participant order)",
        [] if order == R["order"] else [f"{len(order)} records; first mismatch at "
                                        f"{next((i for i, (a, b) in enumerate(zip(order, R['order'])) if a != b), min(len(order), len(R['order'])))}"])

    bad = []
    for r in speakers:
        ref = R["recs"].get((r.get("conv"), r.get("spk")))
        if ref is None:
            bad.append(f"unknown speaker {r.get('conv')}/{r.get('spk')}")
            continue
        compare(f"{r['conv']}/{r['spk']}", r, ref, bad)
    add("per-speaker partner score, paper control, matched control, sd, pool size, English shares and token "
        "counts match the raw .cha recompute (56 speakers x 5 classes)", bad)

    bad = []
    by_conv = {}
    for r in speakers:
        by_conv.setdefault(r["conv"], []).append(r)
    for c, rs in by_conv.items():
        if len(rs) != 2:
            bad.append(f"{c}: {len(rs)} speakers")
            continue
        a, b = rs
        for cls in CLASS_NAMES:
            if not same(a["classes"][cls]["partner"], b["classes"][cls]["partner"]):
                bad.append(f"{c}/{cls}: partner score not symmetric")
            for x in (a, b):
                if x["classes"][cls]["n_nonpartner"] != 2 * (N_EVAL - 1):
                    bad.append(f"{c}/{x['spk']}/{cls}: pool {x['classes'][cls]['n_nonpartner']}")
        if not (same(a["partner_eshare"], b["eshare"]) and same(b["partner_eshare"], a["eshare"])):
            bad.append(f"{c}: partner_eshare is not the partner's eshare")
    add("identities: Equation 1 partner score is symmetric within each conversation, every pool holds 54 "
        "non-partners, partner_eshare equals the partner's eshare", bad)

    convs = out.get("eval_conversations", [])
    try:
        from_saved = summaries(speakers, convs)
    except (KeyError, IndexError, ZeroDivisionError, ValueError) as exc:
        add("primary recomputed from the saved per-speaker records", [f"cannot recompute: {exc!r}"])
        return checks
    bad = []
    compare("primary", out.get("primary", {}), from_saved["primary"], bad)
    add("primary endpoint recomputed from the saved per-speaker records equals the saved primary", bad)

    ref_recs = [R["recs"][k] | {"conv": k[0], "spk": k[1]} for k in R["order"]]
    from_raw = summaries(ref_recs, R["eval"])
    bad = []
    compare("primary", out.get("primary", {}), from_raw["primary"], bad)
    for name in ("paper_style_advantage", "control_gap_matched_minus_all", "retained_fraction_R"):
        compare(f"secondary.{name}", out.get("secondary", {}).get(name, {}), from_raw[name], bad)
    compare("secondary.classes", out.get("secondary", {}).get("classes", {}), from_raw["classes"], bad)
    compare("mechanism", out.get("mechanism", {}), R["mechanism"], bad)
    if not same(out.get("eshare_partner_spearman"), R["eshare_partner_spearman"]):
        bad.append("eshare_partner_spearman differs")
    add("primary, secondary measures, entraining counts per class, mechanism rho (1,512 pairs) and the "
        "English-share Spearman match the raw recompute", bad)

    p = from_raw["primary"]
    paper = from_raw["paper_style_advantage"]
    rp = run.get("primary", {})
    expect = {"n_conversations": p["n"], "mean": p["mean"], "ci95_lo": p["lo"], "ci95_hi": p["hi"], "t": p["t"],
              "df": p["df"], "p_two_sided": p["p_two_sided"], "d_z": p["d_z"],
              "conversations_positive": from_raw["positive"], "target_met": p["lo"] > 0,
              "decision": decision(p, paper, R["mechanism"]["rho"])}
    bad = []
    compare("extension-run.primary", rp, expect, bad)
    di = rp.get("decision_inputs", {})
    if not (isinstance(di.get("paper_style_ci95"), list) and len(di["paper_style_ci95"]) == 2
            and same(di["paper_style_ci95"][0], paper["lo"]) and same(di["paper_style_ci95"][1], paper["hi"])):
        bad.append("decision_inputs.paper_style_ci95 differs")
    compare("extension-run.primary.decision_inputs", di,
            {"mechanism_rho": R["mechanism"]["rho"], "mechanism_pairs": R["mechanism"]["n_pairs"]}, bad)
    add("results/extension-run.json summary: counts, interval, decision rule from PROTOCOL.md", bad)
    return checks


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def hash_checks():
    checks = []
    got = sha(ARCHIVE)
    checks.append({"name": "input archive sha256 equals PROTOCOL.md", "ok": got == ARCHIVE_SHA, "detail": got})
    bad, n = [], 0
    with tarfile.open(ARCHIVE) as tar:
        for m in tar.getmembers():
            if m.isfile() and m.name.endswith(".cha"):
                n += 1
                local = os.path.join(CHA_DIR, os.path.basename(m.name))
                data = tar.extractfile(m).read()
                if not os.path.exists(local) or hashlib.sha256(data).hexdigest() != sha(local):
                    bad.append(os.path.basename(m.name))
    on_disk = len([f for f in os.listdir(CHA_DIR) if f.endswith(".cha")])
    checks.append({"name": "unpacked .cha files equal the archive members", "ok": not bad and n == 56 == on_disk,
                   "detail": f"{n - len(bad)} of {n} archive members match; {on_disk} .cha files on disk" +
                             (f"; differ: {bad[:5]}" if bad else "")})
    with open(os.path.join(PKG, "results", "freeze.json")) as f:
        seal = json.load(f)["files"]
    changed = [rel for rel, digest in seal.items() if sha(os.path.join(PKG, rel)) != digest]
    checks.append({"name": "sealed files match results/freeze.json", "ok": not changed,
                   "detail": f"{len(seal) - len(changed)} of {len(seal)} unchanged" + (f"; changed {changed}" if changed else "")})
    return checks


def corruptions(out, run):
    """Each yields corrupted copies of (extension-eval.json, extension-run.json); every one must be rejected."""
    def c(fn):
        o, r = copy.deepcopy(out), copy.deepcopy(run)
        fn(o, r)
        return o, r

    def swap_blocks(o, r):
        s = o["speakers"]
        s[0]["classes"], s[2]["classes"] = s[2]["classes"], s[0]["classes"]

    def reverse(o, r):
        o["speakers"].reverse()

    def bump_partner(o, r):
        o["speakers"][5]["classes"]["top100_corpus"]["partner"] += 1e-6

    def bump_primary(o, r):
        o["primary"]["mean"] += 1e-6

    def move_member(o, r):
        o["dev_conversations_excluded"] = sorted(o["dev_conversations_excluded"] + [o["eval_conversations"].pop(0)])

    def drop_speaker(o, r):
        o["speakers"].pop()

    def swap_codes(o, r):
        a, b = o["speakers"][0], o["speakers"][1]
        a["spk"], b["spk"] = b["spk"], a["spk"]

    def flip_decision(o, r):
        r["primary"]["decision"] = "inconclusive"

    return [("reorder: swap the score blocks of two speakers in different conversations", c(swap_blocks)),
            ("reorder: reverse the order of the 56 speaker records", c(reverse)),
            ("score change: one partner score on top-100 words plus 1e-6", c(bump_partner)),
            ("score change: saved primary mean plus 1e-6", c(bump_primary)),
            ("membership change: move one evaluation conversation into the development list", c(move_member)),
            ("membership change: drop one speaker record", c(drop_speaker)),
            ("label flip: swap the two speaker codes of one conversation", c(swap_codes)),
            ("label flip: decision 'survives matching' to 'inconclusive'", c(flip_decision))]


def main():
    paths = {"results/eval/extension-eval.json": None, "results/extension-run.json": None,
             "results/eval/progress.jsonl": None, "results/freeze.json": None, "PROTOCOL.md": None}
    for rel in paths:
        paths[rel] = sha(os.path.join(PKG, rel))
    paths[os.path.relpath(ARCHIVE, PKG)] = sha(ARCHIVE)
    with open(os.path.join(PKG, "results", "eval", "extension-eval.json")) as f:
        out = json.load(f)
    with open(os.path.join(PKG, "results", "extension-run.json")) as f:
        run = json.load(f)
    with open(os.path.join(PKG, "results", "eval", "progress.jsonl")) as f:
        prog = [json.loads(line) for line in f if line.strip()]
    R = recompute(load(CHA_DIR))
    checks = hash_checks() + check_outputs(out, run, prog, R)
    tests = []
    for name, (o, r) in corruptions(out, run):
        failed = [x["name"] for x in check_outputs(o, r, prog, R) if not x["ok"]]
        tests.append({"name": name, "rejected": bool(failed), "failed_checks": failed})
    ref_recs = [R["recs"][k] | {"conv": k[0], "spk": k[1]} for k in R["order"]]
    s = summaries(ref_recs, R["eval"])
    result = {"validator": "validate/validate_eval.py", "label": "separately implemented local validation",
              "inputs": paths, "passed": all(x["ok"] for x in checks) and all(t["rejected"] for t in tests),
              "tolerance": f"floats: relative {REL_TOL}, absolute {ABS_TOL}; integers, strings and lists exact",
              "scope": "all 28 evaluation conversations (56 speakers, 5 classes) recomputed from the raw .cha files; "
                       "the paper's own numbers and the acoustic, perplexity and strategy results are not checked",
              "independence": "own parser and statistics, no producer import; PROTOCOL.md defines tokens, spellings and "
                              "word lists by reference to the sealed src/entrain.py, so those rules were rewritten from "
                              "it, and a CHAT convention misread the same way in both would not be caught",
              "checks": checks, "corruption_tests": tests,
              "recomputed": {"primary_endpoint": s["primary"]["mean"], "ci95": [s["primary"]["lo"], s["primary"]["hi"]],
                             "t": s["primary"]["t"], "p_two_sided": s["primary"]["p_two_sided"],
                             "d_z": s["primary"]["d_z"], "n_conversations": s["primary"]["n"],
                             "conversations_positive": s["positive"],
                             "paper_style_ci95": [s["paper_style_advantage"]["lo"], s["paper_style_advantage"]["hi"]],
                             "R": s["retained_fraction_R"], "mechanism": R["mechanism"],
                             "conversations_entraining": {c: s["classes"][c]["conversations_entraining"] for c in CLASS_NAMES},
                             "cohort": len(R["cohort"]), "development": R["dev"]}}
    with open(os.path.join(PKG, "results", "extension-eval-validation.json"), "w") as f:
        json.dump(result, f, indent=1)
    print(json.dumps({"passed": result["passed"], "checks": [(x["name"][:60], x["ok"]) for x in checks],
                      "corruptions_rejected": f"{sum(t['rejected'] for t in tests)} of {len(tests)}",
                      "recomputed": result["recomputed"]["primary_endpoint"]}, indent=1))
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
