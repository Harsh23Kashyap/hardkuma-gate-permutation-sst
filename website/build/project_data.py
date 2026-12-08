"""Write public/data.json from the validated Amendment 1 test run only. Fails if that validation did not pass or an input changed."""
import hashlib
import json
import os
import re

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/amendment-1-test"
VALIDATION = "results/amendment-1-validation.json"
SPLIT = "cache/datasets/sst-ptb-trees/test.txt"
PER_GROUP = 8
LEAF = re.compile(r"\((\d) ([^()\s]+)\)")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")
PHONE = re.compile(r"\+?\d[\d\-]{6,}\d")
CLAIM_IDS = ["C1", "C2", "C3", "C6", "C7", "C9"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def split_path():
    local = os.path.join(PKG, SPLIT)
    return local if os.path.exists(local) else os.path.join(PKG, "..", "..", SPLIT)


def lower_vocab(trees):
    return {w for t in trees for _, w in LEAF.findall(t) if w.islower()}


def redact(tokens, vocab):
    """Movie reviews name actors and directors: any capitalised token after the first (except I) is replaced, and a
    first token is replaced when its lowercase form never occurs in the test split."""
    out, n = [], 0
    for i, tok in enumerate(tokens):
        cap = tok[:1].isupper() and tok != "I" and not tok.startswith("-")
        hit = EMAIL.search(tok) or PHONE.fullmatch(tok) or (cap and (i > 0 or tok.lower() not in vocab))
        out.append("[redacted]" if hit else tok)
        n += bool(hit)
    return out, n


def outcome(row):
    return {(1, 1): "both right", (1, 0): "own gates only", (0, 1): "shuffled gates only", (0, 0): "both wrong"}[(row["own_correct"], row["perm_correct"])]


def main():
    val = json.load(open(os.path.join(PKG, VALIDATION)))
    assert val["passed"] is True, f"{VALIDATION} did not pass"
    for rel, digest in val["inputs"].items():
        path = split_path() if rel == SPLIT else os.path.join(PKG, rel)
        assert sha256(path) == digest, f"{rel} changed after validation"
    disp = json.load(open(os.path.join(PKG, "results/validation-disposition.json")))
    assert "amendment-1" in json.dumps(disp), "disposition does not name the amended run"

    rows = [json.loads(line) for line in open(os.path.join(PKG, RUN, "per_sentence.jsonl"))]
    trees = open(split_path()).read().splitlines()
    assert len(rows) == len(trees) == 2210
    groups, vocab = {}, lower_vocab(trees)
    for idx, (row, tree) in enumerate(zip(rows, trees)):
        leaves = LEAF.findall(tree)
        assert len(leaves) == row["n_tokens"] and int(tree[1]) == row["label"], f"row {idx} does not match its sentence"
        tokens, n_red = redact([w for _, w in leaves], vocab)
        if not 6 <= row["n_tokens"] <= 22 or n_red > 1:
            continue
        case = {"index": idx, "tokens": tokens, "token_labels": [int(l) for l, _ in leaves], "redacted": n_red,
                "outcome": outcome(row), **row}
        groups.setdefault(case["outcome"], []).append(case)
    cases = [c for name in ("own gates only", "shuffled gates only", "both right", "both wrong") for c in groups[name][:PER_GROUP]]

    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "run": RUN, "split_sha256": val["inputs"][SPLIT],
            "claim_ids": CLAIM_IDS, "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims],
            "cases": cases}
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(cases), "cases")


if __name__ == "__main__":
    main()
