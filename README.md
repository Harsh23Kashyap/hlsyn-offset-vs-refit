# Offset versus refit adaptation on HLSyn held-out kernels

[Study website](https://harsh23kashyap.github.io/hlsyn-offset-vs-refit/)

A small sealed check on the released HLSyn labels (NeurIPS 2023 Datasets and Benchmarks, data at commit 88ed5321811e5c9d838215f0a4f95f89b3ffcd02). HLSyn's Table 5 shows that 10 labeled designs of an unseen kernel cut zero-shot error. This project asks whether most of that gain is a constant per-kernel shift.

## Question

On the paper's 12 held-out kernels (6 on v20, Vitis 2020.2; 6 on v18, SDx 2018.3), does adding the mean residual of 10 labeled designs to the zero-shot prediction (offset) match a refit on those same 10 designs (the control)?

## Finding

Refit beat offset on 10 of 12 held-out kernels, none tied (exact two-sided sign test p = 0.039), so for this model the gain is not just an offset. Offset did better on 2 kernels: v20 trmm-opt (d = -0.078) and v18 fdtd-2d (d = -0.136). Mean d (offset RMSE minus refit RMSE, log2 PERF) was 0.399, 95% t interval 0.194 to 0.604, n = 12.

| Version | Transductive | Zero-shot | Refit (control) | Offset |
|---|---|---|---|---|
| v20, 6 kernels | 0.831 | 4.642 | 1.509 | 1.989 |
| v18, 6 kernels | 0.775 | 3.104 | 1.437 | 1.756 |

Values are log2 PERF RMSE. The mean zero-shot bias share was 0.629 over 12 kernels, so most zero-shot error is a level shift, yet refit still won.

## What was reproduced, extended and built

- Reproduced: the paper's ordering (zero-shot above transductive, 10-design adaptation below zero-shot) in both tool versions, with a reimplemented model, not the paper's code.
- Extended and measured: the offset arm against the refit control, with a sign test sealed in PROTOCOL.md before the run.
- The site (website/) shows the paper's goal and method, the reproduction table, the data count gap, and a kernel bench: pick a held-out kernel, compare it with another, play through the kernels, and export a provenance record for one kernel.

## Run it

- Environment: see environment/README.md (`cd environment && uv sync`, then set the dataset path).
- Tests: `environment/.venv/bin/python -m pytest -q tests` (12 tests).
- Main run: `OMP_NUM_THREADS=1 environment/.venv/bin/python scripts/run_eval.py <run-name>` (666 s here).
- Validator: `python3 -B validate/validate_eval.py main "$(mktemp -d)/v.json"`.
- Rerun comparison: `python3 -B validate/compare_rerun.py main rerun`.
- Site: `cd website && npm ci && npm run build && npm run check && npm run preview`.

## Evidence labels

Primary and secondary results: actual local execution. Validator: separately implemented local validation (174 of 174 checks, 7 of 7 planted corruptions rejected). Rerun: clean rerun (byte identical, 1,566 fields). Site: locally QA checked. Encoder baselines: unrun.

## Limits

- One gradient-boosted tree per target on 43 hand-made features. Results cover this model, not the paper's GNN or transformer encoders.
- Refit at sample weight 20 stands in for 10 epochs of fine-tuning.
- The released v20 data has 28 kernels and 4,233 kept designs; the paper's Table 4 lists 29 kernels and 5,027 regression designs.
- Absolute RMSE is not comparable with the paper. One seed.

## Licenses and credits

Our code is MIT (LICENSE). The HLSyn data is CC BY-SA 4.0 and is not redistributed here. See DATA_AND_LICENSES.md and THIRD_PARTY_NOTICES.md.

Written by Harsh Kashyap with AI assistance. Not affiliated with or endorsed by the HLSyn authors or UCLA.
