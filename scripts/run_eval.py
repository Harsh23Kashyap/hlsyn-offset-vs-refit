"""Sealed evaluation runner: python scripts/run_eval.py <run-name>. Checks the seal and never overwrites a run."""
import json
import os
import sys
import time

from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import hlsyn_small as h  # noqa: E402
from prt import integrity  # noqa: E402

SEED = 0
TIE = 0.01
MIN_NONTIED = 10
ALPHA = 0.05


def verdict(sign):
    """Refit better than offset (calibration reading refuted), offset better (supported), or inconclusive."""
    if sign["n"] < MIN_NONTIED or sign["p"] >= ALPHA:
        return "inconclusive"
    return "refuted" if sign["positive"] > sign["n"] - sign["positive"] else "supported"


def main(run_name):
    problems = integrity.check_seal(PKG)
    if problems:
        raise SystemExit(f"seal check failed: {problems}")
    out_dir = os.path.join(PKG, "results", f"eval-{run_name}")
    if os.path.exists(out_dir):
        raise SystemExit(f"refusing to overwrite {out_dir}")
    os.makedirs(out_dir)
    progress = os.path.join(out_dir, "progress.jsonl")
    integrity.append_progress(progress, {"event": "start", "t": time.time()})
    per_version, diffs, shares = {}, [], []
    for version, heldout in h.EVAL_BY_VERSION.items():
        data = h.load(version)
        seen = sorted(k for k in data if k not in heldout)
        rows = h.evaluate(data, seen, heldout, seed=SEED)
        with integrity.open_new(os.path.join(out_dir, f"rows-{version}.json"), "x") as f:
            json.dump(rows, f, indent=1)
        summary = h.summarize(rows, target=0)
        summary["ordering"] = {"ind_above_trans": summary["ind"] > summary["trans"],
                               "refit_below_ind": summary["adapt_refit"] < summary["ind"]}
        summary["secondary_util"] = {t: h.summarize(rows, target=j) for j, t in enumerate(h.TARGETS) if j > 0}
        per_version[version] = summary
        diffs += [v["diff_offset_minus_refit"] for v in summary["per_kernel"].values()]
        shares += [r["bias_share"][0] for r in rows if r["setting"] == "ind"]
        integrity.append_progress(progress, {"event": "version_done", "version": version, "t": time.time()})
    sign = h.sign_test(diffs, TIE)
    t_crit = float(stats.t.ppf(0.975, len(diffs) - 1))
    mean, half, sd = h.paired_ci(diffs, t_crit)
    result = {
        "primary": {"endpoint": "held-out kernels (of 12) where offset RMSE exceeds refit RMSE, log2 PERF",
                    "sign_test": sign, "tie": TIE, "min_nontied": MIN_NONTIED, "alpha": ALPHA,
                    "verdict": verdict(sign)},
        "secondary_mean_diff": {"mean": mean, "sd": sd, "ci95": [mean - half, mean + half], "n": len(diffs)},
        "mechanism_check": {"mean_bias_share_log2_perf": sum(shares) / len(shares), "threshold": 0.5,
                            "n_kernels": len(shares)},
        "per_version": per_version,
    }
    with integrity.open_new(os.path.join(out_dir, "summary.json"), "x") as f:
        json.dump(result, f, indent=1)
    integrity.append_progress(progress, {"event": "done", "t": time.time()})
    print(json.dumps(result["primary"], indent=1))


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("usage: run_eval.py <run-name>")
    main(sys.argv[1])
