"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    summary = json.load(open(os.path.join(PKG, "results", "eval-main", "summary.json")))
    seen = 0
    for row in data["kernels"]:
        rec = summary["per_version"][row["version"]]["per_kernel"].get(row["kernel"])
        if rec is None:
            problems.append(f"kernel {row['version']} {row['kernel']} not in summary.json")
            continue
        seen += 1
        for arm in ("ind", "adapt_offset", "adapt_refit", "diff_offset_minus_refit"):
            if row[arm] != f"{rec[arm]:.3f}":
                problems.append(f"{row['version']} {row['kernel']} {arm} {row[arm]} differs from summary.json")
        cell = f"{row['kernel']} {row['ind']}, {row['adapt_offset']}, {row['adapt_refit']}, d = {row['diff_offset_minus_refit']}"
        if cell not in claims["C13"]["text"]:
            problems.append(f"{row['kernel']} row is not stated in claim C13")
    if seen != 12:
        problems.append(f"{seen} kernels projected, expected 12")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
