# Protocol: is 10-design adaptation on HLSyn mostly a per-kernel offset?

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `python3 -m prt seal` (results/freeze.json). The baseline and the discriminating-power check ran on a development slice before the seal (BASELINE_FIDELITY.md). Nothing in this protocol has been run on the evaluation cohort.

## Question

When a predictor of HLS design latency trained on seen kernels is adapted to a new kernel with 10 labeled designs (the HLSyn paper's Ind Adapt setting), does the gain come from correcting the kernel's overall latency level, or from learning how pragmas act within that kernel?

## Hypothesis

Calibration reading: the zero-shot model's error on a new kernel is mostly a constant shift in log2 latency, so adding the mean residual of the 10 designs to every zero-shot prediction (offset adaptation) matches refitting the model with those 10 designs (refit adaptation). The development slice leaned against this (refit won on 6 of 6 development kernels), so the expected outcome is that refit wins; the test is whether it wins on the evaluation cohort.

## Data

HLSyn released labels, HLSyn_data.tar.gz at commit 88ed5321811e5c9d838215f0a4f95f89b3ffcd02 (sha256 dfd9e2fc54d30f1ba23605a6ae2aac20ab5e2515fd73dae7b0a59a8c65faf821), CC BY-SA 4.0. Versions v20 (Vitis 2020.2, 28 kernels) and v18 (SDx 2018.3, 37 kernels). Kept: designs with valid=true and perf above 0. Inputs per design: 7 counts from the kernel's C source and 36 pragma-setting features. Targets: log2 PERF (primary) and the four util fractions.

## Evaluation cohort

Fixed now: the paper's 12 held-out kernels (Section 5.2). v2/v20: covariance, fdtd-2d-large, gemm-ncubed, gemm-p-large, symm, trmm-opt (94, 62, 186, 132, 69, 225 designs). v1/v18: doitgen-red, fdtd-2d, gemm-ncubed, jacobi-2d, stencil-3d, trmm-opt (counts not inspected). Per kernel, 30% of designs form the test set and the other 70% the adaptation pool. Development slice used before the seal: v20 kernels 2mm, correlation, doitgen, gemm-p, gesummv, spmv-crs held out, training on the other 16 non-evaluation v20 kernels. No evaluation kernel was fit or scored before the seal (results/exposure-ledger.md).

12 is the smallest cohort that clears the precision floor: with the exact sign test at alpha 0.05, the chance of a significant result when refit truly wins on 90% of kernels is 0.531 at 6 kernels, 0.775 at 9, 0.736 at 10, 0.697 at 11 and 0.889 at 12. The floor is 0.8, and the paper defines no more than 12 held-out kernels.

## Methods

Per tool version: pool the seen kernels, split each 70:15:15 (numpy seed 1000 times run seed plus kernel index), and train one scikit-learn HistGradientBoostingRegressor per target (300 iterations, learning rate 0.05, no early stopping, random_state 0) on the 70% part. For each held-out kernel and each of 5 repeats, draw 10 designs from its adaptation pool (fixed numpy seeds in src/hlsyn_small.py), then:

- Offset adaptation (extension arm): zero-shot prediction plus the mean of (label minus zero-shot prediction) over the 10 designs, per target.
- Refit adaptation (control): retrain the same model on the training set plus the 10 designs at sample weight 20.

Run command (not run): `cd <workspace>/toolkit && python3 -m prt heavy -- /usr/bin/env OMP_NUM_THREADS=1 <pkg>/environment/.venv/bin/python <pkg>/scripts/with_receipt.py <pkg>/results/receipt-eval-main.json.gz -- <pkg>/environment/.venv/bin/python <pkg>/scripts/run_eval.py main`.

## Control

Refit adaptation with the same 10 designs, the same base model and the same features. It is the strongest equally informed comparator available here: it sees exactly the labels the offset sees and can also change within-kernel structure.

## Primary endpoint

Per held-out kernel, d = RMSE(offset) minus RMSE(refit) on log2 PERF over its test designs, averaged over the 5 repeats. Endpoint: the number of the 12 kernels with d above 0, tested with an exact two-sided sign test. Numerical target: 10 or more of 12 non-tied kernels with one sign (p = 0.039).

## Analysis plan

- Independent unit: the held-out kernel (n = 12). Repeats and test designs are nested within a kernel and averaged first; the two versions share a few kernel names but are trained and scored separately and count as separate units.
- Minimum detectable effect and sample size: the sign test detects a 90% win share with probability 0.889 at n = 12 (calculation above). The development SD of d was 0.966, so a mean-difference test could not resolve a margin of 0.15 at any available n; that design was dropped before the seal.
- Discordant-pair floor: kernels with |d| under 0.01 count as ties and are dropped; at least 10 non-tied kernels are needed, otherwise the result is inconclusive.
- Equivalence margin for a tie: none; a tie is not claimable at this cohort size.
- Decision: p under 0.05 with most d above 0 means refit beats offset and the calibration reading is refuted; p under 0.05 with most d below 0 means offset beats refit and the reading is supported; anything else is inconclusive.
- Seeds: run seed 0 only; all split and sampling seeds derive from it.

## Secondary measures

- Mean of d over the 12 kernels with a 95% t interval (df 11).
- Mechanism check: mean zero-shot bias share on log2 PERF over the 12 kernels (squared mean error over mean squared error per kernel). The calibration reading predicts at least 0.5. The development slice gave 0.393 (per kernel 0.505, 0.930, 0.263, 0.611, 0.015, 0.033).
- Ordering per version: zero-shot RMSE above transductive, refit below zero-shot.
- The same summaries for util-DSP, util-BRAM, util-LUT and util-FF.

## Costs

Estimated 3 to 10 minutes of CPU with OMP_NUM_THREADS=1, under 100 MB of memory, no network. Not timed on the evaluation cohort.

## Rerun tolerance

A clean rerun with the same seal must give the same sign counts and verdict, and per-kernel d within 0.001 (the trees are seeded; small floating-point differences across thread counts are allowed).

## Failure handling

- The runner refuses to start if the seal check fails and refuses to overwrite an existing run directory.
- If the run crashes, its log and receipt are kept, the cause goes in AMENDMENT-1.md, and the rerun uses a new run name.
- If either version fails the ordering check (zero-shot above transductive, refit below zero-shot), the primary result is still reported, with that failure next to it.
- Any change to code, features, seeds or the endpoint after the seal is an amendment and a new run.

## Validation scope

This tests one small tree model on hand-made features, not the paper's encoders. A result says what 10-design adaptation fixes for this model on the released labels; it does not say what it fixes for the paper's GNN or transformer baselines. Released counts differ from the paper (v20: 28 kernels and 4,233 kept designs against 29 kernels and 5,027 regression designs in Table 4). Refit at weight 20 stands in for 10 epochs of fine-tuning. The v18 ordering was not checked before the seal.

## Unrun

- The sealed evaluation (`scripts/run_eval.py main`, command under Methods): unrun.
- A v18 development baseline: unrun, not part of the seal.
- Novelty search: not searched (quick depth).
- The clean rerun: unrun.
