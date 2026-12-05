"""Lexical entrainment (Nenkova, Gravano and Hirschberg 2008, Equation 1) on Bangor Miami CHAT transcripts,
with the paper's all-non-partner control and a language-mix-matched non-partner control."""
import hashlib
import math
import os
import re
from collections import Counter

import numpy as np
from scipy import stats

AFFIRMATIVE = ["alright", "gotcha", "huh", "mm-hm", "okay", "right", "uh-huh", "yeah", "yep", "yes", "yup",
               "aja", "claro", "dale", "ooh", "sí", "vale", "venga"]
FILLED = ["ah", "ahem", "ay", "eh", "ehm", "er", "hmm", "hmf", "mm", "pues", "uff", "uh", "um"]
# Explicit variants: the appendix gives only examples (uhuh and aha for uh-huh, yah for yeah, mmm for mm, errr for er).
VARIANTS = {"uhuh": "uh-huh", "uhhuh": "uh-huh", "aha": "uh-huh", "yah": "yeah", "mhm": "mm-hm", "mmhm": "mm-hm",
            "mhmm": "mm-hm", "mmhmm": "mm-hm", "ajá": "aja", "ok": "okay", "all_right": "alright", "erm": "ehm"}

BULLET = re.compile("\x15[^\x15]*\x15")
BRACKET = re.compile(r"\[[^\]]*\]")
PAUSE = re.compile(r"\(\d*\.+\d*\)")
LANG_TAG = re.compile(r"@s:([a-z&+]+)$")
OTHER_AT = re.compile(r"@[a-z:&+]*$")


def canonical(token):
    """Map a cleaned token to an appendix cue or filler when it is a listed spelling or a final-letter lengthening."""
    if token in VARIANTS:
        return VARIANTS[token]
    for word in AFFIRMATIVE + FILLED:
        if token == word:
            return word
        if len(token) > len(word) and token.startswith(word) and set(token[len(word):]) == {word[-1]}:
            return word
    return token


def parse_cha(path):
    """Return (named speakers, list of utterances); each utterance is (speaker, [(token, lang), ...])."""
    with open(path, encoding="utf-8") as f:
        raw = f.read().split("\n")
    lines = []
    for line in raw:
        if line.startswith("\t") and lines:
            lines[-1] += " " + line.strip()
        else:
            lines.append(line)
    named = []
    utterances = []
    for line in lines:
        if line.startswith("@Participants:"):
            for part in line.split(":", 1)[1].split(","):
                fields = part.split()
                if fields and not fields[0].startswith("OS"):
                    named.append(fields[0])
        elif line.startswith("*"):
            spk, text = line[1:].split(":", 1)
            utterances.append((spk.strip(), tokenize(text)))
    return named, utterances


def tokenize(text):
    text = BULLET.sub(" ", text)
    base = "spa" if re.search(r"\[- spa\]", text) else "eng"
    text = BRACKET.sub(" ", text)
    text = PAUSE.sub(" ", text)
    text = text.replace("<", " ").replace(">", " ")
    out = []
    for tok in text.split():
        if tok.startswith(("&", "+", "0")) or tok in {"xxx", "yyy", "www"}:
            continue
        lang = base
        m = LANG_TAG.search(tok)
        if m:
            tag = m.group(1)
            lang = tag if tag in ("eng", "spa") else ("und" if "&" in tag and "+" not in tag else "mix")
            tok = tok[: m.start()]
        tok = OTHER_AT.sub("", tok)
        tok = tok.replace("(", "").replace(")", "").replace(":", "").replace("^", "").lower()
        tok = re.sub(r"[.,?!;\"\u201e\u2021]+", "", tok)
        if not tok or not re.search(r"\w", tok):
            continue
        out.append((canonical(tok), lang))
    return out


def is_code_switched(tokens):
    langs = {lang for _, lang in tokens}
    return "mix" in langs or {"eng", "spa"} <= langs


def load_corpus(corpus_dir):
    """Every .cha file: {name: {"named": [...], "speakers": {spk: [(tok, lang), ...]}, "cs_utts": int}}."""
    corpus = {}
    for name in sorted(f for f in os.listdir(corpus_dir) if f.endswith(".cha")):
        named, utts = parse_cha(os.path.join(corpus_dir, name))
        speakers = {s: [] for s in named}
        cs = 0
        for spk, toks in utts:
            if spk in speakers:
                speakers[spk].extend(toks)
                cs += is_code_switched(toks)
        corpus[name[:-4]] = {"named": named, "speakers": speakers, "cs_utts": cs}
    return corpus


def dyadic_cohort(corpus):
    """Conversations with exactly two named speakers, both with at least one token, and at least one code-switched utterance."""
    return sorted(c for c, d in corpus.items()
                  if len(d["named"]) == 2 and all(d["speakers"][s] for s in d["named"]) and d["cs_utts"] > 0)


def split_dev_eval(cohort, n_dev):
    """Fixed rule: order conversations by sha256 of their name; the first n_dev form the development slice."""
    order = sorted(cohort, key=lambda c: hashlib.sha256(c.encode()).hexdigest())
    return sorted(order[:n_dev]), sorted(order[n_dev:])


def top_words(corpus, convs, n):
    counts = Counter(tok for c in convs for s in corpus[c]["named"] for tok, _ in corpus[c]["speakers"][s])
    return [w for w, _ in sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:n]]


def profile(tokens):
    return Counter(tok for tok, _ in tokens), len(tokens)


def entr(prof_a, prof_b, words):
    (ca, na), (cb, nb) = prof_a, prof_b
    return -sum(abs(ca[w] / na - cb[w] / nb) for w in words)


def english_share(tokens):
    eng = sum(1 for _, lang in tokens if lang == "eng")
    spa = sum(1 for _, lang in tokens if lang == "spa")
    return eng / (eng + spa) if eng + spa else float("nan")


def speaker_table(corpus, convs):
    rows = []
    for c in convs:
        a, b = corpus[c]["named"]
        for s, p in ((a, b), (b, a)):
            toks = corpus[c]["speakers"][s]
            rows.append({"conv": c, "spk": s, "partner": p, "tokens": toks, "prof": profile(toks), "eshare": english_share(toks)})
    return rows


def word_classes(corpus, convs, list_convs):
    """Word lists per class. 'top25_conv' is filled per target conversation in scores()."""
    top100 = top_words(corpus, list_convs, 100)
    return {"top100_corpus": top100, "top25_corpus": top100[:25], "top25_conv": None,
            "affirmative": AFFIRMATIVE, "filled_pauses": FILLED}


def scores(corpus, convs, list_convs, k_match):
    """Per speaker: partner score, mean over all non-partners (paper control), mean over the k non-partners whose
    English share is closest to the partner's (language-mix-matched control), for each word class."""
    rows = speaker_table(corpus, convs)
    classes = word_classes(corpus, convs, list_convs)
    conv_top25 = {c: top_words(corpus, [c], 25) for c in convs}
    by_key = {(r["conv"], r["spk"]): r for r in rows}
    out = []
    for r in rows:
        partner = by_key[(r["conv"], r["partner"])]
        others = [o for o in rows if o["conv"] != r["conv"]]
        dist = [abs(o["eshare"] - partner["eshare"]) for o in others]
        order = sorted(range(len(others)), key=lambda i: (dist[i], others[i]["conv"], others[i]["spk"]))
        matched = [others[i] for i in order[:k_match]]
        rec = {"conv": r["conv"], "spk": r["spk"], "eshare": r["eshare"], "partner_eshare": partner["eshare"],
               "n_tokens": r["prof"][1], "classes": {}}
        for name, words in classes.items():
            words = conv_top25[r["conv"]] if name == "top25_conv" else words
            p = entr(r["prof"], partner["prof"], words)
            np_all = [entr(r["prof"], o["prof"], words) for o in others]
            np_m = [entr(r["prof"], o["prof"], words) for o in matched]
            rec["classes"][name] = {"partner": p, "nonpartner_all": float(np.mean(np_all)),
                                    "nonpartner_all_sd": float(np.std(np_all, ddof=1)), "n_nonpartner": len(np_all),
                                    "nonpartner_matched": float(np.mean(np_m))}
        out.append(rec)
    return out


def paired_t(x, y):
    t, p = stats.ttest_rel(x, y)
    return {"t": float(t), "p_two_sided": float(p), "df": len(x) - 1, "n": len(x), "d": float(t / math.sqrt(len(x)))}


def conv_level(recs, cls, control):
    convs = sorted({r["conv"] for r in recs})
    part, ctrl = [], []
    for c in convs:
        rs = [r for r in recs if r["conv"] == c]
        part.append(rs[0]["classes"][cls]["partner"])
        ctrl.append(float(np.mean([r["classes"][cls][control] for r in rs])))
    return np.array(part), np.array(ctrl)


def entraining_conversation(recs, conv, cls, alpha=0.05):
    """A conversation entrains on a class when, for both speakers, the partner score exceeds the non-partner mean
    and a one-sided one-sample t-test of the non-partner scores against the partner score has p < alpha."""
    ok = True
    for r in (x for x in recs if x["conv"] == conv):
        c = r["classes"][cls]
        se = c["nonpartner_all_sd"] / math.sqrt(c["n_nonpartner"])
        diff = c["partner"] - c["nonpartner_all"]
        p = stats.t.sf(diff / se, c["n_nonpartner"] - 1) if se > 0 else (0.0 if diff > 0 else 1.0)
        ok = ok and diff > 0 and p < alpha
    return bool(ok)


def retained_fraction(recs, cls="top100_corpus"):
    part, ctrl_all = conv_level(recs, cls, "nonpartner_all")
    _, ctrl_m = conv_level(recs, cls, "nonpartner_matched")
    return float(np.mean(part - ctrl_m) / np.mean(part - ctrl_all)), part - ctrl_all, part - ctrl_m


def cluster_bootstrap_ratio(adv_all, adv_m, n_boot, seed):
    rng = np.random.default_rng(seed)
    n = len(adv_all)
    idx = rng.integers(0, n, size=(n_boot, n))
    num = adv_m[idx].mean(axis=1)
    den = adv_all[idx].mean(axis=1)
    ratios = num / den
    lo, hi = np.percentile(ratios, [2.5, 97.5])
    return {"lo": float(lo), "hi": float(hi), "se": float(np.std(ratios, ddof=1)), "n_boot": n_boot, "seed": seed}


def mechanism_rho(recs_rows_corpus, convs, cls_words):
    """Spearman rho between English-share distance and Equation 1 dissimilarity over all non-partner speaker pairs."""
    rows = recs_rows_corpus
    dists, dissim = [], []
    for i, a in enumerate(rows):
        for b in rows[i + 1:]:
            if a["conv"] != b["conv"]:
                dists.append(abs(a["eshare"] - b["eshare"]))
                dissim.append(-entr(a["prof"], b["prof"], cls_words))
    rho, p = stats.spearmanr(dists, dissim)
    return {"rho": float(rho), "p": float(p), "n_pairs": len(dists)}


def mean_ci(x, alpha=0.05):
    """One-sample t-test against zero with a two-sided (1 - alpha) interval for the mean."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    se = float(np.std(x, ddof=1) / math.sqrt(n))
    half = float(stats.t.ppf(1 - alpha / 2, n - 1)) * se
    t, p = stats.ttest_1samp(x, 0.0)
    return {"mean": float(np.mean(x)), "se": se, "lo": float(np.mean(x)) - half, "hi": float(np.mean(x)) + half,
            "t": float(t), "p_two_sided": float(p), "df": n - 1, "n": n, "d_z": float(np.mean(x) / np.std(x, ddof=1))}


def fieller_ratio(num, den, alpha=0.05):
    """Ratio of paired means with Fieller's interval; bounded is False when the interval is not a finite range."""
    num, den = np.asarray(num, dtype=float), np.asarray(den, dtype=float)
    n = len(num)
    m1, m2 = float(np.mean(num)), float(np.mean(den))
    v11, v22 = np.var(num, ddof=1) / n, np.var(den, ddof=1) / n
    v12 = np.cov(num, den, ddof=1)[0, 1] / n
    t = float(stats.t.ppf(1 - alpha / 2, n - 1))
    a = m2 ** 2 - t ** 2 * v22
    b = -2 * (m1 * m2 - t ** 2 * v12)
    c = m1 ** 2 - t ** 2 * v11
    disc = b * b - 4 * a * c
    out = {"ratio": m1 / m2 if m2 else float("nan"), "n": n, "bounded": bool(a > 0 and disc >= 0)}
    if out["bounded"]:
        out["lo"] = float((-b - math.sqrt(disc)) / (2 * a))
        out["hi"] = float((-b + math.sqrt(disc)) / (2 * a))
    return out
