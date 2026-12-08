# Paper selection: Ivan Titov

Quick depth (speed first): two candidates examined, the first that passed the feasibility gate was taken. Checked 2026-12-05.

## Candidate 1: Compositional Generalization without Trees using Multiset Tagging and Latent Permutations

- Venue and year: ACL 2023 (https://aclanthology.org/2023.acl-long.810/)
- Authors: Matthias Lindemann, Alexander Koller, Ivan Titov (Titov last author), as given in the repository README citation.
- Code: https://github.com/namednil/multiset-perm. No LICENSE file at the repository root (raw.githubusercontent.com returned 404 for both common default branch names).
- Data: COGS and other benchmarks bundled as data.zip in the repository.
- Feasibility gate: FAIL.
  - Artifact: no license, so the code could only be used in private/.
  - Tools: README requires a conda Python 3.8 environment pinned to PyTorch 1.8.2 plus AllenNLP; installing that old pinned stack on this Apple M4 Pro laptop is untested and conda is outside the pip-only preference. The license failure alone rules it out.
  - Not scored further.

## Candidate 2: Interpretable Neural Predictions with Differentiable Binary Variables

- Venue and year: ACL 2019, pages 2963 to 2977 (https://aclanthology.org/P19-1284/), open-access PDF https://aclanthology.org/P19-1284.pdf
- Authors and affiliations (from the PDF author block): Jasmijn Bastings (ILLC, University of Amsterdam), Wilker Aziz (ILLC, University of Amsterdam), Ivan Titov (ILLC, University of Amsterdam; ILCC, University of Edinburgh). Titov is last author.
- Code: https://github.com/bastings/interpretable_predictions at commit fef61833bd22205dc2d4f77e2c0ed3f40cbe8ea6, MIT License (LICENSE read: "MIT License, Copyright (c) 2019 J. Bastings").
- Data: Stanford Sentiment Treebank, 5 classes (Socher et al. 2013), from https://nlp.stanford.edu/sentiment/trainDevTestTrees_PTB.zip, plus filtered GloVe 840B 300d vectors from the author's gist (content-length 53,933,315 bytes; GloVe is released under PDDL). The Stanford URL timed out on 2026-12-05; a mirror (https://huggingface.co/datasets/stanfordnlp/sst) answered, but its tree files are not yet checked. SST carries no explicit license on its page; recorded as an open item.
- Feasibility gate: PASS (estimated, not measured).
  - Authorship: verified from the PDF.
  - Access: open-access PDF.
  - Artifact: MIT; dependencies are torch, numpy, matplotlib and tensorboard, all pip wheels, no compiled toolchain.
  - Data: public; the zip ships train, dev and test tree files (sentence counts to be checked on download).
  - Compute fit: BiLSTM with hidden size 150 and fixed 300D embeddings, batch 25, CPU fallback in code (`device = cuda if available else cpu`). Default training is 25 epochs (`--num_iterations -25`). Runtime on this laptop is unmeasured; the scaled plan is a short schedule (a few epochs) so that each of the run and its clean rerun stays near 15 minutes. That estimate is untested and the first execution stage must time one epoch before committing.
  - Scale: the claim reproduced is the comparison at a fixed selection rate (HardKuma at about 30 to 40% selected text against the full-text BiLSTM and the Bernoulli model), which should be visible without the full 25-epoch schedule; if the short schedule erases the gap, that is reported, not hidden.
  - No LLM generation, no timing study.
- Substance scores (out of 100):
  - Scientific value 30: 22. Controlled sparsity via the closed-form expected L0 of a rectified Kumaraswamy, with gradient training and no REINFORCE.
  - Centrality 25: 21. Interpretability and faithful rationales are one of the professor's listed themes.
  - Headroom 20: 14. Open questions include rationale faithfulness under a short budget and the variance of the single-run numbers in Figure 4.
  - Scale invariance 15: 11. SST is already small; the main risk is a shortened schedule.
  - Application and fit 10: 7. Small CPU experiment with readable code.
  - Total: 75.

## Decision

Chosen paper: Interpretable Neural Predictions with Differentiable Binary Variables (Bastings, Aziz, Titov, ACL 2019). It is the first candidate that passed the gate: MIT code installable with pip, public data, a CPU-sized BiLSTM, and a headline SST result (Figure 4) that can be checked at reduced scale. Candidate 1 failed on license and toolchain.
