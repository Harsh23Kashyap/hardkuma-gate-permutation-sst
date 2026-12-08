# Feasibility

Checked 2026-12-05 on an Apple M4 Pro laptop, CPU only.

## Tools

- uv 0.11.31 (Homebrew), CPython 3.12.13 managed by uv.
- Pinned in `environment/pyproject.toml` and locked in `environment/uv.lock` (48 packages resolved): torch 2.5.1, numpy 1.26.4, pyarrow 18.1.0, matplotlib 3.9.2, tensorboard 2.18.0, pytest 8.3.4.
- Install commands used: `uv lock -p 3.12`, then `uv sync -p 3.12`, with the shared uv cache. The upstream `requirements.txt` also lists torchtext and tensorflow; the SST path imports neither, so they are not installed.
- The upstream code is not installed as a package; the runner puts the cached clone on PYTHONPATH.

## Inputs

Pinned revisions and sha256 values are in `environment/README.md`. Split sizes after conversion: 8544 train, 1101 validation, 2210 test trees, the standard SST counts. The GloVe file is 53,933,315 bytes, the size the gist lists. The original Stanford zip was not fetchable (curl exit 7, connection refused, 2026-12-05), so the trees come from the Hugging Face parquet conversion of stanfordnlp/sst; that mirror's tree text is not compared byte for byte with the Stanford zip.

## Preflight

- `pytest -q tests`: 6 passed (runner refusal without a seal, refusal to overwrite, permutation keeps gate values, exact McNemar, summary counts).
- Timing (actual local execution): full-text BiLSTM, 3 epochs of 341 iterations plus validation, 36.5 s wall time. The 25-epoch schedule of the paper is about 5 minutes for the full-text model; HardKuma runs two BiLSTMs and takes longer (timed in BASELINE_FIDELITY.md).
- Package working data: the virtual environment is the only large item (646 MB); datasets and embeddings live in the shared cache (about 55 MB).

## Risks

- One seed per configuration; the code does not set seeds, so a rerun gives a different model. The extension is an evaluation of one trained checkpoint, and its rerun tolerance is stated for re-evaluating that checkpoint.
- Upstream quirk seen in the 3-epoch logs: the Lagrange multiplier is also updated inside the evaluation loop (lambda0 rose from 0.099 to 0.174 across the final validation passes), so validation loss values depend on how often evaluation runs. Accuracy is unaffected because lambda enters only the loss, not the forward pass.
