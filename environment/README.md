# Environment

Fresh machine setup (macOS or Linux, CPU only, uv 0.11 or later):

```
cd environment
uv sync -p 3.12            # installs the versions pinned in uv.lock into environment/.venv
.venv/bin/python -m pytest -q ../tests
```

Inputs, fetched once into the shared cache next to the projects folder (`cache/`):

| Input | Source | sha256 |
|---|---|---|
| Upstream code | https://github.com/bastings/interpretable_predictions at fef61833bd22205dc2d4f77e2c0ed3f40cbe8ea6, `git clone --depth 1` into `cache/repos/interpretable_predictions` | commit hash |
| SST PTB trees (parquet) | https://huggingface.co/datasets/stanfordnlp/sst, branch refs/convert/parquet at 8a7d55ee01d70b8ae53e0b3c66a83b2a6198c2a7, files `ptb/{train,validation,test}/0000.parquet` | train 4e55a3cf2c4de55a121b51af013250841c92f0abf1aae93e289b09df01814144, validation afb457b67c37331cc73f90611791bd0e262b3a54d8f25dddcd4b1d4bef6dfb40, test df9681d4f1d6016a0ec4f2da569fc1e239cc6c8b9e0eaccb49d59090b926ad3e |
| SST tree text files | written from the parquet column `ptb_tree`, one tree per line, into `cache/datasets/sst-ptb-trees/{train,dev,test}.txt` | train e2f3f41b0b1e6d4dddc0effe3bfc2d27ed8928079aa9a03d652311614fc5feb7, dev 0e9336aed6e4730e19f58d00a77b3f0297efdb755f7b5e598c98a05e3f97ea40, test 6e54806dee95cf80cd918e7dfb3f6770f6df24bf826f289a4d1f709e1c8f6761 |
| Filtered GloVe 840B 300d | https://gist.github.com/bastings/b094de2813da58056a05e8e7950d4ad1 revision 3fbd3976199c2b88de2ae62afc0ecc6f15e6f7ce, `glove.840B.300d.sst.txt`, 53,933,315 bytes | d5ed7702268ebc78695cca7924b9caf8fa8805177c6fcbe63dd79436f42043a0 |

The conversion one-liner used for the tree files:

```
python -c "import pyarrow.parquet as pq
for s,o in [('train','train'),('validation','dev'),('test','test')]:
    rows=pq.read_table(f'ptb-{s}.parquet').column('ptb_tree').to_pylist()
    open(f'{o}.txt','w',encoding='utf-8').write('\n'.join(rows)+'\n')"
```

Runs are started from the toolkit folder through the heavy-job lock, for example
`python3 -m prt heavy -- python3 <package>/scripts/run_upstream.py <run name> -- --model baseline`.
The runner clears the environment (PATH, PYTHONPATH, HOME only), so no credentials reach the trainer.
