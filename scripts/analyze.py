"""Endpoint and mechanism-check statistics from a per_sentence.jsonl written by ext_eval.py.

Usage: analyze.py <per_sentence.jsonl> <out json> [--require-seal]
"""
import json
import math
import os
import random
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
from prt import integrity  # noqa: E402

H1_MIN = 0.030
TIE_MARGIN = 0.020
BOOTSTRAP = 2000
SEED = 11


def paired_diff_ci(rows, z):
    d = [r["own_correct"] - r["perm_correct"] for r in rows]
    n = len(d)
    mean = sum(d) / n
    var = sum((x - mean) ** 2 for x in d) / (n - 1)
    half = z * math.sqrt(var / n)
    return mean, mean - half, mean + half


def share_diff(rows):
    sel = sum(r["n_selected"] for r in rows)
    return (sum(r["own_nonneutral_selected"] for r in rows) - sum(r["perm_nonneutral_selected"] for r in rows)) / max(sel, 1)


def bootstrap_share_ci(rows):
    rng = random.Random(SEED)
    stats = sorted(share_diff([rows[rng.randrange(len(rows))] for _ in rows]) for _ in range(BOOTSTRAP))
    return stats[int(0.025 * BOOTSTRAP)], stats[int(0.975 * BOOTSTRAP) - 1]


def verdict(mean, lo95, hi95, lo90, hi90, p):
    if mean >= H1_MIN and p < 0.05:
        return "H1 supported"
    if -TIE_MARGIN < lo90 and hi90 < TIE_MARGIN:
        return "tie (equivalence within margin)"
    if mean <= -H1_MIN and p < 0.05:
        return "opposite direction"
    return "inconclusive"


def main(argv):
    if "--require-seal" in argv:
        if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
            raise SystemExit("no seal: results/freeze.json missing")
        changed = integrity.check_seal(PKG)
        if changed:
            raise SystemExit(f"seal broken: {changed}")
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from ext_eval import mcnemar_exact
    with open(argv[0]) as f:
        rows = [json.loads(line) for line in f]
    mean, lo95, hi95 = paired_diff_ci(rows, 1.959964)
    _, lo90, hi90 = paired_diff_ci(rows, 1.644854)
    b = sum(1 for r in rows if r["own_correct"] and not r["perm_correct"])
    c = sum(1 for r in rows if r["perm_correct"] and not r["own_correct"])
    p = mcnemar_exact(b, c)
    s_lo, s_hi = bootstrap_share_ci(rows)
    out = {"n": len(rows), "diff": mean, "ci95": [lo95, hi95], "ci90": [lo90, hi90], "discordant": [b, c],
           "mcnemar_exact_p": p, "verdict": verdict(mean, lo95, hi95, lo90, hi90, p),
           "nonneutral_share_diff": share_diff(rows), "nonneutral_share_diff_ci95": [s_lo, s_hi],
           "mechanism_supported": s_lo > 0}
    with integrity.open_new(argv[1]) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
