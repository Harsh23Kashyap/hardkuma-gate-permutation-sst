# Data and licenses

- Our code and documents: MIT (LICENSE).
- Upstream code: interpretable_predictions, MIT, https://github.com/bastings/interpretable_predictions at fef61833bd22205dc2d4f77e2c0ed3f40cbe8ea6. Not copied into this package; fetched into a shared cache.
- Stanford Sentiment Treebank (Socher et al., 2013), via https://huggingface.co/datasets/stanfordnlp/sst (parquet conversion at 8a7d55ee). Not redistributed here except words from 32 test sentences on the website, with capitalised words after the first redacted. The site and results files reproduce token labels and predictions for test sentences.
- Filtered GloVe 840B 300d vectors from https://gist.github.com/bastings/b094de2813da58056a05e8e7950d4ad1 The GloVe license was not checked in this package (see https://nlp.stanford.edu/projects/glove/). Not redistributed.
- Trained checkpoint: results/runs/baseline-hardkuma-sel0.3-25ep/out/model.pt, trained here, sha256 55a0b047b9b7cbb09f1fb0ac29683252c04779d73d6968a8a53c0d2ed053c542.
- Paper PDF: https://aclanthology.org/P19-1284.pdf, not redistributed.
