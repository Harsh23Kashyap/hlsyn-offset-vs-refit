# Feasibility

Checked 2026-12-01 on the Apple laptop (arm64, 14 cores, macOS 26), CPU only.

## Tools

| Tool | Version | Source |
|---|---|---|
| uv | 0.11.31 | Homebrew |
| Python | 3.12.13 | uv-managed interpreter |
| numpy | 2.2.6 | PyPI wheel |
| scikit-learn | 1.6.1 | PyPI wheel |
| scipy | 1.18.1 | PyPI wheel (scikit-learn dependency) |
| pytest | 8.3.5 | PyPI wheel |

Install command actually used: `cd environment && uv sync` (wheels only, `no-build = true`). Lockfile: environment/uv.lock (sha256 32d302863524a4588327aa33085b496823e5ee50f6f7ed053542dfff216d4c35).

## Pinned inputs

- HLSyn_data.tar.gz from https://github.com/UCLA-DM/HLSyn at commit 88ed5321811e5c9d838215f0a4f95f89b3ffcd02, 1,364,845 bytes, sha256 dfd9e2fc54d30f1ba23605a6ae2aac20ab5e2515fd73dae7b0a59a8c65faf821, read in place from the shared cache. The loader checks the sha256 and refuses a mismatch.
- No third-party code is used. The model and the evaluation are written fresh in src/hlsyn_small.py; the unlicensed baseline repository was not downloaded.

## Preflight

- `environment/.venv/bin/python -m pytest -q tests`: 12 passed.
- Loader: v20 has 28 kernels and 4,233 valid designs with perf above 0; v18 loads all 37 kernels, including the 6 v1 held-out kernels.
- Development baseline: 135 seconds wall time with OMP_NUM_THREADS=1 under a machine load average near 72. Without the thread cap the same run made no progress in 15 minutes.
- Sealed evaluation cost, estimated and not timed: v20 trains on 22 kernels instead of 16 and v18 on 31 kernels with about twice as many designs, so roughly 3 to 10 minutes in total with OMP_NUM_THREADS=1.

## Fit

Data is 1.4 MB compressed; peak memory in the baseline was under 100 MB. Nothing needs an HLS tool, a GPU or a network connection after the download.
