# Do HardKuma rationales matter where they sit? A permutation test on SST

[Study website](https://harsh23kashyap.github.io/hardkuma-gate-permutation-sst/)

This project retrains the HardKuma rationale model of Bastings, Aziz and Titov, "Interpretable Neural Predictions with Differentiable Binary Variables" (ACL 2019, https://aclanthology.org/P19-1284.pdf) from its MIT-licensed code (https://github.com/bastings/interpretable_predictions, commit fef61833) on the Stanford Sentiment Treebank, 5 classes, and asks whether the classifier depend on the positions its extractor chose, or only on how many gates are open.

## Finding

On all 2210 SST test sentences the classifier was 45.57% accurate with its extractor's own gates (1007 of 2210). The control keeps the same gate values but moves them to random positions inside each sentence; with it the classifier was 36.15% accurate (799 of 2210). The paired difference is 9.41 points (95% interval 7.22 to 11.60), with 418 sentences right only with their own gates and 210 right only with permuted gates (exact McNemar p 7.6e-17). The target sealed in PROTOCOL.md before the test split was read was at least 3.0 points with p below 0.05, so the hypothesis is supported. A second permutation seed gives 9.91 points.

Main limit: one checkpoint, one training seed, one selection target (0.3). Random permutation also breaks contiguous spans, so the gap cannot separate "the right words" from "well-formed phrases". A span-moving control was not run.

## What was done

- Reproduced: the upstream code retrained without changes. On validation, full text reached 45.23% (paper 46.3) and HardKuma at a 30% target 46.59% (513 of 1101), within the tolerances stated before the runs (BASELINE_FIDELITY.md).
- Extended and measured: the own-gates against permuted-gates test, sealed in PROTOCOL.md before the test split was read. The first independent validation failed on a row-pairing bug that left the primary endpoint intact but broke the secondary measures; AMENDMENT-1.md fixed it and the amended run passed validation. Details in FINDINGS.md.
- The website (website/) lets a reader pick any of 32 test sentences, compare the words chosen by the model with the shuffled positions, and export a case file. In the shown words, capitalised words after the first are redacted.

## Install and run

```
cd environment && uv sync -p 3.12
.venv/bin/python -m pytest -q ../tests
```

Inputs (code, SST trees, filtered GloVe) and their sha256 values are in environment/README.md. The validator and the rerun read the SST test trees from `cache/datasets/sst-ptb-trees/test.txt` two folders above the package.

- Validator: `environment/.venv/bin/python validate/validate_extension.py results/amendment-1-test <output.json>`
- Rerun: the commands in results/amendment-1-rerun.json.
- Site: `cd website && npm ci && npm run build && npm run check`, then `npm run preview` (binds 127.0.0.1). `SITE_BASE` sets the base path.
- Export check: `python3 website/tools/check_export.py qa/exports/hardkuma-case-file.json website/dist/data.json`

## Evidence labels

Results carry the labels actual local execution, locally frozen, separately implemented local validation, clean rerun and locally QA checked. Deployment is awaiting deployment. Everything marked unrun in FINDINGS.md was not run.

## Limits

See FINDINGS.md, section Limits: one model and seed, SST only, SST taken from the Hugging Face parquet conversion (byte identity with the original Stanford zip not checked), torch 2.5.1 on CPU.

## Licenses and credits

Our code is MIT (LICENSE). Third-party code, data and design credits are in THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

This is independent work by Harsh Kashyap with AI assistance. It is not affiliated with or endorsed by the paper's authors or their institutions.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
