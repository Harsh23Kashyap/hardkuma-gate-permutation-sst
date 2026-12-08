"""AMENDMENT-1 runner: as scripts/run_extension.py but with scripts/ext_eval_amend1.py. Run the two extension commands of PROTOCOL.md (Methods) with one gzip receipt each and a progress log.

Usage: run_extension.py <seed> <out name>
Receipts and progress go to results/<out name>-meta/; the evaluation output goes to results/<out name>/.
"""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
from prt import integrity  # noqa: E402

PYTHON = os.path.join(PKG, "environment", ".venv", "bin", "python")
CKPT = os.path.join(PKG, "results", "runs", "baseline-hardkuma-sel0.3-25ep", "out", "model.pt")
TEST = os.path.join(ROOT, "cache", "datasets", "sst-ptb-trees", "test.txt")


def main(argv):
    seed, name = argv[0], argv[1]
    changed = integrity.check_seal(PKG)
    if changed:
        raise SystemExit(f"seal broken: {changed}")
    out = os.path.join(PKG, "results", name)
    meta = os.path.join(PKG, "results", f"{name}-meta")
    os.makedirs(meta)  # raises if this run already exists
    progress = os.path.join(meta, "progress.jsonl")
    env = {"PATH": "/usr/bin:/bin", "TORCH_FORCE_WEIGHTS_ONLY_LOAD": "1", "OMP_NUM_THREADS": "4", "HOME": meta}
    steps = [
        ("ext_eval", [PYTHON, os.path.join(PKG, "scripts", "ext_eval_amend1.py"), CKPT, TEST, out, seed, "--require-seal"],
         [CKPT, TEST]),
        ("analyze", [PYTHON, os.path.join(PKG, "scripts", "analyze.py"), os.path.join(out, "per_sentence.jsonl"),
                     os.path.join(out, "analysis.json"), "--require-seal"], []),
    ]
    for label, cmd, inputs in steps:
        integrity.append_progress(progress, {"event": "start", "step": label, "cmd": cmd})
        rec = integrity.run_with_receipt(cmd, os.path.join(meta, f"receipt-{label}.json.gz"), cwd=PKG,
                                         timeout=3600, env=env, inputs=inputs)
        integrity.append_progress(progress, {"event": "end", "step": label, "returncode": rec["returncode"],
                                             "seconds": rec["seconds"], "timed_out": rec["timed_out"]})
        with integrity.open_new(os.path.join(meta, f"{label}.log")) as f:
            f.write(rec["stdout"] + "\n--- stderr ---\n" + rec["stderr"])
        if rec["returncode"] != 0:
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
