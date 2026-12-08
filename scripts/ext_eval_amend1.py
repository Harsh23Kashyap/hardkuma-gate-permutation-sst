"""AMENDMENT-1 copy of scripts/ext_eval.py (sealed, unchanged): only the sentence pairing in evaluate() differs.

Own-rationale versus permuted-rationale evaluation of a trained HardKuma SST model.

For each sentence the extractor's deterministic test-time z is computed once. The classifier is then run
twice: on z as produced, and on the same z values shuffled to random positions inside the sentence
(same token count, same multiset of gate values). Writes one JSON line per sentence and a summary.

Usage: ext_eval.py <checkpoint model.pt> <split file> <out dir> <seed> [--require-seal]
"""
import json
import math
import os
import sys

import torch

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
sys.path.insert(0, os.path.join(ROOT, "cache", "repos", "interpretable_predictions"))
from prt import integrity  # noqa: E402

GLOVE = os.path.join(ROOT, "cache", "datasets", "glove-sst-filtered-bastings", "glove.840B.300d.sst.txt")


def permute_within(z, mask, gen):
    out = torch.zeros_like(z)
    for i in range(z.size(0)):
        idx = mask[i].nonzero(as_tuple=True)[0]
        perm = idx[torch.randperm(idx.numel(), generator=gen)]
        out[i, perm] = z[i, idx]
    return out


def mcnemar_exact(b, c):
    """Two-sided exact binomial p-value on the discordant pairs b (only own right) and c (only permuted right)."""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, j) for j in range(k + 1)) / 2 ** n
    return min(1.0, 2 * tail)


def build(ckpt_path):
    from latent_rationale.sst.vocabulary import Vocabulary
    from latent_rationale.sst.util import load_glove
    from latent_rationale.sst.models.model_helpers import build_model
    ckpt = torch.load(ckpt_path, map_location="cpu", weights_only=True)
    cfg = ckpt["cfg"]
    vocab = Vocabulary()
    load_glove(GLOVE, vocab)
    i2t = ["very negative", "negative", "neutral", "positive", "very positive"]
    t2i = {t: i for i, t in enumerate(i2t)}
    model = build_model(cfg["model"], vocab, t2i, cfg)
    model.load_state_dict(ckpt["state_dict"])
    model.eval()
    return model


def evaluate(model, examples, seed):
    from latent_rationale.sst.util import get_minibatch, prepare_minibatch
    gen = torch.Generator().manual_seed(seed)
    rows = []
    for mb in get_minibatch(examples, batch_size=25, shuffle=False):
        x, targets, reverse_map = prepare_minibatch(mb, model.vocab, device=torch.device("cpu"))
        mask = x != 1
        with torch.no_grad():
            z = model.latent_model(x, mask)
            z_perm = permute_within(z, mask, gen)
            pred_own = model.classifier(x, mask, z).argmax(-1)
            pred_perm = model.classifier(x, mask, z_perm).argmax(-1)
        # AMENDMENT-1: reverse_map[i] is the sorted position of sentence i, so row j of the tensors belongs
        # to mb[i] with reverse_map[i] == j. Rows are written in file order.
        for orig, j in enumerate(reverse_map.tolist()):
            ex = mb[orig]
            n = len(ex.tokens)
            sel = (z[j, :n] > 0).tolist()
            sel_p = (z_perm[j, :n] > 0).tolist()
            labels = ex.token_labels
            rows.append({
                "label": ex.label, "own_correct": int(pred_own[j] == targets[j]),
                "perm_correct": int(pred_perm[j] == targets[j]), "n_tokens": n, "n_selected": int(sum(sel)),
                "own_nonneutral_selected": sum(1 for s, l in zip(sel, labels) if s and l != 2),
                "perm_nonneutral_selected": sum(1 for s, l in zip(sel_p, labels) if s and l != 2),
            })
    return rows


def summarize(rows):
    n = len(rows)
    own = sum(r["own_correct"] for r in rows)
    perm = sum(r["perm_correct"] for r in rows)
    b = sum(1 for r in rows if r["own_correct"] and not r["perm_correct"])
    c = sum(1 for r in rows if r["perm_correct"] and not r["own_correct"])
    sel = sum(r["n_selected"] for r in rows)
    return {
        "n_sentences": n, "own_acc": own / n, "perm_acc": perm / n, "diff": (own - perm) / n,
        "discordant_own_only": b, "discordant_perm_only": c, "mcnemar_exact_p": mcnemar_exact(b, c),
        "selection_rate": sel / sum(r["n_tokens"] for r in rows),
        "own_nonneutral_share": sum(r["own_nonneutral_selected"] for r in rows) / max(sel, 1),
        "perm_nonneutral_share": sum(r["perm_nonneutral_selected"] for r in rows) / max(sel, 1),
    }


def main(argv):
    ckpt, split_file, out_dir, seed = argv[0], argv[1], argv[2], int(argv[3])
    if "--require-seal" in argv:
        if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
            raise SystemExit("no seal: results/freeze.json missing")
        changed = integrity.check_seal(PKG)
        if changed:
            raise SystemExit(f"seal broken: {changed}")
    from latent_rationale.sst.util import sst_reader
    os.makedirs(out_dir)  # raises if the output already exists
    torch.manual_seed(seed)
    model = build(ckpt)
    rows = evaluate(model, list(sst_reader(split_file)), seed)
    with integrity.open_new(os.path.join(out_dir, "per_sentence.jsonl")) as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")
    summary = summarize(rows)
    summary.update({"checkpoint_sha256": integrity.sha256_file(ckpt), "split_file": os.path.basename(split_file),
                    "split_sha256": integrity.sha256_file(split_file), "seed": seed})
    with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
