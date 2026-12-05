"""Check an exported kernel record against the site's data.json and claims.json. Exit 0 only if every field matches."""
import json
import os
import sys

SITE = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PKG = os.path.dirname(SITE)
FIELDS = ("version", "kernel", "ind", "adapt_offset", "adapt_refit", "diff_offset_minus_refit")


def load_data():
    for rel in ("dist/data.json", "public/data.json"):
        path = os.path.join(SITE, rel)
        if os.path.exists(path):
            return json.load(open(path))
    raise SystemExit("FAIL no data.json in website/dist or website/public")


def check(record_path):
    rec = json.load(open(record_path))
    data = load_data()
    claim_ids = {c["id"] for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    if rec.get("schema") != 1:
        problems.append("schema is not 1")
    if rec.get("package_version") != data["package_version"]:
        problems.append("package_version differs from data.json")
    if rec.get("data_sha256") != data["data_sha256"]:
        problems.append("data_sha256 differs from data.json")
    ids = rec.get("claim_ids") or []
    if not ids or any(i not in claim_ids for i in ids):
        problems.append(f"claim ids {ids} not all in claims.json")
    rows = {(k["version"], k["kernel"]): k for k in data["kernels"]}
    body = rec.get("record", {})
    for side in ("kernel", "compare"):
        row = body.get(side)
        if not isinstance(row, dict):
            problems.append(f"record.{side} missing")
            continue
        ref = rows.get((row.get("version"), row.get("kernel")))
        if ref is None:
            problems.append(f"record.{side} names an unknown kernel")
            continue
        for f in FIELDS:
            if row.get(f) != ref[f]:
                problems.append(f"record.{side}.{f} {row.get(f)!r} != {ref[f]!r}")
    if body.get("unit") != "log2 PERF RMSE":
        problems.append("unit is not log2 PERF RMSE")
    return problems


def main():
    if len(sys.argv) != 2:
        raise SystemExit("usage: check_export.py <record.json>")
    problems = check(sys.argv[1])
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
