# Findings: is 10-design adaptation on HLSyn mostly a per-kernel offset?

Paper: HLSyn (NeurIPS 2023 Datasets and Benchmarks), released labels at commit 88ed5321811e5c9d838215f0a4f95f89b3ffcd02. Model: one small gradient-boosted tree model per target on 7 source counts and 36 pragma features, written fresh for this check. It is not the paper's GNN or transformer encoders.

## Primary result

Refit adaptation beat offset adaptation on 10 of 12 held-out kernels (none tied, exact two-sided sign test p = 0.039). That meets the sealed target of 10 or more of 12 with one sign, so the calibration reading is refuted for this model. The reading said that adding the mean residual of the 10 labeled designs to the zero-shot prediction would match a refit on those same 10 designs. Label: actual local execution, then separately implemented local validation and a clean rerun.

- Endpoint: per kernel, d = RMSE(offset) minus RMSE(refit) on log2 PERF, averaged over 5 draws of 10 designs. The 12 kernels are the paper's held-out sets: 6 on v20 (Vitis 2020.2) and 6 on v18 (SDx 2018.3).
- The two kernels where offset did better: v20 trmm-opt (d = -0.078) and v18 fdtd-2d (d = -0.136). No kernel fell under the tie threshold of 0.01.
- Mean d over 12 kernels: 0.399 log2 PERF RMSE, 95% t interval 0.194 to 0.604 (secondary measure).

## Control beside it

The control is refit adaptation: the same base model retrained on the training set plus the 10 designs at sample weight 20. It sees exactly the labels the offset arm sees.

| Version | Transductive | Zero-shot | Refit (control) | Offset (extension) |
|---|---|---|---|---|
| v20, 6 kernels | 0.831 | 4.642 | 1.509 | 1.989 |
| v18, 6 kernels | 0.775 | 3.104 | 1.437 | 1.756 |

Values are log2 PERF RMSE; adaptation values are means over 6 kernels by 5 repeats. Both versions show the paper's ordering (Table 5, Observation 4): zero-shot error is above transductive error, and 10-design adaptation brings it below zero-shot. Both adaptation arms land well under zero-shot. Offset is the weaker of the two in both versions.

## Mechanism check

The mean zero-shot bias share on log2 PERF was 0.629 over 12 kernels. The bias share is squared mean error over mean squared error, per kernel. The calibration reading predicted at least 0.5, so this check agrees with it: most of the zero-shot error is a level shift. Refit still wins on 10 of 12 kernels. So removing the shift leaves a within-kernel error that refit reduces and a constant offset cannot. The development slice gave 0.393 on 6 different kernels.

## Resource targets (secondary)

For the four util fractions, refit had lower RMSE than offset on 12 of 12 kernels for DSP, 12 of 12 for BRAM, 10 of 12 for LUT and 9 of 12 for FF. No sign test or tie rule was fixed for these targets, so they are descriptive only.

## What failed

- The planned design was a mean-difference equivalence test on the 6 v20 held-out kernels with a margin of 0.15. The development slice showed it could not work: SD of d was 0.966, giving a 95% half-width of 1.014 at 6 kernels. It was dropped before the seal in favor of the sign test over 12 kernels.
- The first development baseline attempt was stopped after about 15 minutes with no output, because OpenMP threads were contending with a machine load average of 72 on 14 cores. Every later run set OMP_NUM_THREADS=1.
- The sealed run took 666 s against an estimate of 3 to 10 minutes.

## Checks on the result

- Validator (validate/validate_eval.py, imports nothing from the model code): 174 of 174 checks passed on the main run, and 7 of 7 planted corruptions were rejected. It recomputed 10 of 12, p = 0.039, refuted.
- Clean rerun: same locked environment, no bytecode reuse. All three output files were byte identical to the main run (1,566 fields compared, max per-kernel d difference 0.0). The validator passed 173 of 173 checks on the rerun.

## Limits

- One small tree model on hand-made features. The result covers what 10-design adaptation fixes for this model. It does not cover the paper's encoders.
- Refit at sample weight 20 stands in for the paper's 10 epochs of fine-tuning.
- The released v20 data has 28 kernels and 4,233 kept designs. Table 4 of the paper lists 29 kernels and 5,027 regression designs. 16 valid spmv-crs designs with perf 0 were dropped because log2 is undefined.
- Absolute RMSE is not comparable with the paper, which does not state its target normalization.
- One run seed (0). The v18 ordering was not checked before the seal.
- 12 kernels is the paper's full held-out set. The sign test had power 0.889 at a true 90% win share and 0.558 at 80%.

## Unrun

- The same test with the paper's GNN-DSE or transformer baselines: unrun. Their code has no license and was not downloaded.
- A v18 development baseline: unrun.
- Other run seeds: unrun.
- Novelty search on offset versus refit adaptation for HLS predictors: not searched (quick depth).
