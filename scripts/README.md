# scripts

- run_baseline_dev.py: development-slice baseline on 6 development kernels.
- run_eval.py <run-name>: the sealed evaluation over the 12 held-out kernels; writes results/eval-<run-name>/.
- with_receipt.py <receipt> -- <command>: runs a command and writes a gzipped receipt.

Run model fits with OMP_NUM_THREADS=1.
