import math

import numpy as np
from scipy import stats

import entrain as e
from conftest import write_cha


def test_tokenize_drops_codes_and_tags_language():
    toks = e.tokenize("&uh yeah boo(k) [/] <so> pero@s:spa xxx (.) okay .")
    assert toks == [("yeah", "eng"), ("book", "eng"), ("so", "eng"), ("pero", "spa"), ("okay", "eng")]


def test_spanish_base_marker():
    assert e.tokenize("[- spa] que pasa .") == [("que", "spa"), ("pasa", "spa")]


def test_canonical_variants_and_lengthening():
    assert e.canonical("mmm") == "mm"
    assert e.canonical("uhuh") == "uh-huh"
    assert e.canonical("yeahhh") == "yeah"
    assert e.canonical("table") == "table"


def test_entr_is_equation_one():
    pa = (e.Counter({"a": 2, "b": 2}), 4)
    pb = (e.Counter({"a": 1, "b": 3}), 4)
    assert math.isclose(e.entr(pa, pb, ["a", "b"]), -(0.25 + 0.25))
    assert e.entr(pa, pa, ["a", "b"]) == 0


def test_cohort_filter_and_split(tmp_path):
    write_cha(tmp_path / "c1.cha", "AAA", "BBB", 1)
    write_cha(tmp_path / "c2.cha", "CCC", "DDD", 2)
    (tmp_path / "c3.cha").write_text("@Participants:\tEEE A S\n*EEE:\tyeah .\n", encoding="utf-8")
    corpus = e.load_corpus(str(tmp_path))
    assert corpus["c1"]["named"] == ["AAA", "BBB"]
    assert e.dyadic_cohort(corpus) == ["c1", "c2"]
    dev, ev = e.split_dev_eval(["c1", "c2"], 1)
    assert sorted(dev + ev) == ["c1", "c2"] and len(dev) == 1
    assert e.split_dev_eval(["c2", "c1"], 1) == (dev, ev)


def test_mean_ci_matches_scipy():
    x = [0.3, 0.1, 0.25, -0.05, 0.2, 0.15]
    r = e.mean_ci(x)
    t, p = stats.ttest_1samp(x, 0)
    assert math.isclose(r["t"], t) and math.isclose(r["p_two_sided"], p)
    assert r["lo"] < r["mean"] < r["hi"]


def test_fieller_brackets_ratio_and_matches_contrast_inversion():
    rng = np.random.default_rng(0)
    den = rng.normal(1.0, 0.3, 40)
    num = 0.6 * den + rng.normal(0, 0.1, 40)
    r = e.fieller_ratio(num, den)
    assert r["bounded"] and r["lo"] < r["ratio"] < r["hi"]
    for bound in (r["lo"], r["hi"]):
        contrast = num - bound * den
        t = contrast.mean() / (contrast.std(ddof=1) / math.sqrt(len(contrast)))
        assert math.isclose(abs(t), stats.t.ppf(0.975, 39), rel_tol=1e-6)


def test_fieller_unbounded_when_denominator_not_significant():
    den = np.array([0.1, -0.1, 0.05, -0.04])
    num = np.array([0.05, 0.02, -0.01, 0.0])
    assert e.fieller_ratio(num, den)["bounded"] is False
