import json
import os

import pytest

import run_eval
from conftest import write_cha
from prt import integrity


def make_pkg(tmp_path, seal=True):
    pkg = tmp_path / "pkg"
    (pkg / "results").mkdir(parents=True)
    (pkg / "PROTOCOL.md").write_text("synthetic protocol\n")
    if seal:
        integrity.seal(str(pkg), ["PROTOCOL.md"])
    return pkg


def make_corpus(tmp_path, n):
    corpus = tmp_path / "corpus"
    corpus.mkdir()
    for i in range(n):
        write_cha(corpus / f"conv{i}.cha", f"A{i:02d}", f"B{i:02d}", seed=i)
    return corpus


def test_refuses_without_seal(tmp_path):
    pkg = make_pkg(tmp_path, seal=False)
    with pytest.raises(run_eval.Refused, match="no seal"):
        run_eval.main(str(pkg), str(tmp_path))


def test_refuses_on_changed_sealed_file(tmp_path):
    pkg = make_pkg(tmp_path)
    (pkg / "PROTOCOL.md").write_text("edited after the seal\n")
    with pytest.raises(run_eval.Refused, match="seal check failed"):
        run_eval.main(str(pkg), str(tmp_path))


def test_refuses_to_overwrite(tmp_path):
    pkg = make_pkg(tmp_path)
    (pkg / "results" / "eval").mkdir()
    with pytest.raises(run_eval.Refused, match="overwrite"):
        run_eval.main(str(pkg), str(tmp_path))


def test_full_run_on_synthetic_corpus_then_refuses_second_run(tmp_path, monkeypatch):
    monkeypatch.setattr(run_eval, "N_DEV", 2)
    monkeypatch.setattr(run_eval, "N_EVAL", 6)
    monkeypatch.setattr(run_eval, "K_MATCH", 2)
    pkg = make_pkg(tmp_path)
    corpus = make_corpus(tmp_path, 8)
    result = run_eval.main(str(pkg), str(corpus))
    assert len(result["eval_conversations"]) == 6
    assert not set(result["eval_conversations"]) & set(result["dev_conversations_excluded"])
    saved = json.load(open(pkg / "results" / "eval" / "extension-eval.json"))
    assert saved["primary"]["n"] == 6
    assert os.path.exists(pkg / "results" / "eval" / "progress.jsonl")
    with pytest.raises(run_eval.Refused, match="overwrite"):
        run_eval.main(str(pkg), str(corpus))


def test_refuses_when_cohort_size_differs(tmp_path):
    pkg = make_pkg(tmp_path)
    corpus = make_corpus(tmp_path, 5)
    with pytest.raises(run_eval.Refused, match="cohort has 5"):
        run_eval.main(str(pkg), str(corpus))
