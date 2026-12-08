import json
import os
import sys

import pytest

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "scripts"))
import analyze  # noqa: E402


def row(own, perm, sel=2, own_nn=1, perm_nn=0):
    return {"own_correct": own, "perm_correct": perm, "n_tokens": 5, "n_selected": sel,
            "own_nonneutral_selected": own_nn, "perm_nonneutral_selected": perm_nn}


def test_verdicts():
    assert analyze.verdict(0.05, 0.02, 0.08, 0.025, 0.075, 0.001) == "H1 supported"
    assert analyze.verdict(0.0, -0.015, 0.015, -0.012, 0.012, 1.0) == "tie (equivalence within margin)"
    assert analyze.verdict(0.02, -0.01, 0.05, -0.005, 0.045, 0.2) == "inconclusive"
    assert analyze.verdict(-0.05, -0.08, -0.02, -0.075, -0.025, 0.001) == "opposite direction"


def test_main_writes_once(tmp_path):
    rows = [row(1, 0)] * 30 + [row(0, 1)] * 10 + [row(1, 1)] * 60
    src = tmp_path / "per_sentence.jsonl"
    src.write_text("".join(json.dumps(r) + "\n" for r in rows))
    out = tmp_path / "a.json"
    analyze.main([str(src), str(out)])
    res = json.loads(out.read_text())
    assert res["diff"] == pytest.approx(0.2)
    assert res["discordant"] == [30, 10]
    assert res["mechanism_supported"] is True
    with pytest.raises(FileExistsError):
        analyze.main([str(src), str(out)])


def test_analyze_refuses_without_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(analyze, "PKG", str(tmp_path))
    with pytest.raises(SystemExit, match="no seal"):
        analyze.main(["x", "y", "--require-seal"])
