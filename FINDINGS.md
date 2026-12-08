# Findings

Study of Bastings, Aziz and Titov, "Interpretable Neural Predictions with Differentiable Binary Variables" (ACL 2019), HardKuma rationales on SST 5-class sentiment. One checkpoint, one training seed, CPU, run on 2026-12-05.

## Primary result

The classifier needs its gates on the tokens its extractor chose. On all 2210 SST test sentences, the classifier was 45.57% accurate with its extractor's own gates (1007 of 2210). With the same gate values moved to random positions inside each sentence (the control), it was 36.15% accurate (799 of 2210). The paired difference is 9.41 points (95% interval 7.22 to 11.60). Of the discordant pairs, 418 sentences were right only with their own gates and 210 only with permuted gates (exact McNemar p 7.6e-17). The protocol set H1 at a difference of at least 3.0 points with p below 0.05, so H1 is supported. (Evidence label: actual local execution; record results/amendment-1-test.)

Precision: 628 discordant pairs clear the protocol's floor of 100. The minimum detectable effect at n 2210 was 3.04 points before the seal, and the measured 9.41 is about three times that size.

Control at a second permutation seed: with seed 8 the difference is 9.91 points (426 and 207 discordant), 0.50 points from seed 7 against a stated tolerance of 2.0, same verdict.

## Secondary measures (redone under Amendment 1)

- Selection rate: 28.18% of non-padding test tokens have a gate above 0.
- Mechanism check: 33.03% of tokens selected by the extractor carry a non-neutral SST token label, against 15.72% of the permuted positions. The difference is 17.31 points (bootstrap 95% interval 16.54 to 18.14, 2000 sentence resamples), so the mechanism check is supported. Seed 8 gives 17.48 points (16.64 to 18.29).
- Arm A test accuracy (45.57%) is close to the paper's 45.84% for HardKuma at about 40% selected text. This is descriptive only, since the selection rate differs and there is one seed.

## Baseline

The upstream code at commit fef61833 was retrained here without changes, judged on validation only. With the paper's 25 epochs, full-text validation accuracy was 45.23% (paper 46.3) and HardKuma at a 30% target was 46.59% (513 of 1101). All three tolerance items stated before the runs held. A first 3-epoch attempt failed two of them (full text 39.87%, 92.86% of text selected) and is kept. (Evidence label: actual local execution; BASELINE_FIDELITY.md.)

## What failed

- The first independent validation of the test run failed (results/extension-validation.json, kept unedited). In scripts/ext_eval.py, each output row was written under the wrong sentence: the loop read the upstream reverse map the wrong way round. Only 111 of 2210 rows carried their own sentence's label and length, and 31 of 2210 rows showed more permuted non-neutral picks than selected tokens, which a permutation cannot produce.
- The primary endpoint did not depend on this, because correctness compared prediction and target in the same sorted order. The validator recomputed it and it matched.
- The selection rate (20.95%) and mechanism check (1.25 points) from that first run were wrong and are withdrawn. AMENDMENT-1.md, written before the amended runs, changed only that loop in a copy of the script (scripts/ext_eval_amend1.py). The amended run passes the same validator, with all 2210 rows matching their test sentence and 6 of 6 planted corruptions rejected (results/amendment-1-validation.json; label: separately implemented local validation).
- The pre-seal validation figure for the mechanism check (0.68 points, interval including 0) came from the same faulty code, so it does not compare with the amended 17.31.
- Clean rerun of the amended code: seed 7 was byte identical on 3 of 3 output files (results/amendment-1-rerun.json; label: clean rerun).

## Limits

- One trained checkpoint, one training seed, one selection target (0.3), SST only. The result describes this model, not HardKuma in general.
- Arm B keeps the count and values of the gates but changes their positions, so it also breaks phrase structure around the chosen words. The accuracy gap cannot separate "the right words" from "contiguous, well-formed spans".
- The SST files come from the Hugging Face parquet conversion of stanfordnlp/sst. The original Stanford zip could not be fetched, so byte identity with it is not checked. Split sizes match the standard counts (8544, 1101, 2210).
- torch 2.5.1 on CPU, where the paper used torch 1.x in 2019.

## Unrun

- Bernoulli (REINFORCE) baseline: `cd toolkit && python3 -m prt heavy -- python3 <pkg>/scripts/run_upstream.py baseline-bernoulli -- --model rl --sparsity <s> --coherence <c>` (penalty values not chosen).
- Other training seeds and other selection targets of the HardKuma model.
- A control that keeps contiguous spans but moves them, which would test the phrase-structure explanation above.
