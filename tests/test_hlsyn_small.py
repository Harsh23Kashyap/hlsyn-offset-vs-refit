import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import hlsyn_small as h  # noqa: E402
import run_eval  # noqa: E402


def test_pragma_features_fixed_length():
    a = h.pragma_features({"__PARA__L0": 4, "__PIPE__L0": "cg", "__TILE__L0": 2})
    b = h.pragma_features({f"__PARA__L{i}": 1 for i in range(10)})
    assert len(a) == len(b) == 12 + 3 * h.MAX_SLOTS
    assert a[1] == 2.0 and a[4] == 1.0


def test_source_features_counts_loops():
    src = "void k(){ for(i=0;i<64;i++) for(j=0;j<=32;j++) a[i]+=b[j]*c; }"
    f = h.source_features(src)
    assert f[0] == 2 and f[5] == pytest.approx(11.0)


def test_split_indices_disjoint_and_complete():
    tr, va, te = h.split_indices(100, seed=3)
    allv = np.concatenate([tr, va, te])
    assert len(set(allv)) == 100 and len(tr) == 70 and len(va) == 15


def test_bias_share_pure_offset_is_one():
    Y = np.arange(10, dtype=float).reshape(-1, 1)
    assert h.bias_share(Y + 2.0, Y)[0] == pytest.approx(1.0)
    noise = np.array([1, -1] * 5, dtype=float).reshape(-1, 1)
    assert h.bias_share(Y + noise, Y)[0] == pytest.approx(0.0)


def test_paired_ci():
    mean, half, sd = h.paired_ci([1.0, 1.0, 1.0], 2.0)
    assert mean == 1.0 and half == 0.0


def test_sign_test_exact():
    s = h.sign_test([0.5] * 10 + [-0.5] * 2)
    assert s["n"] == 12 and s["positive"] == 10 and s["p"] == pytest.approx(0.0386, abs=1e-4)
    assert h.sign_test([0.001, 0.5])["n"] == 1


def test_verdict_rules():
    assert run_eval.verdict(h.sign_test([0.5] * 12)) == "refuted"
    assert run_eval.verdict(h.sign_test([-0.5] * 11 + [0.5])) == "supported"
    assert run_eval.verdict(h.sign_test([0.5] * 9 + [-0.5] * 3)) == "inconclusive"
    assert run_eval.verdict(h.sign_test([0.5] * 9)) == "inconclusive"


def test_v18_eval_kernels_present():
    data = h.load("v18")
    assert set(h.EVAL_KERNELS_V18) <= set(data)


def test_load_rejects_bad_checksum():
    with pytest.raises(ValueError):
        h.load(expected_sha="0" * 64)


def test_eval_kernels_present_in_release():
    data = h.load()
    assert set(h.EVAL_KERNELS) <= set(data)
    assert all(len(data[k]["designs"]) >= 20 for k in h.EVAL_KERNELS)


def test_runner_refuses_without_valid_seal(tmp_path, monkeypatch):
    monkeypatch.setattr(run_eval, "PKG", str(tmp_path))
    os.makedirs(tmp_path / "results")
    (tmp_path / "results" / "freeze.json").write_text('{"files": {"PROTOCOL.md": "00"}}')
    with pytest.raises(SystemExit, match="seal check failed"):
        run_eval.main("x")


def test_runner_refuses_overwrite(tmp_path, monkeypatch):
    monkeypatch.setattr(run_eval, "PKG", str(tmp_path))
    os.makedirs(tmp_path / "results" / "eval-x")
    (tmp_path / "results" / "freeze.json").write_text('{"files": {}}')
    with pytest.raises(SystemExit, match="refusing to overwrite"):
        run_eval.main("x")
