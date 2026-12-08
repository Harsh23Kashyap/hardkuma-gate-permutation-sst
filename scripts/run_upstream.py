"""Run the upstream SST trainer once into a fresh run directory, with a gzip receipt.

Usage: run_upstream.py <run_name> [--require-seal] [--use-test] -- <trainer args>

Without --use-test the trainer's test.txt is linked to the validation file, so the test split stays unread.
"""
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
sys.path.insert(0, os.path.join(ROOT, "toolkit"))
from prt import integrity  # noqa: E402

UPSTREAM = os.path.join(ROOT, "cache", "repos", "interpretable_predictions")
SST = os.path.join(ROOT, "cache", "datasets", "sst-ptb-trees")
GLOVE = os.path.join(ROOT, "cache", "datasets", "glove-sst-filtered-bastings", "glove.840B.300d.sst.txt")
PYTHON = os.path.join(PKG, "environment", ".venv", "bin", "python")
UPSTREAM_COMMIT = "fef61833bd22205dc2d4f77e2c0ed3f40cbe8ea6"


def main(argv):
    if "--" not in argv:
        raise SystemExit(__doc__)
    split = argv.index("--")
    head, trainer_args = argv[:split], argv[split + 1:]
    name = head[0]
    if "--require-seal" in head:
        if not os.path.exists(os.path.join(PKG, "results", "freeze.json")):
            raise SystemExit("no seal: results/freeze.json missing")
        changed = integrity.check_seal(PKG)
        if changed:
            raise SystemExit(f"seal broken: {changed}")
    run_dir = os.path.join(PKG, "results", "runs", name)
    os.makedirs(run_dir)  # raises if the run already exists
    data_dir = os.path.join(run_dir, "data", "sst")
    os.makedirs(data_dir)
    test_source = "test" if "--use-test" in head else "dev"
    for split_name, source in (("train", "train"), ("dev", "dev"), ("test", test_source)):
        os.symlink(os.path.join(SST, f"{source}.txt"), os.path.join(data_dir, f"{split_name}.txt"))
    env = {"PATH": "/usr/bin:/bin", "PYTHONPATH": UPSTREAM, "TORCH_FORCE_WEIGHTS_ONLY_LOAD": "1",
           "OMP_NUM_THREADS": "4", "HOME": run_dir}
    cmd = [PYTHON, "-m", "latent_rationale.sst.train", "--word_vectors", GLOVE,
           "--save_path", os.path.join(run_dir, "out")] + trainer_args
    integrity.append_progress(os.path.join(run_dir, "progress.jsonl"), {"event": "start", "cmd": cmd,
                                                                         "upstream_commit": UPSTREAM_COMMIT})
    receipt = integrity.run_with_receipt(cmd, os.path.join(run_dir, "receipt.json.gz"), cwd=run_dir,
                                         timeout=3600, env=env,
                                         inputs=[os.path.join(SST, f"{s}.txt") for s in ("train", "dev", test_source)] + [GLOVE])
    with integrity.open_new(os.path.join(run_dir, "train.log")) as f:
        f.write(receipt["stdout"])
        f.write("\n--- stderr ---\n")
        f.write(receipt["stderr"])
    integrity.append_progress(os.path.join(run_dir, "progress.jsonl"), {"event": "end", "returncode": receipt["returncode"],
                                                                         "seconds": receipt["seconds"]})
    return 0 if receipt["returncode"] == 0 else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
