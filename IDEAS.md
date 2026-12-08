# Ideas

## Candidates

1. Permutation control for rationale specificity: keep each sentence's HardKuma gate values and their count, move them to random positions inside the sentence, and compare the same classifier's accuracy on own and moved masks. One trained model, evaluation only.
2. Seed variance of the accuracy and selection-rate pair at a 30% target: Figure 4 shows one run per point; three seeds would show whether the gap to the full-text model is larger than seed noise. Costs three trainings of about 10 minutes each.
3. Gate dependence: the paper's closed-form regularizers assume independent gates; the code has a `--dependent-z` option. Compare selection contiguity (fused lasso value) with and without it at the same target rate.
4. Neutral-word share as a function of target rate: repeat the Figure 5 count at 10%, 30% and 50% targets to see whether the preference for sentiment-bearing words weakens as the budget grows.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is Lei, Barzilay and Jaakkola, EMNLP 2016 (https://aclanthology.org/D16-1011/), the extractor and classifier setup the source paper builds on; as read in the source paper it evaluates rationales by task accuracy, selection rate and, for beer reviews, overlap with human annotations, not by a position permutation control. Whether later work runs such a control is not known.

## Chosen hypothesis

Candidate 1. Mechanism: the classifier is trained only on inputs masked by its own extractor, so if the extractor places gates on label-relevant tokens (Figure 5), moving the same gate values to other tokens of the same sentence should remove that information and lower accuracy; if the classifier mainly uses the count and the generic content of any 30% subset, moving them leaves accuracy unchanged.

- H1 (specific rationale): own minus permuted test accuracy is at least 3.0 points, exact McNemar p below 0.05.
- H0 tie (non-specific): the difference lies within plus or minus 2.0 points (first set at 1.5; widened after the validation power check, see PROTOCOL.md).
- Anything else (between 2.0 and 3.0 points, or significant but small, or negative) is reported as inconclusive or as the opposite direction.
- Mechanism check: the share of selected tokens with a non-neutral token label is higher under own masks than under permuted masks; if the extractor does not prefer sentiment-bearing tokens, H1 has no mechanism and a positive accuracy gap would need another explanation.
