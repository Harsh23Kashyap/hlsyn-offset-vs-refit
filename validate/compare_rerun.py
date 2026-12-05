"""Compare the clean rerun with the sealed main run by the PROTOCOL.md Rerun tolerance rule.

Exact: sign test n, positive count, p and verdict. Tolerance 0.001: per-kernel d on log2 PERF.
Also reported at 0.001: every row RMSE and bias share, every summary number. Timings are excluded.
Usage: python3 validate/compare_rerun.py <main-run> <rerun-run>
"""
import hashlib
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = 0.001


def load(run):
    d = os.path.join(PKG, "results", f"eval-{run}")
    return {f: json.load(open(os.path.join(d, f))) for f in ("summary.json", "rows-v20.json", "rows-v18.json")}


def walk(a, b, path, diffs, n):
    if isinstance(a, dict) and isinstance(b, dict):
        if sorted(a) != sorted(b):
            diffs.append({"path": path, "main": sorted(a), "rerun": sorted(b)})
        for k in sorted(set(a) & set(b)):
            walk(a[k], b[k], f"{path}.{k}", diffs, n)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            diffs.append({"path": path, "main": len(a), "rerun": len(b)})
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", diffs, n)
    elif isinstance(a, float) or isinstance(b, float):
        n[0] += 1
        if not (isinstance(a, (int, float)) and isinstance(b, (int, float))) or abs(a - b) > TOL:
            diffs.append({"path": path, "main": a, "rerun": b})
    else:
        n[0] += 1
        if a != b:
            diffs.append({"path": path, "main": a, "rerun": b})


def main(main_run, rerun_run):
    m, r = load(main_run), load(rerun_run)
    diffs, n = [], [0]
    for f in m:
        walk(m[f], r[f], f, diffs, n)
    pm, pr = m["summary.json"]["primary"], r["summary.json"]["primary"]
    exact_ok = pm["sign_test"] == pr["sign_test"] and pm["verdict"] == pr["verdict"]
    max_d = 0.0
    for v in ("v20", "v18"):
        a = m["summary.json"]["per_version"][v]["per_kernel"]
        b = r["summary.json"]["per_version"][v]["per_kernel"]
        for k in a:
            max_d = max(max_d, abs(a[k]["diff_offset_minus_refit"] - b[k]["diff_offset_minus_refit"]))
    max_abs = 0.0
    for f in ("rows-v20.json", "rows-v18.json"):
        for x, y in zip(m[f], r[f]):
            max_abs = max([max_abs] + [abs(p - q) for p, q in zip(x["rmse"], y["rmse"])])
    identical = all(hashlib.sha256(open(os.path.join(PKG, "results", f"eval-{main_run}", f), "rb").read()).digest()
                    == hashlib.sha256(open(os.path.join(PKG, "results", f"eval-{rerun_run}", f), "rb").read()).digest()
                    for f in m)
    out = {"exact_ok": exact_ok, "max_abs_per_kernel_d_diff": max_d, "max_abs_row_rmse_diff": max_abs,
           "fields_compared": n[0], "differences": diffs, "byte_identical": identical,
           "matched": exact_ok and max_d <= TOL and not diffs}
    print(json.dumps(out, indent=1))
    return out


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
