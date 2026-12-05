# Exposure ledger

What was seen of the evaluation cohort (the six paper v2 held-out kernels: covariance, fdtd-2d-large, gemm-ncubed, gemm-p-large, symm, trmm-opt) before the seal.

| Date | What | Evaluation kernels touched | Detail |
|---|---|---|---|
| 2026-12-01 | Data inspection | all 28 v20 kernels | Printed per-kernel design counts, valid counts, min and max PERF, and pragma slot counts for every kernel, including the six evaluation kernels. No model was fit or scored on them. |
| 2026-12-01 | Design count check | six evaluation kernels | Printed valid designs with perf above 0: 94, 62, 186, 132, 69, 225 (768 total). |
| 2026-12-01 | Baseline and discriminating-power check | none | Run on the development slice only (six development kernels from the other 22; training on the remaining 16). |
| 2026-12-01 | Seal | none | results/freeze.json written at 23:14 +0530; evaluation kernels still not fit or scored. |
