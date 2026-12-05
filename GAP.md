# Gap

## Demonstrated

The HLSyn paper (NeurIPS 2023 Datasets and Benchmarks) releases labels for 42 HLS kernels from PolyBench and MachSuite under two AMD/Xilinx tool versions and benchmarks 10 learned predictors of design quality. In Table 5, on six held-out kernels per tool version, every one of the 20 (method, version) rows has higher zero-shot regression RMSE than transductive RMSE on seen kernels, and adapting with 10 labeled designs per held-out kernel lowers RMSE again (GNN-DSE on v2: 0.5816, 3.6764, 1.5546). Assumptions: one 70:15:15 split of the seen kernels (not released), five adaptation repeats, a target normalization the paper does not state, and labels limited to the AutoDSE-explored part of each design space.

## Reproducible here

- The released v20 labels (4,233 valid designs with perf above 0 over 28 kernels) fit in memory and a tree model trains in seconds per target on a CPU.
- The ordering of settings (transductive below zero-shot, adaptation below zero-shot) can be tested with a small reimplemented model. The paper's absolute RMSE cannot, because its encoders, normalization and split are not reproducible here, and the released counts differ from Tables 3 and 4 (28 kernels and 4,249 valid designs released, against 29 kernels and 5,027 regression designs reported).
- No HLS tool is needed, since all labels are precomputed.

## Weakness

The paper reports that adaptation with 10 designs helps and states that "adaptation is necessary", but it does not say what the 10 designs fix. Two readings predict the same Table 5 numbers: the zero-shot model gets the ordering of designs within a new kernel right but misplaces the whole kernel's level (a calibration error that one constant per target would fix), or it gets the within-kernel ordering wrong and the 10 designs teach new structure. The paper does not separate these, and Table 8 reports only per-kernel RMSE after adaptation, not its decomposition.

## Prior work

Not searched at quick depth. The closest work met in the reading is the paper itself (Section 5.2 adaptation setting, Tables 5 and 8) and GNN-DSE, the paper's graph baseline from the same group, which this package did not read. Whether a later paper already decomposes HLS predictor transfer error into a per-kernel offset and a within-kernel part is unknown here.

## Outcomes

- Useful: a per-kernel constant shift fitted on the 10 designs (offset adaptation) reaches refit-adaptation RMSE within the equivalence margin, or beats it. That says the transfer gap in this setup is mostly calibration, which costs one number per target per kernel.
- Also useful: offset adaptation is worse than refit by more than the margin, which says the 10 designs carry within-kernel structure.
- Tie that is not informative: the interval on the difference spans both the margin and zero, so neither reading is supported.
- Failure: the baseline does not show the paper's ordering on the development slice, in which case the comparison is not run.
