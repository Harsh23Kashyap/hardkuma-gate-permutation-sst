# Substance

## What an expert learns

For one HardKuma SST checkpoint, the classifier depends on where its gates sit: moving the same gate values to random positions in each sentence costs 9.41 points of test accuracy (45.57% to 36.15%, n 2210, 418 against 210 discordant), and the chosen positions carry non-neutral token labels about twice as often as the permuted ones (33.03% against 15.72%).

## Strongest objection

Random permutation does two things at once: it moves gates off the sentiment words and it breaks the contiguous spans the extractor tends to pick, so the classifier sees fragmented input it never met in training. The 9.41-point gap may partly measure that distribution shift rather than reliance on the chosen words. A control that moves whole spans, or one that retrains the classifier on random masks of the same size, would separate the two. Neither was run, and the result also rests on one training seed at one selection target.

## Auditor verdict

Accept. 12 of 12 claims trace to results/amendment-1-test, its seed-8 run, the two validation records and BASELINE_FIDELITY.md; the separation scan and the privacy scan on PUBLIC_RELEASE pass (after two fixes recorded in AUDIT.md). Not thin: the finding is a measured 9.41-point paired gap on 2210 test sentences with a control, a validator that caught and forced a fix of a real bug, and a stated limit that the span-preserving control is unrun.
