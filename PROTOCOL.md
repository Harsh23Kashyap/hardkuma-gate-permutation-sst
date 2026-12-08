# Protocol: does a HardKuma rationale matter for where it sits?

## Status at registration

UNRUN; locally frozen on 2026-12-05 by `prt seal` (results/freeze.json). The test split has not been read by any run (results/exposure-ledger.md). Before the seal the validation split was used for the baseline runs and for one discriminating-power check of this exact design (numbers below).

## Question

On SST, does the HardKuma classifier of Bastings, Aziz and Titov (ACL 2019) need its extractor's gates on the tokens the extractor chose, or does the same number of gates at other positions in the sentence give the same accuracy?

## Hypothesis

H1: test accuracy with the extractor's own gates exceeds accuracy with the same gate values permuted to random positions inside each sentence by at least 3.0 points, with exact McNemar p below 0.05. Mechanism: the classifier was trained only on its extractor's masks, and the paper (Figure 5) reports that the extractor prefers sentiment-bearing words, so moving the gates should remove label information. H0 (tie): the difference lies within plus or minus 2.0 points.

## Data

SST 5-class PTB trees, Hugging Face parquet conversion of stanfordnlp/sst at 8a7d55ee01d70b8ae53e0b3c66a83b2a6198c2a7, written to `cache/datasets/sst-ptb-trees/test.txt` (2210 lines, sha256 6e54806dee95cf80cd918e7dfb3f6770f6df24bf826f289a4d1f709e1c8f6761). Embeddings: the author's filtered GloVe file (sha256 d5ed7702268ebc78695cca7924b9caf8fa8805177c6fcbe63dd79436f42043a0).

## Evaluation cohort

All 2210 test sentences, in file order, sentence-level label. Rule fixed now: no sentence is dropped. The cohort is the whole test split because no smaller subset clears the precision floor (see Analysis plan: 3.0-point detection needs about 2277 sentences at the validation discordant rate). Development slice used before the seal: the 1101 validation sentences, for the baseline and the power check only.

## Methods

- Model: one HardKuma checkpoint, `results/runs/baseline-hardkuma-sel0.3-25ep/out/model.pt` (sha256 55a0b047b9b7cbb09f1fb0ac29683252c04779d73d6968a8a53c0d2ed053c542, sealed), trained before the seal by the unmodified upstream code at commit fef61833 with `--model latent --selection 0.3` and the 25-epoch default schedule; checkpoint chosen by upstream on the validation objective (iteration 7502). No retraining in this protocol.
- Arm A (own): classifier on the extractor's deterministic test-time gates z.
- Arm B (permuted): the same z values of each sentence moved to a uniformly random permutation of that sentence's non-padding positions (torch generator, seed 7), so count and gate values are identical and only positions change.
- Code: `scripts/ext_eval.py` (loads the checkpoint with `weights_only=True`, writes `per_sentence.jsonl` and `summary.json`, refuses existing output and a broken seal) and `scripts/analyze.py` (endpoint and mechanism check).
- Commands (from the toolkit folder):
  - `python3 -m prt heavy -- <pkg>/environment/.venv/bin/python <pkg>/scripts/ext_eval.py <pkg>/results/runs/baseline-hardkuma-sel0.3-25ep/out/model.pt <root>/cache/datasets/sst-ptb-trees/test.txt <pkg>/results/extension-test 7 --require-seal`
  - `<pkg>/environment/.venv/bin/python <pkg>/scripts/analyze.py <pkg>/results/extension-test/per_sentence.jsonl <pkg>/results/extension-test/analysis.json --require-seal`

## Control

Arm B is the strongest equally informed control available without retraining: it sees the same sentence, the same number of selected tokens and the same gate magnitudes as arm A, differing only in which tokens receive them. A full-text control (all gates 1) is not the comparison of interest because it changes the amount of text.

## Primary endpoint

Paired difference in test accuracy, arm A minus arm B, over the 2210 sentences. Numerical target for H1: at least 3.0 points with exact McNemar p below 0.05.

## Analysis plan

- Independent unit: the sentence (one label each); no clustering (SST sentences are scored independently; sentences from the same review are not linked in the release).
- Test: exact two-sided McNemar on the discordant pairs; 95% and 90% normal intervals on the paired difference.
- Discriminating-power check (validation, before the seal): arm A 46.59% (513 of 1101), arm B 38.33%, difference 8.27 points, discordant pairs 189 and 98 (rate 287 of 1101, 0.261), McNemar p 8.5e-8. At that discordant rate the standard error of the paired difference is 1.09 points at n = 2210, so the minimum detectable effect is 3.04 points (two-sided alpha 0.05, power 0.80), and detecting 3.0 points needs about 2277 sentences. The design can show the effect at the size seen on validation; a true effect near 3.0 points is at the edge of resolution.
- Discordant-pair floor: at least 100 discordant pairs; fewer makes the result inconclusive.
- Equivalence margin for a tie: plus or minus 2.0 points (90% interval inside the margin). Design change before the seal: the margin was 1.5 points in IDEAS.md, but at the validation discordant rate the 90% half-width at n = 2210 is 1.79 points, so a 1.5-point tie could never be shown (it would need about 3139 sentences). The margin was widened to 2.0, the smallest round value above 1.79.
- Verdict rules (in analyze.py): H1 supported if difference at least 3.0 and p below 0.05; tie if the 90% interval lies inside plus or minus 2.0; opposite direction if difference at most minus 3.0 and p below 0.05; otherwise inconclusive.
- Seeds: model fixed; permutation seed 7 for the primary result.
- Validation result is not the result: the test verdict alone answers the question.

## Secondary measures

- Mechanism check: share of selected tokens whose token label is not neutral (2), arm A minus arm B, with a 2000-sample sentence bootstrap 95% interval (seed 11). Mechanism supported if the lower bound is above 0. On validation before the seal it was 0.68 points with interval minus 0.55 to 1.89, so not supported there; if the test agrees, a positive accuracy gap needs an explanation other than a preference for sentiment-labelled words (for example position or phrase structure), and that is reported.
- Selection rate (tokens with z above 0 over non-padding tokens); validation 21.31%.
- Arm A test accuracy, compared with the paper's 45.84 at about 40% selection (descriptive only; different rate, one seed).

## Costs

CPU only, evaluation of one checkpoint on 2210 sentences, two forward passes per sentence. The validation pass of the same code (1101 sentences) ran as one heavy job inside this stage; it was not separately timed. No training, no downloads.

## Rerun tolerance

- Same checkpoint, same seed 7: per_sentence.jsonl must be identical line for line (CPU evaluation is deterministic for fixed inputs); any difference is a failure of the pipeline.
- Permutation seed 8: difference within plus or minus 2.0 points of the seed-7 difference and the same verdict class. A different verdict class at seed 8 is reported and the result is called seed-sensitive.

## Failure handling

- Runner refuses to start if the seal is missing or broken, or if the output directory exists. A crash keeps its log; a correction is written as AMENDMENT-1.md with a new output directory.
- Fewer than 100 discordant pairs: inconclusive, reported as such.
- A non-identical seed-7 rerun: the run is reported as not reproducible and no verdict is claimed.

## Validation scope

One checkpoint, one training seed, one target rate (0.3), SST only, independent gates. The result speaks to this trained model, not to HardKuma in general; other seeds, rates, the Bernoulli model and other datasets are outside scope.

## Unrun

- The extension on the test split (both commands under Methods).
- The seed-8 rerun: same commands with seed 8 and output `results/extension-test-seed8`.
- Bernoulli (REINFORCE) baseline: `python3 -m prt heavy -- python3 <pkg>/scripts/run_upstream.py baseline-bernoulli -- --model rl --sparsity <s> --coherence <c>` (penalty values not chosen; the paper's Figure 4 sweeps them).
- Additional training seeds of the HardKuma model.
