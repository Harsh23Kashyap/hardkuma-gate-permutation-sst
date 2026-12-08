# Exposure ledger

Which data splits each run read, so the sealed test evaluation stays unseen until the seal.

| Date | Run | Train | Validation | Test |
|---|---|---|---|---|
| 2026-12-05 | baseline-fulltext-3ep | read | read | not read (trainer's test.txt linked to validation) |
| 2026-12-05 | baseline-hardkuma-sel0.3-3ep | read | read | not read (same link) |
| 2026-12-05 | baseline-fulltext-25ep | read | read | not read (same link) |
| 2026-12-05 | baseline-hardkuma-sel0.3-25ep | read | read | not read (same link) |
| 2026-12-05 | discriminating-power check (ext_eval.py on validation) | no | read | not read |
| 2026-12-05 | extension-test (ext_eval.py, seed 7, sealed protocol) | no | no | read (first and only test read; after the seal) |

The SST test file was hashed (sha256 in environment/README.md) and its line count checked (2210); no model was evaluated on it before the seal. The first test read is the sealed extension run at 23:08 on 2026-12-05.
