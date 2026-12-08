"""Check a case file exported from the case bench against the bundled data.json. Exit 0 only if every field ties back.

Usage: python3 tools/check_export.py <exported.json> [<data.json>]
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CASE_FIELDS = ("index", "label", "outcome", "own_correct", "perm_correct", "n_tokens", "n_selected",
               "own_nonneutral_selected", "perm_nonneutral_selected", "redacted", "tokens")


def find_data():
    for rel in ("../dist/data.json", "../public/data.json"):
        path = os.path.join(HERE, rel)
        if os.path.exists(path):
            return path
    sys.exit("no data.json found next to this checker")


def share(k, n):
    return round(k / n, 4) if n else None


def main():
    exp = json.load(open(sys.argv[1]))
    data = json.load(open(sys.argv[2] if len(sys.argv) > 2 else find_data()))
    problems = []
    if exp.get("schema") != 1:
        problems.append("schema is not 1")
    if exp.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 does not match the bundled data")
    if exp.get("package_version") != data["package_version"]:
        problems.append("package_version differs")
    known = {c["id"] for c in data["claims"]}
    if not exp.get("claim_ids") or not set(exp["claim_ids"]) <= known:
        problems.append("claim_ids missing or not in data.json")
    cases = {c["index"]: c for c in data["cases"]}
    picked = exp.get("cases") or []
    if not picked:
        problems.append("no cases in the export")
    for case in picked:
        src = cases.get(case.get("index"))
        if src is None:
            problems.append(f"case {case.get('index')} is not in data.json")
            continue
        for k in CASE_FIELDS:
            if case.get(k) != src[k]:
                problems.append(f"case {src['index']} field {k} differs")
        if case.get("own_share") != share(src["own_nonneutral_selected"], src["n_selected"]):
            problems.append(f"case {src['index']} own_share is not recomputable")
        if case.get("shuffled_share") != share(src["perm_nonneutral_selected"], src["n_selected"]):
            problems.append(f"case {src['index']} shuffled_share is not recomputable")
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS", f"({len(picked)} cases)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
