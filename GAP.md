# Gap

## Demonstrated

Bastings, Aziz and Titov (ACL 2019) train a rationale extractor and a classifier jointly on the Stanford Sentiment Treebank (5 classes; 8544 train, 1101 validation, 2210 test sentences). Each token gets a HardKuma gate, a stretched and rectified Kumaraswamy variable with point mass at exactly 0 and 1, so the expected L0 of the mask has a closed form and the selection rate can be targeted with a Lagrangian, trained by plain backpropagation. Figure 4 reports validation accuracy against the percentage of selected text: HardKuma reaches the full-text BiLSTM (46.3, sigma 0.7) at about 40% of the text and stays above a Bernoulli extractor trained with REINFORCE at similar rates (test 45.84 against 42.22 at about 40%). Figure 5 reports that the selected words skew toward sentiment-bearing classes: at 24% overall selection HardKuma keeps 3378 of 18231 neutral words against 803 of 1511 positive words. Assumptions: gates independent given the sentence (Section 4), one run per point in Figure 4, GloVe embeddings fixed.

## Reproducible here

The upstream MIT code at commit fef61833 runs unmodified on CPU with torch 2.5.1: a 3-epoch full-text run took 36.5 seconds of wall time. Data and embeddings were fetched (SST through a Hugging Face parquet mirror, the Stanford host refused connections). The full 25-epoch schedule fits the budget, so the paper's own schedule is used for the baseline, with one seed per model. The Bernoulli baseline is not rerun.

## Weakness

The paper's evidence that the rationale matters is accuracy at a given selection rate plus word-class counts. Neither shows that the classifier depends on *which* tokens the extractor picked. A classifier trained on 30% masks could reach similar accuracy from any 30% of the sentence (SST sentences are short and redundant), in which case the rationale is sufficient but not specific. The paper does not report a control that keeps the gate values and their count fixed and moves them to other positions.

## Prior work

Within the paper: Figure 5 compares word classes kept by HardKuma and Bernoulli, which is a property of the selection, not of the classifier's use of it. The setting comes from Lei, Barzilay and Jaakkola (EMNLP 2016, "Rationalizing Neural Predictions", https://aclanthology.org/D16-1011/), which the paper reimplements as the Bernoulli baseline and which also judges rationales by accuracy and selection rate. Later work was not searched (quick depth), so whether a within-sentence permutation control on HardKuma SST models has been reported is not known.

## Outcomes

- Useful: own-rationale accuracy exceeds permuted-rationale accuracy on the test set by at least 3 points with an exact McNemar p below 0.05; the selection is specific.
- Tie: the difference lies inside plus or minus 2.0 points (the equivalence margin; first set at 1.5, widened after the validation power check, see PROTOCOL.md); 30% of a sentence at random positions carries as much signal to this classifier, and Figure 4 accuracy alone does not show rationale specificity.
- Failure of the setup: the trained HardKuma model misses the selection target (validation selection outside 0.20 to 0.40) or falls below 40% validation accuracy, so the comparison is not run on it.
