# Environment

Setup on a fresh machine (macOS or Linux, Python 3.12 available to uv):

1. Install uv 0.11 or later.
2. `cd environment && uv sync` installs the pinned wheels from uv.lock into environment/.venv. No package is built from source.
3. Download HLSyn_data.tar.gz from https://github.com/UCLA-DM/HLSyn (commit 88ed5321811e5c9d838215f0a4f95f89b3ffcd02, file data/HLSyn_data.tar.gz) and set `DATA_TAR` in src/hlsyn_small.py to its path. The loader checks sha256 dfd9e2fc54d30f1ba23605a6ae2aac20ab5e2515fd73dae7b0a59a8c65faf821.
4. `environment/.venv/bin/python -m pytest -q tests` from the package root.

Run every model fit with `OMP_NUM_THREADS=1` on a shared machine. scikit-learn's gradient-boosting threads stall under heavy load.

The runners import `prt.integrity` from the local research toolkit for the seal check, receipts and no-overwrite file opening; on another machine, put that module on the path or replace the three calls.
