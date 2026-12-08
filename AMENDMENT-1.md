# Amendment 1: sentence pairing in the per-sentence output

Written 2026-12-05, after the first test run and its independent validation, before any rerun of the amended code.

## What failed

The independent validator (validate/validate_extension.py) failed on results/extension-test. Record: results/extension-validation.json (kept, not edited).

In scripts/ext_eval.py evaluate(), the loop `for j, orig in enumerate(reverse_map.tolist()): ex = mb[orig]` pairs tensor row j with the wrong sentence. In the upstream prepare_minibatch (latent_rationale/sst/util.py, lines 165 to 173), `reverse_map[i]` is the sorted position of sentence i, not the sentence at sorted position j. Effects measured by the validator on the first run:

- 111 of 2210 rows carry the label and token count of the test sentence at the same index.
- 31 of 2210 rows report more permuted non-neutral picks than selected tokens, which a permutation cannot produce.

## What is not affected

own_correct and perm_correct compare pred[j] with targets[j], both in sorted order, so they are correct per sentence. The totals of the primary endpoint (accuracies, difference, discordant pairs, McNemar p, intervals, verdict) do not depend on which sentence a row is written under. The validator recomputed all of them and they matched.

## What is affected

The per-row label and n_tokens, the selection rate, and the mechanism check (non-neutral share of selected tokens, arm A minus arm B, and its bootstrap interval) are computed on mismatched lengths and token labels. Those numbers from results/extension-test are withdrawn.

## Change

- New file scripts/ext_eval_amend1.py: a copy of the sealed scripts/ext_eval.py in which only the loop changes, to `for orig, j in enumerate(reverse_map.tolist()): ex = mb[orig]`, so tensor row j is paired with sentence mb[orig] where reverse_map[orig] equals j. Rows come out in file order.
- New file scripts/run_amendment1.py: a copy of scripts/run_extension.py that calls the amended evaluator.
- Sealed files (PROTOCOL.md, scripts/ext_eval.py, scripts/analyze.py, the lockfile, the checkpoint) are not edited. analyze.py runs unchanged on the new output.
- Model, checkpoint, split, seeds (7, and 8 for the rerun), permutation generator, endpoint, tolerances and decision rules are unchanged.

## New runs

- results/amendment-1-test (seed 7), the amended primary record.
- results/amendment-1-rerun-seed7 (seed 7, clean rerun) and results/amendment-1-test-seed8 (seed 8).
- Validation of the amended run goes to results/amendment-1-validation.json, written by the same validator with its own corruption tests.
