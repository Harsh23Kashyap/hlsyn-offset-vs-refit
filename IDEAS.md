# Ideas

## Candidates

1. Offset-only adaptation: keep the zero-shot model and add the mean residual of the 10 adaptation designs, per target. Tests whether adaptation is calibration.
2. Rank-only evaluation: score held-out kernels by Kendall tau within each kernel instead of RMSE, to see whether zero-shot models already order designs well even when RMSE is high.
3. Adaptation-size curve: 1, 3, 10 and 30 designs per held-out kernel, to find where the gain levels off.
4. Kernel-level feature ablation: drop the kernel-source counts and see whether the zero-shot gap grows, which would locate the transfer signal in the source features.
5. Version transfer: train on v18 (SDx 2018.3) labels and adapt to v20 (Vitis 2020.2) for kernels present in both.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the HLSyn paper itself, whose Section 5.2 defines the 10-design adaptation setting and whose Table 8 reports per-kernel adaptation RMSE without separating a constant shift from within-kernel error. No claim of novelty is made.

## Chosen hypothesis

Candidate 1. Mechanism: the zero-shot model misplaces a new kernel's overall latency level because problem size and loop structure differ from seen kernels, while pragma effects within a kernel transfer. If that holds, most of the zero-shot squared error on log2 PERF is the squared mean error for that kernel (the bias share), and a constant shift fitted on 10 designs closes most of the gap that refit adaptation closes.

Outcomes that can be told apart, on log2 PERF RMSE averaged over 5 repeats per held-out kernel:

- Supported: mean (offset minus refit) has a 95% interval inside plus or minus 0.15 log2 units, or entirely below 0.
- Refuted: the interval lies entirely above 0.15.
- Inconclusive: any other interval.

Mechanism check: the mean zero-shot bias share on log2 PERF over the held-out kernels. The calibration reading predicts at least 0.5; a value under 0.5 with a supported primary result would mean the offset helps for another reason, and is reported as such.
