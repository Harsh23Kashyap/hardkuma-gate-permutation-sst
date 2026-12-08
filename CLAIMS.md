# Claims

Every sentence and number for the site or email, with its evidence label and pointer. Machine-readable copy: claims.json.

## C1

On all 2210 SST test sentences, the classifier was 45.57% accurate with its extractor's own gates (1007 of 2210).

- Label: actual local execution
- Evidence: results/amendment-1-test/summary.json#/own_acc, results/amendment-1-test/summary.json#/n_sentences
- Display values: 2210, 45.57%, 1007

## C2

With the same gate values moved to random positions inside each sentence, it was 36.15% accurate (799 of 2210).

- Label: actual local execution
- Evidence: results/amendment-1-test/summary.json#/perm_acc
- Display values: 36.15%, 799, 2210

## C3

The paired difference is 9.41 points (95% interval 7.22 to 11.60); 418 sentences were right only with their own gates and 210 only with permuted gates (exact McNemar p 7.6e-17).

- Label: actual local execution
- Evidence: results/amendment-1-test/analysis.json#/diff, results/amendment-1-test/analysis.json#/ci95, results/amendment-1-test/analysis.json#/discordant, results/amendment-1-test/analysis.json#/mcnemar_exact_p
- Display values: 9.41, 95%, 7.22, 11.60, 418, 210, 7.6e-17

## C4

The protocol set H1 at a difference of at least 3.0 points with p below 0.05, so H1 is supported.

- Label: locally frozen
- Evidence: PROTOCOL.md, results/amendment-1-test/analysis.json#/verdict
- Display values: 3.0, 0.05

## C5

With permutation seed 8 the difference is 9.91 points (426 and 207 discordant), 0.50 points from seed 7 against a tolerance of 2.0.

- Label: clean rerun
- Evidence: results/amendment-1-test-seed8/analysis.json#/diff, results/amendment-1-test-seed8/analysis.json#/discordant, results/amendment-1-rerun.json#/matched
- Display values: 8, 9.91, 426, 207, 0.50, 7, 2.0

## C6

28.18% of non-padding test tokens have a gate above 0.

- Label: actual local execution
- Evidence: results/amendment-1-test/summary.json#/selection_rate
- Display values: 28.18%, 0

## C7

33.03% of tokens selected by the extractor carry a non-neutral SST token label, against 15.72% of the permuted positions; the difference is 17.31 points (bootstrap 95% interval 16.54 to 18.14).

- Label: actual local execution
- Evidence: results/amendment-1-test/summary.json#/own_nonneutral_share, results/amendment-1-test/summary.json#/perm_nonneutral_share, results/amendment-1-test/analysis.json#/nonneutral_share_diff, results/amendment-1-test/analysis.json#/nonneutral_share_diff_ci95
- Display values: 33.03%, 15.72%, 17.31, 95%, 16.54, 18.14

## C8

The first independent validation failed: output rows were written under the wrong sentence (111 of 2210 rows matched), so the first selection rate (20.95%) and mechanism check (1.25 points) are withdrawn; the primary endpoint was unaffected.

- Label: separately implemented local validation
- Evidence: results/extension-validation.json#/passed, results/validation-disposition.json, AMENDMENT-1.md
- Display values: 111, 2210, 20.95%, 1.25

## C9

The amended run passes the same validator: 2210 of 2210 rows match their test sentence and 6 of 6 planted corruptions are rejected.

- Label: separately implemented local validation
- Evidence: results/amendment-1-validation.json#/passed, results/amendment-1-validation.json#/corruption_tests
- Display values: 2210, 6

## C10

Retrained with the paper's 25 epochs, full-text validation accuracy was 45.23% (paper 46.3) and HardKuma at a 30% target was 46.59% (513 of 1101).

- Label: actual local execution
- Evidence: BASELINE_FIDELITY.md, results/runs/baseline-fulltext-25ep/train.log, results/runs/baseline-hardkuma-sel0.3-25ep/train.log
- Display values: 25, 45.23%, 46.3, 30%, 46.59%, 513, 1101

## C11

Arm A test accuracy (45.57%) is close to the paper's 45.84% for HardKuma at about 40% selected text; descriptive only.

- Label: actual local execution
- Evidence: results/amendment-1-test/summary.json#/own_acc, BASELINE_FIDELITY.md
- Display values: 45.57%, 45.84%, 40%

## C12

The Bernoulli (REINFORCE) baseline, other training seeds and a span-preserving control are unrun.

- Label: unrun
- Evidence: PROTOCOL.md
- Display values: none
