"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ROOT = os.path.abspath(os.path.join(PKG, "..", ".."))
ARMS = ("ind", "adapt_offset", "adapt_refit", "diff_offset_minus_refit")


def resolve(rel):
    # The dataset tarball lives in the shared cache beside the projects folder, not inside the package.
    local = os.path.join(PKG, rel)
    return local if os.path.exists(local) else os.path.join(ROOT, rel)


def kernels():
    summary = json.load(open(os.path.join(PKG, "results", "eval-main", "summary.json")))
    rows = []
    for version in ("v20", "v18"):
        for name, rec in summary["per_version"][version]["per_kernel"].items():
            rows.append({"version": version, "kernel": name, **{a: f"{rec[a]:.3f}" for a in ARMS}})
    return rows
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(resolve(rel)) == digest, f"{rel} changed after {name}"
    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    data = {"schema": 1, "package_version": "1.0.0", "claims": [{k: c[k] for k in ("id", "text", "display_values")} for c in claims]}
    data["kernels"] = kernels()
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG))


if __name__ == "__main__":
    main()
