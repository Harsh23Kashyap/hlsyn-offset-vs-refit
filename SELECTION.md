# Paper selection

Quick depth: two candidates looked at, the first one that passed the feasibility gate taken. Gate: CPU-only Apple laptop, free tools, pip code or a small reimplementation, public data, primary experiment under 30 minutes on a CPU including its clean rerun, no HLS or FPGA tool build, no wall-clock claim. Checked 2026-12-01.

## Candidate 1: Learning to Compare Hardware Designs for High-Level Synthesis

- Venue and year: MLCAD 2024 (ACM/IEEE Symposium on Machine Learning for CAD), DOI 10.1145/3670474.3685940
- Authors: Yunsheng Bai, Atefeh Sohrabizadeh, Zijian Ding, Rongjian Liang, Weikai Li, Ding Wang, Haoxing Ren, Yizhou Sun, Jason Cong. Jason Cong is last author, 9 of 9 (arXiv metadata). The paper is listed on the VAST lab publications page.
- Open access: https://arxiv.org/abs/2409.13138 (v2)
- Code: none found. The arXiv abstract page has no GitHub link, the VAST publications entry has no code link, and two guessed repository paths returned 404 for README and LICENSE. Not searched further (quick depth).
- Data: not checked, since the artifact gate already failed.
- Gate: authorship pass, access pass, artifact fail. Its evaluation also ranks designs and runs design space exploration whose top designs are checked with the HLS tool, which this laptop cannot run.
- Result: fails the gate; not scored.

## Candidate 2: Towards a Comprehensive Benchmark for High-Level Synthesis Targeted to FPGAs (HLSyn)

- Venue and year: NeurIPS 2023, Datasets and Benchmarks Track, DOI 10.52202/075280-1962
- Authors: Yunsheng Bai, Atefeh Sohrabizadeh, Zongyue Qin, Ziniu Hu, Yizhou Sun, Jason Cong; all listed under "Department of Computer Science, University of California, Los Angeles" on the paper's first page. Jason Cong is last author, 6 of 6.
- Open access: https://proceedings.neurips.cc/paper_files/paper/2023/file/8dfc3a2720a4112243a285b98e0d4415-Paper-Datasets_and_Benchmarks.pdf (12 pages). OpenReview copy https://openreview.net/pdf?id=HvcLKgtbco is behind a bot check.
- Data: https://github.com/UCLA-DM/HLSyn, file data/HLSyn_data.tar.gz (1,364,845 bytes, commit 88ed5321811e5c9d838215f0a4f95f89b3ffcd02). The repository has no LICENSE file; its README has a "License" section that reads "CC BY-SA 4.0 license". Counted locally: v18 has 37 kernels and 27,867 designs (8,279 with valid=true); v20 has 28 kernels and 13,729 designs (4,249 with valid=true).
- Code: baseline code at https://github.com/ZongyueQin/HLSyn (baselines/). No LICENSE file was found (raw LICENSE returned 404) and the README states no license. It stays in private/ if used at all; the model to run will be reimplemented.
- Feasibility gate:
  - authorship: pass (Cong last author, UCLA affiliation on the paper)
  - access: pass (open proceedings PDF)
  - artifact: pass for data (CC BY-SA 4.0); code unlicensed, so reimplement
  - data: pass, 1.4 MB, public, already in the shared cache
  - compute fit: pass by estimate. The released design labels are JSON; a small reimplemented model (pragma-setting features, or a 2-layer graph network on the released graphs) trained on about 4,249 valid v20 designs should take minutes on a CPU. This is an estimate, not a timing; nothing has run.
  - scale: the full v20 dataset fits on the laptop, so no downscaling of data. The model is smaller than the paper's 512-dimension encoders trained for 1,000 epochs, so absolute RMSE will differ; the result to test is the pattern across settings.
- Result to reproduce: the gap between transductive testing (kernels seen in training), zero-shot inductive testing on six held-out kernels, and few-shot adaptation with 10 designs per held-out kernel (Table 5 and Observation 4). The paper reports that every one of its 10 baselines has higher regression RMSE on held-out kernels than on seen kernels, and that adaptation with 10 designs lowers it (for example GNN-DSE on Vitis v2: 0.5816 transductive, 3.6764 inductive, 1.5546 after adaptation).
- Substance scores: scientific value 20/30, centrality 18/25 (benchmark from his lab, him as last author), headroom 14/20 (the paper states there is no consistent winner and generalization is open), scale invariance 12/15 (whole dataset fits; models are smaller), application and fit 6/10. Total 70/100.

## Chosen paper

Chosen paper: Towards a Comprehensive Benchmark for High-Level Synthesis Targeted to FPGAs (HLSyn), NeurIPS 2023 Datasets and Benchmarks Track. It is the first of the two candidates that passed the gate. Its data is public, licensed and 1.4 MB, its main result is a prediction-error pattern rather than a timing, and it needs no HLS or FPGA tool.

## Known risks

- The released counts differ from the paper: the paper's Table 3 says 29 Vitis kernels and Table 4 says 14,273 designs for classification and 5,027 for regression; the released v20 JSON has 28 kernels, 13,729 designs and 4,249 with valid=true. The README says designs with valid=false and perf not 0 can still be used for regression, which may explain part of the regression gap. Recorded as an open question in READ_COVERAGE.json.
- The paper does not list which designs fell into its 70:15:15 split, so the transductive numbers cannot be matched design for design.
