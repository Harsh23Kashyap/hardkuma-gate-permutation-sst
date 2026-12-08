# Baseline fidelity

Written 2026-12-05 before any baseline run. The authors release no trained checkpoints, logs or prediction files for SST (the repository README and tree at commit fef61833 hold code and download scripts only), so this is a short retraining on CPU, judged on the SST validation split only. The test split is not read in this stage: the runner links the trainer's test.txt to the validation file, so the "test" numbers the upstream script prints in these runs are validation numbers.

## Reported

- Paper: Bastings, Aziz, Titov, ACL 2019, Section 6.2 and Figure 4 (page 7).
- Full-text BiLSTM baseline, SST 5 classes, validation accuracy 46.3 with sigma 0.7 (Figure 4 caption shades 46.3 plus or minus 1.4). Test accuracy 47.4 plus or minus 0.8 (text).
- HardKuma at about 40% selected text: test accuracy 45.84; Bernoulli with REINFORCE at a similar rate: 42.22 (text). In Figure 4 (read from the plot, approximate) HardKuma validation points lie between about 41% and 46% for 10% to 80% selected text.
- Reported ordering checked here: full-text at or above HardKuma at a 30% target, and HardKuma at 30% well above chance (20%) and close to full text.

## Ours

- Code: upstream repository at commit fef61833, unmodified, run from the shared cache with `python -m latent_rationale.sst.train`.
- Data: SST PTB trees from the Hugging Face parquet conversion of stanfordnlp/sst (revision 8a7d55ee01d70b8ae53e0b3c66a83b2a6198c2a7), written back to one tree per line. Split sizes 8544 train, 1101 validation, 2210 test, the standard SST counts. The original Stanford zip could not be fetched (connection refused on 2026-12-05), so byte identity with it is not checked.
- Embeddings: the author's filtered GloVe 840B 300d file, 53,933,315 bytes as listed by the gist.
- Settings: code defaults (Adam, lr 0.0002, hidden 150, batch 25, dropout 0.5, weight decay 1e-5, fixed embeddings) except the schedule: 3 epochs instead of 25, one seed (the code does not set one), CPU (Apple M4 Pro), torch 2.5.1 instead of the torch 1.x of 2019.
- Runs: `baseline` (full text) and `latent` with `--selection 0.3` (HardKuma, Lagrangian target 30%). Bernoulli is not run in this stage.
- With 3 epochs the upstream loop never saves a checkpoint (it saves only after 3 epochs), so the reported validation numbers are those of the last iterate, not the best.

## Tolerance

Stated before running:

1. Full-text validation accuracy in [43.3, 49.3], that is 46.3 plus or minus 3.0. The band is wider than the paper's 2 sigma (1.4) because of the 3-epoch schedule and a single seed.
2. HardKuma measured validation selection rate (fraction of non-padding tokens with z above 0) between 0.20 and 0.40.
3. HardKuma validation accuracy at least 40.0 and at most full-text accuracy plus 1.4.

All three hold: within tolerance. Item 1 fails: the schedule is too short, rerun with more epochs before any extension. Item 2 or 3 fails: the HardKuma path is not reproduced, recorded as a discrepancy and the design is revised before the seal.

## Verdict

Filled 2026-12-05 after the runs (actual local execution, logs and gzip receipts in results/runs/<name>/).

| Run | Epochs | Wall time | Validation accuracy | Validation selection |
|---|---|---|---|---|
| baseline-fulltext-3ep | 3 | 36.5 s | 39.87 (last iterate) | 100% |
| baseline-hardkuma-sel0.3-3ep | 3 | 52.6 s | 42.23 (last iterate) | 92.86% |
| baseline-fulltext-25ep | 25 | 176.4 s | 45.23 (best validation loss, iteration 4433) | 100% |
| baseline-hardkuma-sel0.3-25ep | 25 | 259.9 s | 46.59 (best validation objective, iteration 7502) | 28.64% (upstream `selected`); 21.31% of tokens with z above 0 (own count) |

- 3-epoch runs: item 1 failed (39.87 is below 43.3) and item 2 failed (92.86% selected; the Lagrange multiplier had not yet pushed the rate toward 0.3). Following the rule stated above, the schedule was raised to the paper's 25 epochs. The failed runs are kept.
- 25-epoch runs: item 1 holds (45.23 in [43.3, 49.3]); item 2 holds on both selection counts (28.64% and 21.31% are in [0.20, 0.40]); item 3 holds (46.59 is at least 40.0 and at most 45.23 plus 1.4, which is 46.63).
- Verdict: within tolerance. One difference from the paper's ordering: here HardKuma at a 30% target is 1.36 points above the full-text model on validation, where the paper places it at or slightly below full text. The gap is inside the paper's own 2 sigma band (1.4) and comes from one seed per model, so the ordering is not resolved by these runs either way.
- The two selection numbers differ because the upstream statistic and the count used in the extension are computed differently (the upstream one comes from its z statistics helper; the extension counts tokens whose deterministic gate is above 0 over all non-padding tokens). The extension reports its own count.
- The extension evaluator reproduces the upstream validation accuracy of this checkpoint exactly (46.59, 513 of 1101 sentences), which checks that it loads the model and computes test-time gates the same way.
- Bernoulli (REINFORCE) baseline: unrun.
