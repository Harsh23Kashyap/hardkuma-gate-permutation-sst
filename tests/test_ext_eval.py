import os
import sys

import pytest
import torch

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import ext_eval  # noqa: E402
import run_upstream  # noqa: E402


def test_permute_keeps_values_and_padding():
    z = torch.tensor([[0.0, 1.0, 0.5, 0.0, 0.0], [1.0, 0.0, 0.0, 0.0, 0.0]])
    mask = torch.tensor([[1, 1, 1, 1, 0], [1, 1, 0, 0, 0]]).bool()
    out = ext_eval.permute_within(z, mask, torch.Generator().manual_seed(0))
    for i in range(2):
        assert sorted(out[i][mask[i]].tolist()) == sorted(z[i][mask[i]].tolist())
        assert out[i][~mask[i]].abs().sum() == 0


def test_mcnemar_exact():
    assert ext_eval.mcnemar_exact(0, 0) == 1.0
    assert ext_eval.mcnemar_exact(5, 5) == pytest.approx(1.0)
    assert ext_eval.mcnemar_exact(10, 0) == pytest.approx(2 / 2 ** 10)


def test_summarize_counts():
    rows = [
        {"own_correct": 1, "perm_correct": 0, "n_tokens": 4, "n_selected": 2, "own_nonneutral_selected": 1, "perm_nonneutral_selected": 0},
        {"own_correct": 0, "perm_correct": 1, "n_tokens": 4, "n_selected": 1, "own_nonneutral_selected": 1, "perm_nonneutral_selected": 1},
        {"own_correct": 1, "perm_correct": 1, "n_tokens": 2, "n_selected": 1, "own_nonneutral_selected": 0, "perm_nonneutral_selected": 0},
    ]
    s = ext_eval.summarize(rows)
    assert s["discordant_own_only"] == 1 and s["discordant_perm_only"] == 1
    assert s["selection_rate"] == pytest.approx(4 / 10)
    assert s["own_nonneutral_share"] == pytest.approx(2 / 4)


def test_ext_eval_refuses_existing_output(tmp_path):
    with pytest.raises(FileExistsError):
        ext_eval.main(["unused.pt", "unused.txt", str(tmp_path), "0"])


def test_runners_refuse_without_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(ext_eval, "PKG", str(tmp_path))
    monkeypatch.setattr(run_upstream, "PKG", str(tmp_path))
    with pytest.raises(SystemExit, match="no seal"):
        ext_eval.main(["unused.pt", "unused.txt", str(tmp_path / "o"), "0", "--require-seal"])
    with pytest.raises(SystemExit, match="no seal"):
        run_upstream.main(["x", "--require-seal", "--", "--model", "latent"])


def test_run_upstream_refuses_existing_run(tmp_path, monkeypatch):
    monkeypatch.setattr(run_upstream, "PKG", str(tmp_path))
    os.makedirs(tmp_path / "results" / "runs" / "x")
    with pytest.raises(FileExistsError):
        run_upstream.main(["x", "--", "--model", "baseline"])
