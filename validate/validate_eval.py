"""Separate validator for the sealed HLSyn evaluation.

Recomputes the primary endpoint and every reported count from the raw row files, the released
dataset tarball and PROTOCOL.md. Uses only the standard library; does not import src/ or scripts/.
Usage: python3 validate/validate_eval.py <run-name> [<output json>]
"""
import copy
import hashlib
import io
import json
import math
import os
import re
import sys
import tarfile

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# HLSYN_DATA_TAR wins; else data/HLSyn_data.tar.gz in the package (the codex-tasks.json download step); else the shared cache.
DATA_TAR = os.environ.get("HLSYN_DATA_TAR") or next(
    (p for p in (os.path.join(PKG, "data", "HLSyn_data.tar.gz"),
                 os.path.join(PKG, "..", "..", "cache", "datasets", "hlsyn", "HLSyn_data.tar.gz")) if os.path.exists(p)),
    os.path.join(PKG, "data", "HLSyn_data.tar.gz"))
# From PROTOCOL.md, Data and Evaluation cohort.
DATA_SHA256 = "dfd9e2fc54d30f1ba23605a6ae2aac20ab5e2515fd73dae7b0a59a8c65faf821"
COHORT = {
    "v20": ["covariance", "fdtd-2d-large", "gemm-ncubed", "gemm-p-large", "symm", "trmm-opt"],
    "v18": ["doitgen-red", "fdtd-2d", "gemm-ncubed", "jacobi-2d", "stencil-3d", "trmm-opt"],
}
PROTOCOL_V20_COUNTS = {"covariance": 94, "fdtd-2d-large": 62, "gemm-ncubed": 186, "gemm-p-large": 132,
                       "symm": 69, "trmm-opt": 225}
REPEATS = 5
TIE = 0.01
MIN_NONTIED = 10
ALPHA = 0.05
N_TARGETS = 5
TOL = 1e-9


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def kept_counts(version):
    """Designs per kernel with valid true and perf above 0 (PROTOCOL.md, Data)."""
    with open(DATA_TAR, "rb") as f:
        raw = f.read()
    counts = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as tar:
        for name in tar.getnames():
            m = re.fullmatch(rf"data/designs/{version}/(.+)\.json", name)
            if m:
                d = json.load(tar.extractfile(name))
                counts[m.group(1)] = sum(1 for v in d.values() if v["valid"] and v["perf"] > 0)
    return counts


def py_round(x):
    return int(round(x))


def t_cdf(t, df):
    """Student t CDF by Simpson integration of the density."""
    c = math.gamma((df + 1) / 2) / (math.sqrt(df * math.pi) * math.gamma(df / 2))
    f = lambda x: c * (1 + x * x / df) ** (-(df + 1) / 2)
    n = 4000
    h = t / n
    s = f(0) + f(t) + sum((4 if i % 2 else 2) * f(i * h) for i in range(1, n))
    return 0.5 + s * h / 3


def t_quantile(p, df):
    lo, hi = 0.0, 20.0
    for _ in range(80):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if t_cdf(mid, df) < p else (lo, mid)
    return (lo + hi) / 2


def mean(xs):
    return sum(xs) / len(xs)


def per_kernel_d(rows, kernel, target=0):
    ref = [r["rmse"][target] for r in rows if r["kernel"] == kernel and r["setting"] == "adapt_refit"]
    off = [r["rmse"][target] for r in rows if r["kernel"] == kernel and r["setting"] == "adapt_offset"]
    return mean(off) - mean(ref), mean(ref), mean(off)


def check_all(rows_by_version, summary, counts):
    checks = []

    def add(name, ok, detail=""):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    diffs, shares = [], []
    for version, cohort in COHORT.items():
        rows = rows_by_version[version]
        held = sorted({r["kernel"] for r in rows if r["setting"] != "trans"})
        add(f"{version}: held-out membership equals the protocol cohort", held == sorted(cohort), str(held))
        seen = sorted(k for k in counts[version] if k not in cohort)
        settings = {}
        for r in rows:
            settings[r["setting"]] = settings.get(r["setting"], 0) + 1
            if len(r["rmse"]) != N_TARGETS or any((not math.isfinite(x)) or x < 0 for x in r["rmse"]):
                add(f"{version}: row rmse well formed", False, json.dumps(r)[:120])
        add(f"{version}: row counts per setting",
            settings == {"trans": 1, "ind": 6, "adapt_refit": 6 * REPEATS, "adapt_offset": 6 * REPEATS},
            str(settings))
        trans = [r for r in rows if r["setting"] == "trans"]
        exp_trans = sum(counts[version][k] - (py_round(0.70 * counts[version][k]) + py_round(0.15 * counts[version][k]))
                        for k in seen)
        add(f"{version}: transductive test count from released data ({len(seen)} seen kernels)",
            len(trans) == 1 and trans[0]["n_test"] == exp_trans,
            f"rows {trans[0]['n_test'] if trans else None}, recomputed {exp_trans}")
        if version == "v20":
            add("v20: kept design counts match PROTOCOL.md",
                all(counts["v20"].get(k) == n for k, n in PROTOCOL_V20_COUNTS.items()),
                str({k: counts["v20"].get(k) for k in PROTOCOL_V20_COUNTS}))
        for k in cohort:
            exp = py_round(0.30 * counts[version].get(k, 0))
            ks = [r for r in rows if r["kernel"] == k]
            add(f"{version}/{k}: n_test is 30% of {counts[version].get(k)} kept designs",
                bool(ks) and all(r["n_test"] == exp for r in ks), f"expected {exp}")
            for s in ("adapt_refit", "adapt_offset"):
                reps = sorted(r["repeat"] for r in ks if r["setting"] == s)
                add(f"{version}/{k}: {s} repeats are 0..4", reps == list(range(REPEATS)), str(reps))
            ind = [r for r in ks if r["setting"] == "ind"]
            if ind:
                shares.append(ind[0]["bias_share"][0])
                add(f"{version}/{k}: bias share in [0,1]", 0 <= ind[0]["bias_share"][0] <= 1 + TOL)
        sv = summary["per_version"][version]
        for t_index, block in [(0, sv)] + [(j, sv["secondary_util"][n]) for j, n in
                                           enumerate(("log2_perf", "util-DSP", "util-BRAM", "util-LUT", "util-FF"))
                                           if j > 0]:
            for s in ("trans", "ind", "adapt_refit", "adapt_offset"):
                m = mean([r["rmse"][t_index] for r in rows if r["setting"] == s])
                add(f"{version}: target {t_index} {s} mean RMSE", abs(m - block[s]) < TOL, f"{m} vs {block[s]}")
            add(f"{version}: target {t_index} per-kernel keys", sorted(block["per_kernel"]) == sorted(cohort))
            for k in cohort:
                d, ref, off = per_kernel_d(rows, k, t_index)
                pk = block["per_kernel"].get(k, {})
                ok = all(abs(a - pk.get(b, float("nan"))) < TOL for a, b in
                         ((d, "diff_offset_minus_refit"), (ref, "adapt_refit"), (off, "adapt_offset")))
                ok = ok and abs(pk.get("ind", float("nan")) -
                                [r["rmse"][t_index] for r in rows if r["kernel"] == k and r["setting"] == "ind"][0]) < TOL
                add(f"{version}/{k}: target {t_index} per-kernel values", ok, f"d {d}")
                if t_index == 0:
                    diffs.append(d)
        add(f"{version}: ordering flags",
            sv["ordering"] == {"ind_above_trans": sv["ind"] > sv["trans"], "refit_below_ind": sv["adapt_refit"] < sv["ind"]})

    kept = [d for d in diffs if abs(d) >= TIE]
    n, pos = len(kept), sum(1 for d in kept if d > 0)
    k = min(pos, n - pos)
    p = min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)
    verdict = "inconclusive" if n < MIN_NONTIED or p >= ALPHA else ("refuted" if pos > n - pos else "supported")
    prim = summary["primary"]
    add("primary: sign test n, positive count, p", prim["sign_test"] == {"n": n, "positive": pos, "p": p},
        f"recomputed n {n}, positive {pos}, p {p}")
    add("primary: verdict from the protocol decision rule", prim["verdict"] == verdict, verdict)
    add("primary: tie, floor and alpha match PROTOCOL.md",
        (prim["tie"], prim["min_nontied"], prim["alpha"]) == (TIE, MIN_NONTIED, ALPHA))
    md = mean(diffs)
    sd = math.sqrt(sum((x - md) ** 2 for x in diffs) / (len(diffs) - 1))
    half = t_quantile(0.975, len(diffs) - 1) * sd / math.sqrt(len(diffs))
    sec = summary["secondary_mean_diff"]
    add("secondary: mean d, SD and 95% t interval",
        sec["n"] == len(diffs) and abs(sec["mean"] - md) < TOL and abs(sec["sd"] - sd) < TOL
        and abs(sec["ci95"][0] - (md - half)) < 1e-6 and abs(sec["ci95"][1] - (md + half)) < 1e-6,
        f"mean {md}, sd {sd}, ci [{md - half}, {md + half}]")
    mc = summary["mechanism_check"]
    add("mechanism: mean zero-shot bias share over 12 kernels",
        mc["n_kernels"] == len(shares) == 12 and abs(mc["mean_bias_share_log2_perf"] - mean(shares)) < TOL,
        f"{mean(shares)} over {len(shares)}")
    recomputed = {"primary_endpoint": pos, "nontied": n, "p": p, "verdict": verdict, "mean_d": md,
                  "ci95": [md - half, md + half], "mean_bias_share": mean(shares),
                  "per_kernel_d": [round(x, 6) for x in diffs]}
    return checks, recomputed


def corruptions(rows_by_version, summary):
    def c_reorder(r, s):
        pk = s["per_version"]["v20"]["per_kernel"]
        pk["covariance"], pk["symm"] = pk["symm"], pk["covariance"]
    def c_score(r, s):
        next(x for x in r["v18"] if x["setting"] == "adapt_refit" and x["kernel"] == "fdtd-2d")["rmse"][0] += 0.5
    def c_member(r, s):
        for x in r["v20"]:
            if x["kernel"] == "symm":
                x["kernel"] = "2mm"
    def c_drop(r, s):
        r["v18"][:] = [x for x in r["v18"] if not (x["kernel"] == "trmm-opt" and x["repeat"] == 4)]
    def c_label(r, s):
        for x in r["v20"]:
            if x["kernel"] == "trmm-opt" and x["setting"] in ("adapt_refit", "adapt_offset"):
                x["setting"] = "adapt_offset" if x["setting"] == "adapt_refit" else "adapt_refit"
    def c_verdict(r, s):
        s["primary"]["verdict"] = "supported"
    def c_count(r, s):
        s["primary"]["sign_test"]["positive"] = 11
    tests = [("reorder: swap two kernels' per-kernel summaries", c_reorder),
             ("score change: one refit RMSE plus 0.5", c_score),
             ("membership change: rename a held-out kernel to a development kernel", c_member),
             ("membership change: drop one repeat row", c_drop),
             ("label flip: swap refit and offset labels on one kernel", c_label),
             ("label flip: verdict changed to supported", c_verdict),
             ("count change: positive count 10 to 11", c_count)]
    return tests


def run(run_name, out_path):
    rdir = os.path.join(PKG, "results", f"eval-{run_name}")
    files = {f"results/eval-{run_name}/{f}": os.path.join(rdir, f)
             for f in ("summary.json", "rows-v20.json", "rows-v18.json")}
    rows = {v: json.load(open(files[f"results/eval-{run_name}/rows-{v}.json"])) for v in COHORT}
    summary = json.load(open(files[f"results/eval-{run_name}/summary.json"]))
    data_sha = sha256(DATA_TAR)
    counts = {v: kept_counts(v) for v in COHORT}
    checks, recomputed = check_all(rows, summary, counts)
    checks.insert(0, {"name": "dataset tarball sha256 matches PROTOCOL.md", "ok": data_sha == DATA_SHA256,
                      "detail": data_sha})
    ext = json.load(open(os.path.join(PKG, "results", "extension-run.json")))
    if run_name == "main":
        listed = all(os.path.exists(os.path.join(PKG, o)) for o in ext["outputs"])
        checks.append({"name": "extension-run.json outputs exist, exit 0", "ok": listed and ext["exit_code"] == 0})
    ctests = []
    for name, fn in corruptions(rows, summary):
        r2, s2 = copy.deepcopy(rows), copy.deepcopy(summary)
        fn(r2, s2)
        try:
            bad, _ = check_all(r2, s2, counts)
            rejected = not all(c["ok"] for c in bad)
        except (KeyError, IndexError, ZeroDivisionError, StopIteration):
            rejected = True
        ctests.append({"name": name, "rejected": rejected})
    out = {"validator": "validate/validate_eval.py",
           "label": "separately implemented local validation",
           "inputs": {**{k: sha256(p) for k, p in files.items()},
                      "cache/datasets/hlsyn/HLSyn_data.tar.gz": data_sha},
           "passed": all(c["ok"] for c in checks),
           "n_checks": len(checks), "n_failed": sum(1 for c in checks if not c["ok"]),
           "checks": checks, "corruption_tests": ctests, "recomputed": recomputed}
    with open(out_path, "x") as f:
        json.dump(out, f, indent=1)
    print(json.dumps({k: out[k] for k in ("passed", "n_checks", "n_failed")}),
          sum(t["rejected"] for t in ctests), "of", len(ctests), "corruptions rejected")
    return out


if __name__ == "__main__":
    name = sys.argv[1] if len(sys.argv) > 1 else "main"
    run(name, sys.argv[2] if len(sys.argv) > 2 else os.path.join(PKG, "results", f"eval-{name}-validation.json"))
