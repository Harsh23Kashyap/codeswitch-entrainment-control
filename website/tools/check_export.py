"""Check an exported case record against the site's data.json. Exit 0 when it matches, 1 otherwise.

Usage: python3 website/tools/check_export.py <export.json>
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CANDIDATES = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]
TOL = 1e-12


def load_data():
    for path in CANDIDATES:
        if os.path.exists(path):
            return json.load(open(path)), os.path.relpath(path, os.path.join(HERE, ".."))
    raise SystemExit("FAIL no data.json found next to the site")


def check(exp, data):
    problems = []
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "case", "source"):
        if key not in exp:
            problems.append(f"missing {key}")
    if problems:
        return problems
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data["data_sha256"]:
        problems.append("data.json does not match its own data_sha256")
    if exp["schema"] != 1 or exp["package_version"] != data["package_version"]:
        problems.append("schema or package version differs")
    if exp["data_sha256"] != data["data_sha256"]:
        problems.append("export was made from different data")
    known = {c["id"] for c in data["claims"]}
    if not exp["claim_ids"] or not set(exp["claim_ids"]) <= known:
        problems.append(f"unknown claim ids {sorted(set(exp['claim_ids']) - known)}")
    if exp["source"] != data["source"]:
        problems.append("source pointer differs")
    case = exp["case"]
    saved = next((c for c in data["cases"] if c["conv"] == case.get("conv")), None)
    if saved is None:
        return problems + [f"conversation {case.get('conv')} is not in data.json"]
    cls = case.get("cls")
    if cls not in {c["key"] for c in data["classes"]}:
        return problems + [f"word class {cls} is not in data.json"]
    if case.get("control") not in ("matched", "paper"):
        problems.append("control is neither matched nor paper")
    if case.get("k_match") != data["k_match"]:
        problems.append("k_match differs")
    by_spk = {s["spk"]: s for s in saved["speakers"]}
    if sorted(s["spk"] for s in case.get("speakers", [])) != sorted(by_spk):
        return problems + ["speaker codes differ"]
    for s in case["speakers"]:
        ref = by_spk[s["spk"]]
        for f in ("eshare", "partner_eshare", "n_tokens"):
            if s[f] != ref[f]:
                problems.append(f"{s['spk']} {f} differs")
        if s["scores"] != ref["classes"][cls]:
            problems.append(f"{s['spk']} scores differ")
    if case.get("advantage") != saved["adv"][cls]:
        problems.append("advantage differs from data.json")
    sc = [s["scores"] for s in case["speakers"]]
    for ctrl, field in (("matched", "nonpartner_matched"), ("paper", "nonpartner_all")):
        recomputed = sc[0]["partner"] - (sc[0][field] + sc[1][field]) / 2
        if abs(recomputed - case["advantage"][ctrl]) > TOL:
            problems.append(f"{ctrl} advantage does not follow from the speaker scores")
    return problems


def main():
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    exp = json.load(open(sys.argv[1]))
    data, where = load_data()
    problems = check(exp, data)
    for p in problems:
        print("FAIL", p)
    if problems:
        sys.exit(1)
    print(f"PASS export check: {exp['case']['conv']} {exp['case']['cls']} against {where} ({len(exp['claim_ids'])} claim ids)")


if __name__ == "__main__":
    main()
