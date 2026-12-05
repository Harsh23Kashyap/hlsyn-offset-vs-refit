# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-01 before the baseline ran. Verdict was added after.

## Reported

- Source: HLSyn paper, Table 5 (regression RMSE) and Observation 4 in Section 5.3.
- In 20 of 20 (method, tool version) rows, inductive zero-shot RMSE on six held-out kernels is higher than transductive RMSE on seen kernels, and adaptation with 10 designs per held-out kernel lowers RMSE below the zero-shot value. Example, GNN-DSE on v2 (Vitis 2020.2): 0.5816 transductive, 3.6764 inductive, 1.5546 after adaptation.
- The authors release labels and graphs but no trained models, predictions or logs, so there is no released output to replay. The baseline is a fresh small run.

## Ours

- Data: released v20 (Vitis 2020.2) design JSON from the HLSyn repository tarball (sha256 dfd9e2fc...f821), valid designs with perf above 0: 4,233 designs over 28 kernels. The paper reports 5,027 regression designs over 29 kernels (Table 4); 16 valid spmv-crs designs with perf 0 are dropped because log2 is undefined.
- Model: gradient-boosted trees (scikit-learn HistGradientBoostingRegressor, 300 iterations, learning rate 0.05), one per target, on 7 kernel-source counts and 36 pragma-setting features. The paper's models are 512-dimension code or graph encoders trained for 1,000 epochs. This is a reimplementation of the evaluation protocol, not of any baseline model.
- Targets: log2 of PERF (cycles) and the four util fractions. The paper does not state its normalization, so absolute RMSE is not comparable. Fidelity is judged on log2 PERF.
- Adaptation: refit on the training set plus the 10 sampled designs at sample weight 20, in place of 10 epochs of gradient fine-tuning.
- Development slice only: the six paper held-out kernels are not used. Six development kernels drawn from the other 22 with numpy seed 0 (2mm, correlation, doitgen, gemm-p, gesummv, spmv-crs) play the held-out role; the remaining 16 kernels are split 70:15:15. Five adaptation repeats, seed 0.

## Tolerance

Fixed before running. The baseline reproduces the reported ordering if all three hold on log2 PERF:

1. Mean inductive RMSE over the six development kernels is above transductive RMSE.
2. Inductive RMSE is above transductive RMSE for at least 4 of 6 development kernels.
3. Mean refit-adaptation RMSE (over 6 kernels by 5 repeats) is below mean inductive RMSE.

Absolute values are not compared with the paper. If any of the three fails, the design is changed before the seal and the change is recorded here.

## Verdict

Within tolerance on all three criteria. Run 2026-12-01, actual local execution on the development slice, receipt results/receipt-baseline-dev-attempt2.json.gz, outputs results/baseline-dev/summary.json and rows.json, log results/baseline-dev-attempt2.log, 135 seconds.

| Setting | log2 PERF RMSE | Test designs |
|---|---|---|
| Transductive (16 seen kernels, pooled 15% split) | 0.615 | 366 |
| Inductive zero-shot, mean of 6 development kernels | 3.515 | 303 |
| Refit adaptation, mean of 6 kernels by 5 repeats | 1.598 | 303 per repeat |

1. Mean inductive RMSE 3.515 is above transductive 0.615: pass.
2. Inductive RMSE is above 0.615 for 6 of 6 development kernels (2mm 4.520, correlation 7.709, doitgen 1.386, gemm-p 3.543, gesummv 0.732, spmv-crs 3.201): pass.
3. Mean refit-adaptation RMSE 1.598 is below 3.515: pass.

The numbers are on a different scale and model from the paper's Table 5 and are not compared with it. Only v20 was checked; the v18 ordering was not run before the seal.

Attempt 1 of the same command was stopped by hand after about 15 minutes at 5 to 18% CPU, because scikit-learn's OpenMP threads were contending with a machine load average of 72 on 14 cores. It wrote no results; its receipt is kept at results/receipt-baseline-dev-attempt1-killed.json.gz. Attempt 2 set OMP_NUM_THREADS=1 and changed nothing else.

## Discriminating-power check

One calculation on the development slice (results/baseline-dev/summary.json, power_check). Per-kernel difference RMSE(offset) minus RMSE(refit), log2 PERF, mean over 5 repeats: 2mm 0.008, correlation 0.559, doitgen 0.315, gemm-p 0.634, gesummv 0.107, spmv-crs 2.615. Mean 0.706, SD 0.966 over 6 kernels, so the 95% t interval half-width at 6 kernels is 1.014.

The planned design (mean difference over the paper's 6 v2 held-out kernels with an equivalence margin of 0.15) cannot resolve its endpoint: the half-width is about 7 times the margin, and reaching 0.15 at this SD would take about 170 kernels. The design was changed before the seal:

- Cohort widened to the paper's 12 held-out kernels (6 for v2 and 6 for v1), each version trained on its own seen kernels.
- Primary endpoint changed to an exact two-sided sign test on the 12 per-kernel differences, which the spmv-crs outlier cannot dominate. With 12 non-tied kernels, 10 or more of one sign gives p = 0.039. If the true share of kernels where refit wins is 0.9, the chance of 10 or more of 12 is 0.889; at 0.8 it is 0.558; at 0.7 it is 0.253. The development slice showed 6 of 6.
- The equivalence claim (a tie within 0.15) is dropped as not resolvable at any available cohort size; the mean difference with its interval is kept as a secondary measure.
