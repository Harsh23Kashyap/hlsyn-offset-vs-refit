"""Small reimplementation of the HLSyn transductive / inductive / adaptation evaluation.

Model: gradient-boosted trees on pragma-setting features plus kernel-source counts. This is not one of
the paper's encoders; it tests the ordering of settings, not the paper's absolute RMSE.
"""
import hashlib
import io
import json
import math
import re
import tarfile

import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor

DATA_TAR = "../../cache/datasets/hlsyn/HLSyn_data.tar.gz"
DATA_SHA256 = "dfd9e2fc54d30f1ba23605a6ae2aac20ab5e2515fd73dae7b0a59a8c65faf821"

# Paper Section 5.2, v2 (Vitis 2020.2) held-out kernels, mapped to released file names.
EVAL_KERNELS = ("covariance", "fdtd-2d-large", "gemm-ncubed", "gemm-p-large", "symm", "trmm-opt")
# Paper Section 5.2, v1 (SDx 2018.3) held-out kernels.
EVAL_KERNELS_V18 = ("doitgen-red", "fdtd-2d", "gemm-ncubed", "jacobi-2d", "stencil-3d", "trmm-opt")
EVAL_BY_VERSION = {"v20": EVAL_KERNELS, "v18": EVAL_KERNELS_V18}
SOURCE_NAME = {"stencil": "stencil_stencil2d"}
TARGETS = ("log2_perf", "util-DSP", "util-BRAM", "util-LUT", "util-FF")
MAX_SLOTS = 8
PIPE_CODES = {"": 0, "off": 1, "cg": 2, "fg": 3, "flatten": 4}
N_ADAPT = 10
ADAPT_WEIGHT = 20.0
REPEATS = 5


def sha256_bytes(b):
    return hashlib.sha256(b).hexdigest()


def load(version="v20", tar_path=DATA_TAR, expected_sha=DATA_SHA256):
    """Return {kernel: {"source": str, "designs": [record, ...]}} with valid designs and perf > 0 only."""
    with open(tar_path, "rb") as f:
        raw = f.read()
    if expected_sha and sha256_bytes(raw) != expected_sha:
        raise ValueError("dataset tarball sha256 mismatch")
    out = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tar:
        names = tar.getnames()
        for name in sorted(names):
            m = re.fullmatch(rf"data/designs/{version}/(.+)\.json", name)
            if not m:
                continue
            kernel = m.group(1)
            designs = json.load(tar.extractfile(name))
            src_name = f"data/sources/{SOURCE_NAME.get(kernel, kernel)}_kernel.c"
            source = tar.extractfile(src_name).read().decode("utf-8", "replace")
            keep = [dict(key=k, **v) for k, v in sorted(designs.items()) if v["valid"] and v["perf"] > 0]
            out[kernel] = {"source": source, "designs": keep}
    return out


def source_features(src):
    loops = re.findall(r"\bfor\s*\(", src)
    bounds = [int(x) for x in re.findall(r"<\s*=?\s*(\d+)\s*;", src)]
    return [
        len(loops),
        src.count("*"),
        src.count("+"),
        src.count("["),
        len(src.splitlines()),
        sum(math.log2(b) for b in bounds if b > 1),
        max((math.log2(b) for b in bounds if b > 1), default=0.0),
    ]


def pragma_features(point):
    para = [v for k, v in sorted(point.items()) if k.startswith("__PARA__")]
    tile = [v for k, v in sorted(point.items()) if k.startswith("__TILE__")]
    pipe = [v for k, v in sorted(point.items()) if k.startswith("__PIPE__")]
    lp = [math.log2(max(int(v), 1)) for v in para]
    lt = [math.log2(max(int(v), 1)) for v in tile]
    codes = [PIPE_CODES.get(str(v), 5) for v in pipe]
    feats = [len(para), sum(lp), max(lp, default=0.0), len(tile), sum(lt), max(lt, default=0.0)]
    feats += [sum(1 for c in codes if c == code) for code in range(6)]
    for seq in (lp, lt, codes):
        feats += (list(seq) + [-1.0] * MAX_SLOTS)[:MAX_SLOTS]
    return feats


def targets(rec):
    ru = rec["res_util"]
    return [math.log2(rec["perf"]), ru["util-DSP"], ru["util-BRAM"], ru["util-LUT"], ru["util-FF"]]


def matrix(data, kernel, idx=None):
    k = data[kernel]
    recs = k["designs"] if idx is None else [k["designs"][i] for i in idx]
    sf = source_features(k["source"])
    X = np.array([sf + pragma_features(r["point"]) for r in recs], dtype=float)
    Y = np.array([targets(r) for r in recs], dtype=float)
    return X, Y


def split_indices(n, seed, fractions=(0.70, 0.15)):
    rng = np.random.default_rng(seed)
    perm = rng.permutation(n)
    a = int(round(fractions[0] * n))
    b = a + int(round(fractions[1] * n))
    return perm[:a], perm[a:b], perm[b:]


class Model:
    def __init__(self, seed):
        self.seed = seed
        self.models = []

    def fit(self, X, Y, w=None):
        self.models = []
        for j in range(Y.shape[1]):
            m = HistGradientBoostingRegressor(max_iter=300, learning_rate=0.05, early_stopping=False,
                                              random_state=self.seed)
            m.fit(X, Y[:, j], sample_weight=w)
            self.models.append(m)
        return self

    def predict(self, X):
        return np.column_stack([m.predict(X) for m in self.models])


def rmse(pred, Y):
    return np.sqrt(np.mean((pred - Y) ** 2, axis=0))


def bias_share(pred, Y):
    """Share of mean squared error that a single per-kernel constant shift explains, per target."""
    err = pred - Y
    mse = np.mean(err ** 2, axis=0)
    return np.where(mse > 0, np.mean(err, axis=0) ** 2 / np.where(mse > 0, mse, 1), 0.0)


def pool(data, kernels, seed):
    """Split every seen kernel 70:15:15 and pool, as in the paper's transductive setting."""
    parts = {"train": [], "val": [], "test": []}
    for i, k in enumerate(sorted(kernels)):
        n = len(data[k]["designs"])
        for name, idx in zip(("train", "val", "test"), split_indices(n, seed * 1000 + i)):
            parts[name].append(matrix(data, k, idx))
    return {n: (np.vstack([p[0] for p in v]), np.vstack([p[1] for p in v])) for n, v in parts.items()}


def heldout_split(data, kernel, seed):
    """30% test designs, the other 70% as the adaptation pool (paper Section 5.2)."""
    n = len(data[kernel]["designs"])
    perm = np.random.default_rng(seed).permutation(n)
    n_test = int(round(0.30 * n))
    return perm[n_test:], perm[:n_test]


def evaluate(data, seen, heldout, seed=0, repeats=REPEATS, n_adapt=N_ADAPT, adapt_weight=ADAPT_WEIGHT):
    """Return per-setting RMSE rows. Refit adaptation is the control; offset adaptation is the extension arm."""
    sets = pool(data, seen, seed)
    Xtr, Ytr = sets["train"]
    base = Model(seed).fit(Xtr, Ytr)
    rows = [{"setting": "trans", "kernel": "pooled-seen", "repeat": None, "n_test": len(sets["test"][1]),
             "rmse": rmse(base.predict(sets["test"][0]), sets["test"][1]).tolist()}]
    for ki, k in enumerate(sorted(heldout)):
        pool_idx, test_idx = heldout_split(data, k, seed * 1000 + 500 + ki)
        Xte, Yte = matrix(data, k, test_idx)
        zero = base.predict(Xte)
        rows.append({"setting": "ind", "kernel": k, "repeat": None, "n_test": len(Yte),
                     "rmse": rmse(zero, Yte).tolist(), "bias_share": bias_share(zero, Yte).tolist()})
        for r in range(repeats):
            rng = np.random.default_rng(seed * 1000 + 700 + ki * 10 + r)
            a_idx = rng.choice(pool_idx, size=min(n_adapt, len(pool_idx)), replace=False)
            Xa, Ya = matrix(data, k, a_idx)
            offset = zero + np.mean(Ya - base.predict(Xa), axis=0)
            w = np.concatenate([np.ones(len(Ytr)), np.full(len(Ya), adapt_weight)])
            refit = Model(seed).fit(np.vstack([Xtr, Xa]), np.vstack([Ytr, Ya]), w).predict(Xte)
            rows.append({"setting": "adapt_refit", "kernel": k, "repeat": r, "n_test": len(Yte),
                         "rmse": rmse(refit, Yte).tolist()})
            rows.append({"setting": "adapt_offset", "kernel": k, "repeat": r, "n_test": len(Yte),
                         "rmse": rmse(offset, Yte).tolist()})
    return rows


def summarize(rows, target=0):
    def mean_of(setting):
        vals = [r["rmse"][target] for r in rows if r["setting"] == setting]
        return float(np.mean(vals)) if vals else None
    out = {s: mean_of(s) for s in ("trans", "ind", "adapt_refit", "adapt_offset")}
    per_kernel = {}
    for k in sorted({r["kernel"] for r in rows if r["setting"] == "ind"}):
        ind = [r["rmse"][target] for r in rows if r["kernel"] == k and r["setting"] == "ind"][0]
        ref = float(np.mean([r["rmse"][target] for r in rows if r["kernel"] == k and r["setting"] == "adapt_refit"]))
        off = float(np.mean([r["rmse"][target] for r in rows if r["kernel"] == k and r["setting"] == "adapt_offset"]))
        per_kernel[k] = {"ind": ind, "adapt_refit": ref, "adapt_offset": off, "diff_offset_minus_refit": off - ref}
    out["per_kernel"] = per_kernel
    return out


def sign_test(diffs, tie=0.01):
    """Exact two-sided binomial sign test on per-kernel differences; |d| < tie counts as a tie and is dropped."""
    kept = [d for d in diffs if abs(d) >= tie]
    n, pos = len(kept), sum(1 for d in kept if d > 0)
    if n == 0:
        return {"n": 0, "positive": 0, "p": 1.0}
    k = min(pos, n - pos)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
    return {"n": n, "positive": pos, "p": p}


def paired_ci(diffs, t_crit):
    d = np.asarray(diffs, dtype=float)
    sd = float(np.std(d, ddof=1)) if len(d) > 1 else float("nan")
    half = t_crit * sd / math.sqrt(len(d))
    return float(np.mean(d)), half, sd
