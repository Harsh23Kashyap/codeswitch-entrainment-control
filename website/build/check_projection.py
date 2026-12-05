"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
import project_data  # noqa: E402

PKG = project_data.PKG
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif any(src[k] != c.get(k) for k in ("text", "label", "display_values")):
            problems.append(f"claim {c['id']} differs from claims.json")
    if {c["id"] for c in data["claims"]} != set(claims):
        problems.append("data.json does not carry every claim")
    fresh = project_data.build()
    for key in ("source", "k_match", "classes", "cases", "package_version", "schema"):
        if data.get(key) != fresh.get(key):
            problems.append(f"field {key} differs from a fresh projection of {project_data.EVAL}")
    body = json.dumps({k: v for k, v in data.items() if k != "data_sha256"}, sort_keys=True)
    if hashlib.sha256(body.encode()).hexdigest() != data.get("data_sha256"):
        problems.append("data_sha256 does not match the data")
    ev = json.load(open(os.path.join(PKG, project_data.EVAL)))
    saved = {(r["conv"], r["spk"]): r for r in ev["speakers"]}
    for case in data["cases"]:
        for s in case["speakers"]:
            r = saved.get((case["conv"], s["spk"]))
            if r is None:
                problems.append(f"{case['conv']} {s['spk']} not in the saved results")
                continue
            for f in ("eshare", "partner_eshare", "n_tokens"):
                if r[f] != s[f]:
                    problems.append(f"{case['conv']} {s['spk']} {f} differs")
            for k, vals in s["classes"].items():
                for f, v in vals.items():
                    if r["classes"][k][f] != v:
                        problems.append(f"{case['conv']} {s['spk']} {k} {f} differs")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['claims'])} claims, {len(data['cases'])} conversations)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
