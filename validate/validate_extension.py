"""Independent validator for the sealed extension run (own versus permuted HardKuma gates on SST test).

Written from PROTOCOL.md, the raw outputs and the SST tree format only; imports no producer module.
Recomputes the primary endpoint, every reported count and interval, checks row identity against the test
file, the split and checkpoint hashes, and runs planted corruptions that must each be rejected.

Usage: validate_extension.py <run dir> <out json>
Run with the package venv python (numpy is needed to reproduce the upstream batch sort order).
"""
import copy
import hashlib
import json
import math
import os
import re
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
TEST = os.path.join(ROOT, "cache", "datasets", "sst-ptb-trees", "test.txt")
CKPT = os.path.join(PKG, "results", "runs", "baseline-hardkuma-sel0.3-25ep", "out", "model.pt")
SPLIT_SHA = "6e54806dee95cf80cd918e7dfb3f6770f6df24bf826f289a4d1f709e1c8f6761"
CKPT_SHA = "55a0b047b9b7cbb09f1fb0ac29683252c04779d73d6968a8a53c0d2ed053c542"
N_TEST = 2210
BATCH = 25


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_split(path):
    """Sentence label is the root digit; tokens are leaves (the PTB tree format of SST)."""
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip().replace("\\", "")
            if not line:
                continue
            leaves = re.findall(r"\(([0-9]) ([^\(\)]+)\)", line)
            out.append({"label": int(line[1]), "n_tokens": len(leaves)})
    return out


def batch_orders(split):
    """Within each batch of 25, the sentence at sorted position j (descending length, numpy argsort)."""
    sorted_true, emitted = [], []
    for s in range(0, len(split), BATCH):
        mb = split[s:s + BATCH]
        lengths = np.array([e["n_tokens"] for e in mb])
        sort_idx = np.argsort(lengths)[::-1]
        rev = np.zeros(len(lengths), dtype=np.int32)
        for i, j in enumerate(sort_idx):
            rev[j] = i
        sorted_true += [s + int(k) for k in sort_idx]
        emitted += [s + int(rev[j]) for j in range(len(mb))]
    return sorted_true, emitted


def mcnemar(b, c):
    n = b + c
    if n == 0:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, j) for j in range(min(b, c) + 1)) / 2 ** n)


def endpoint(rows):
    n = len(rows)
    d = [r["own_correct"] - r["perm_correct"] for r in rows]
    mean = sum(d) / n
    b = sum(1 for x in d if x == 1)
    c = sum(1 for x in d if x == -1)
    var = sum((x - mean) ** 2 for x in d) / (n - 1)
    ci = {k: [mean - z * math.sqrt(var / n), mean + z * math.sqrt(var / n)] for k, z in (("ci95", 1.959964), ("ci90", 1.644854))}
    sel = sum(r["n_selected"] for r in rows)
    return {"n": n, "own_acc": sum(r["own_correct"] for r in rows) / n, "perm_acc": sum(r["perm_correct"] for r in rows) / n,
            "diff": mean, "b": b, "c": c, "p": mcnemar(b, c), **ci,
            "selection_rate": sel / sum(r["n_tokens"] for r in rows),
            "own_share": sum(r["own_nonneutral_selected"] for r in rows) / max(sel, 1),
            "perm_share": sum(r["perm_nonneutral_selected"] for r in rows) / max(sel, 1)}


def verdict(e):
    if e["diff"] >= 0.03 and e["p"] < 0.05:
        return "H1 supported"
    if -0.02 < e["ci90"][0] and e["ci90"][1] < 0.02:
        return "tie"
    if e["diff"] <= -0.03 and e["p"] < 0.05:
        return "opposite direction"
    return "inconclusive"


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol


def run_checks(rows, summary, analysis, split, label_rows=True):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    keys = {"label", "own_correct", "perm_correct", "n_tokens", "n_selected", "own_nonneutral_selected", "perm_nonneutral_selected"}
    add("row count equals the 2210-sentence cohort", len(rows) == N_TEST == len(split), f"{len(rows)} rows, {len(split)} in split")
    add("every row has the 7 fields and 0/1 correctness", all(set(r) == keys and r["own_correct"] in (0, 1) and r["perm_correct"] in (0, 1) for r in rows))
    n_bad = sum(1 for r in rows if not (0 <= r["own_nonneutral_selected"] <= r["n_selected"] <= r["n_tokens"]
                                        and r["perm_nonneutral_selected"] <= r["n_selected"]))
    add("selected counts within bounds (a permutation keeps the count, so perm non-neutral cannot exceed n_selected)",
        n_bad == 0, f"{n_bad} of {len(rows)} rows out of bounds")
    e = endpoint(rows)
    add("own accuracy recomputed", close(e["own_acc"], summary["own_acc"]), f"{e['own_acc']:.6f} vs {summary['own_acc']:.6f}")
    add("permuted accuracy recomputed", close(e["perm_acc"], summary["perm_acc"]), f"{e['perm_acc']:.6f} vs {summary['perm_acc']:.6f}")
    add("primary endpoint (diff) recomputed in summary and analysis", close(e["diff"], summary["diff"]) and close(e["diff"], analysis["diff"]),
        f"{e['diff']:.6f}")
    add("discordant pairs recomputed", [e["b"], e["c"]] == [summary["discordant_own_only"], summary["discordant_perm_only"]] == analysis["discordant"],
        f"{e['b']} and {e['c']}")
    add("exact McNemar p recomputed", math.isclose(e["p"], summary["mcnemar_exact_p"], rel_tol=1e-9) and math.isclose(e["p"], analysis["mcnemar_exact_p"], rel_tol=1e-9),
        f"{e['p']:.3e}")
    add("95% and 90% normal intervals recomputed (tol 1e-4)", all(close(x, y, 1e-4) for k in ("ci95", "ci90") for x, y in zip(e[k], analysis[k])),
        f"ci95 {e['ci95'][0]:.4f} to {e['ci95'][1]:.4f}")
    add("verdict recomputed from PROTOCOL.md rules", verdict(e) == analysis["verdict"], verdict(e))
    add("discordant floor of 100 met", e["b"] + e["c"] >= 100, str(e["b"] + e["c"]))
    add("selection rate recomputed", close(e["selection_rate"], summary["selection_rate"]), f"{e['selection_rate']:.6f}")
    add("non-neutral shares recomputed", close(e["own_share"], summary["own_nonneutral_share"]) and close(e["perm_share"], summary["perm_nonneutral_share"])
        and close(e["own_share"] - e["perm_share"], analysis["nonneutral_share_diff"]), f"{e['own_share'] - e['perm_share']:.6f}")
    lo, hi = analysis["nonneutral_share_diff_ci95"]
    add("mechanism verdict consistent with its interval", (lo > 0) == analysis["mechanism_supported"] and lo <= analysis["nonneutral_share_diff"] <= hi)
    add("split sha256 matches PROTOCOL.md and the file on disk", summary["split_sha256"] == SPLIT_SHA == sha(TEST))
    add("checkpoint sha256 matches PROTOCOL.md and the file on disk", summary["checkpoint_sha256"] == CKPT_SHA == sha(CKPT))
    add("split is test.txt and seed is 7", summary["split_file"] == "test.txt" and summary["seed"] == 7)
    add("token totals equal the test split", sum(r["n_tokens"] for r in rows) == sum(s["n_tokens"] for s in split))
    add("label histogram equals the test split", sorted(r["label"] for r in rows) == sorted(s["label"] for s in split))
    if label_rows:
        _, emitted = batch_orders(split)
        file_ok = all(r["label"] == s["label"] and r["n_tokens"] == s["n_tokens"] for r, s in zip(rows, split))
        n_file = sum(1 for r, s in zip(rows, split) if r["label"] == s["label"] and r["n_tokens"] == s["n_tokens"])
        add("row identity: label and n_tokens of row i equal test sentence i (PROTOCOL.md: file order)", file_ok,
            f"{n_file} of {len(rows)} rows match the file sentence at the same index")
        n_emit = sum(1 for r, k in zip(rows, emitted) if r["label"] == split[k]["label"] and r["n_tokens"] == split[k]["n_tokens"])
        add("diagnostic: rows match sentence mb[reverse_map[j]] (the misaligned order) rather than the sorted sentence", n_emit == len(rows),
            f"{n_emit} of {len(rows)}; informational, not a pass condition")
        checks[-1]["informational"] = True
    return checks


def passed(checks):
    return all(c["ok"] for c in checks if not c.get("informational"))


def main(argv):
    run_dir, out = argv[0], argv[1]
    paths = {n: os.path.join(run_dir, n) for n in ("per_sentence.jsonl", "summary.json", "analysis.json")}
    rows = [json.loads(line) for line in open(paths["per_sentence.jsonl"])]
    summary = json.load(open(paths["summary.json"]))
    analysis = json.load(open(paths["analysis.json"]))
    split = read_split(TEST)
    checks = run_checks(rows, summary, analysis, split)
    # a corruption is rejected only if it makes a check fail that passes on the untouched outputs
    base_failed = {c["name"] for c in run_checks(rows, summary, analysis, split, label_rows=False) if not c["ok"]}

    def corrupt(name, fn):
        r, s, a = copy.deepcopy(rows), copy.deepcopy(summary), copy.deepcopy(analysis)
        fn(r, s, a)
        after = {c["name"] for c in run_checks(r, s, a, split, label_rows=False) if not c["ok"]}
        new = sorted(after - base_failed)
        return {"name": name, "rejected": bool(new), "new_failing_checks": new}

    def reorder(r, s, a):  # move all perm_correct values one row down: same totals, changed pairing
        col = [x["perm_correct"] for x in r]
        for x, v in zip(r, col[-1:] + col[:-1]):
            x["perm_correct"] = v

    def score(r, s, a):
        i = next(k for k, x in enumerate(r) if x["own_correct"] == 0)
        r[i]["own_correct"] = 1

    def membership(r, s, a):
        r.pop(100)

    def flip(r, s, a):
        i = next(k for k, x in enumerate(r) if x["label"] == 0)
        r[i]["label"] = 4

    def summary_edit(r, s, a):
        s["diff"] += 0.001

    def hash_edit(r, s, a):
        s["split_sha256"] = "0" * 64

    corruptions = [corrupt("reorder: shift perm_correct by one row", reorder), corrupt("score change: one own_correct 0 to 1", score),
                   corrupt("membership change: drop row 100", membership), corrupt("label flip: one label 0 to 4", flip),
                   corrupt("summary diff edited by 0.001", summary_edit), corrupt("split hash replaced", hash_edit)]
    e = endpoint(rows)
    record = {
        "validator": "validate/validate_extension.py",
        "inputs": {os.path.relpath(p, PKG): sha(p) for p in paths.values()} | {"cache/datasets/sst-ptb-trees/test.txt": sha(TEST)},
        "passed": passed(checks) and all(c["rejected"] for c in corruptions),
        "checks": checks,
        "corruption_tests": corruptions,
        "recomputed": {"primary_endpoint": e["diff"], "own_acc": e["own_acc"], "perm_acc": e["perm_acc"],
                       "discordant": [e["b"], e["c"]], "mcnemar_exact_p": e["p"], "ci95": e["ci95"], "ci90": e["ci90"],
                       "verdict": verdict(e), "selection_rate_as_reported": e["selection_rate"],
                       "nonneutral_share_diff_as_reported": e["own_share"] - e["perm_share"]},
    }
    if os.path.exists(out):
        raise SystemExit(f"{out} exists; a validation record is never overwritten")
    with open(out, "x") as f:
        json.dump(record, f, indent=1)
    print(json.dumps({"passed": record["passed"], "failed": [c["name"] for c in checks if not c["ok"]],
                      "corruptions": corruptions}, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
