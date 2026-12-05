# Data and licenses

Checked 2026-12-02.

## Data used

- Synthetic data: generated locally by src/npw_study/dgp.py, our reimplementation of the generator in MLD3/NPW (`src/gen_sim.py` and `src/data/simulation.py` at commit a398bede5c6155949735a52244075e7dcb928835, Apache License 2.0). No external data is downloaded. The reimplementation matches the released dataset's summary values at ATE 0.0, 0.2 and 0.3 (BASELINE_FIDELITY.md).
- Model pool: 241 XGBoost models trained locally, 60 kept. The file is not in this package. It lives at `cache/datasets/npw-a398bed-reduced-pool/pool.npz` beside the package root, sha256 e5794877e6cbc5eaca01b6e00cc23fa1e9fdf12a4990a4ba8cdf20996e8806b3, and scripts/build_pool.py rebuilds it.
- Released outputs: the per-repetition CSV files under `checkpoints/eval/Simulation` in MLD3/NPW at the same commit (Apache License 2.0), fetched by a blob-less sparse checkout into the shared cache and not copied here. Only numbers derived from them are kept, in results/baseline/released-replay.json.
- Paper: arXiv 2511.05805v2, listed by arXiv under CC BY 4.0. The PDF and LaTeX source stay in the local cache and are not redistributed.

## Data not used

- AMR-UTI (PhysioNet, credentialed access, PhysioNet Credentialed Health Data License 1.5.0): only its access terms were read, to rule the experiment out; no AMR-UTI file is in the package.
- The readmission trial data from the paper: not public, not used.

## Licenses

- Our code, text and results: MIT License (LICENSE).
- Reimplemented estimators and generator: credit to MLD3/NPW under the Apache License 2.0 (THIRD_PARTY_NOTICES.md).
- Python packages pinned in environment/pyproject.toml, license fields read from each installed package's metadata: numpy 1.26.4 (BSD license text), pandas 2.2.2 (BSD 3-Clause), scipy 1.13.1 (BSD license text), scikit-learn 1.5.0 (new BSD), xgboost 2.0.3 (Apache-2.0), pytest 8.3.3 (MIT). Transitive pins are in environment/uv.lock.
- Site build tools from website/package.json: vite (MIT) and typescript (Apache-2.0).
