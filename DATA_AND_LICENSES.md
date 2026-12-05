# Data and licenses

- HLSyn dataset: https://github.com/UCLA-DM/HLSyn, commit 88ed5321811e5c9d838215f0a4f95f89b3ffcd02, file data/HLSyn_data.tar.gz (1.4 MB), sha256 dfd9e2fc54d30f1ba23605a6ae2aac20ab5e2515fd73dae7b0a59a8c65faf821. License CC BY-SA 4.0. Not redistributed in this repository. Results, the site's data.json and per-kernel tables are numbers computed from its labels.
- HLSyn paper: NeurIPS 2023 Datasets and Benchmarks. Cited, not copied.
- HLSyn baseline code (github.com/ZongyueQin/HLSyn): no license found, so it was not downloaded or used. The model in src/ is written fresh.
- Our code (src/, scripts/, tests/, validate/, website/ sources): MIT, see LICENSE.
- Python dependencies (environment/uv.lock): numpy, scikit-learn, pytest, each under its own BSD or MIT license, installed as wheels, not shipped.
- Site build tools: Vite and TypeScript (MIT), not shipped in website/dist.
- Design review guidance: Unslop, CC BY 4.0, credited in THIRD_PARTY_NOTICES.md.
