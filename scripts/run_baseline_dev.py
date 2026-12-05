"""Development-slice baseline and discriminating-power check. Never touches the evaluation kernels."""
import json
import os
import sys
import time

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, "../../toolkit")
import hlsyn_small as h  # noqa: E402
from prt import integrity  # noqa: E402

T_975_DF5 = 2.5706


def main():
    out_dir = os.path.join(PKG, "results", "baseline-dev")
    if os.path.exists(out_dir):
        raise SystemExit(f"refusing to overwrite {out_dir}")
    started = time.time()
    data = h.load()
    nonev = sorted(k for k in data if k not in h.EVAL_KERNELS)
    dev = sorted(np.random.default_rng(0).choice(nonev, 6, replace=False).tolist())
    seen = [k for k in nonev if k not in dev]
    assert not set(dev) & set(h.EVAL_KERNELS) and not set(seen) & set(h.EVAL_KERNELS)
    rows = h.evaluate(data, seen, dev, seed=0)
    summary = h.summarize(rows, target=0)
    diffs = [v["diff_offset_minus_refit"] for v in summary["per_kernel"].values()]
    mean, half, sd = h.paired_ci(diffs, T_975_DF5)
    summary["power_check"] = {"unit": "development kernel", "n": len(diffs), "mean_diff": mean, "sd_diff": sd,
                              "ci95_half_width": half, "t_crit": T_975_DF5}
    summary["dev_kernels"], summary["seen_kernels"] = dev, seen
    summary["seconds"] = round(time.time() - started, 2)
    with integrity.open_new(os.path.join(out_dir, "rows.json"), "x") as f:
        json.dump(rows, f, indent=1)
    with integrity.open_new(os.path.join(out_dir, "summary.json"), "x") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
