"""Compare every field in dist/data.json back to claims.json, the validated per-sentence rows and the test trees. Exit 1 on any difference."""
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from project_data import LEAF, PKG, RUN, lower_vocab, redact, split_path  # noqa: E402

DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    rows = [json.loads(line) for line in open(os.path.join(PKG, RUN, "per_sentence.jsonl"))]
    trees = open(split_path()).read().splitlines()
    vocab = lower_vocab(trees)
    for case in data["cases"]:
        i = case["index"]
        for k, v in rows[i].items():
            if case[k] != v:
                problems.append(f"case {i} field {k} differs from per_sentence.jsonl")
        leaves = LEAF.findall(trees[i])
        if case["token_labels"] != [int(l) for l, _ in leaves] or case["tokens"] != redact([w for _, w in leaves], vocab)[0]:
            problems.append(f"case {i} tokens differ from the test tree")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the content")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['cases'])} cases, {len(data['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
