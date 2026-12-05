# Feasibility

Checked 2026-12-02 on this laptop (Apple silicon, 14 CPU cores, 48 GB RAM, shared with other jobs; load average about 185 at 00:47).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.11.15 (Homebrew). numpy 1.26.4 has no wheels for the default Python 3.14.
- Locked packages (`environment/uv.lock`, 17 entries): numpy 1.26.4, pandas 2.2.2, scipy 1.13.1, scikit-learn 1.5.0, xgboost 2.0.3, joblib 1.6.0, pytest 8.3.3, plus their dependencies. scikit-learn and xgboost follow the paper's stated versions, not the released `requirementx.txt` (scikit-learn 1.6.1, conda build of xgboost). The paper does not list a scipy version; 1.13.1 was chosen for numpy 1.26. matplotlib and seaborn are not installed because no plots are drawn.
- `environment/uv.lock` sha256 c532e2c1ecd851d94ba4277ee6230781af1bc8e17972a9f0fab4a501b7328a70; `environment/pyproject.toml` sha256 a4afb745558d91ab38b0223c0474dfffaa81bd08a1792e09d34a6f3060a0d442.

## Install commands used

```
cd projects/study-107/environment
uv lock --python /opt/homebrew/bin/python3.11
UV_PROJECT_ENVIRONMENT=.venv uv sync --python /opt/homebrew/bin/python3.11 --frozen
```

Lock and sync took 13.6 s wall time from the shared uv cache (`environment/uv-time.log`).

## Pinned inputs

- Paper PDF arXiv 2511.05805v2, sha256 8aef90d415985c2e0a103521117c7a58d2442b0375859bd7708dac0bdeb4d022 (shared cache `cache/arxiv/2511.05805v2/`).
- Code: github.com/MLD3/NPW at a398bede5c6155949735a52244075e7dcb928835, Apache License 2.0. Our estimators and generator are adapted from it with the license kept (`src/LICENSE-NPW`).
- Released outputs: a blob-less clone of the same commit with a sparse checkout of the synthetic `rank_eval.csv` files for Standard, Naive and Combine at all 7 ATEs, plus the `rmse_eval.csv` files at ATE 0.2 (11,700 files, 51 MB, `cache/code/NPW-a398bed-tree/`). The full repository was not cloned.
- Model pool: `cache/datasets/npw-a398bed-reduced-pool/pool.npz`, sha256 e5794877e6cbc5eaca01b6e00cc23fa1e9fdf12a4990a4ba8cdf20996e8806b3 (`results/pool.json`).

## Preflight results

- Dataset: regenerated with seed 42, the dataset matches the released summary values exactly at ATE 0.0, 0.2 and 0.3 (N = 0.55274; P = 0.45325, 0.64864 and 0.74914; ATE 0.2999972561517156 at the 0.3 setting).
- Unit tests: 12 of 12 passed (`tests/`, 4.4 s wall time in the final run; an earlier run of the first 11 took 63 s while the machine was loaded).
- Model pool: 241 models trained with 5 search draws by 3 folds, 60 kept after one-per-bin sampling, true AUROC 0.502 to 0.862. Compute time 82.4 s inside the script, 135.6 s in the receipt (`results/receipts/build_pool.json.gz`), 4 min 56 s including the wait for the heavy-job lock.
- Development slice: 30 repetitions of every arm in 2.4 s (`results/receipts/dev_slice.json.gz`).
- Scale: the released search (120,500 XGBoost fits per ATE, 6,300 evaluation processes) was not run. The reduced pool replaces it.

## Fit

The reproduction and the sealed extension each need well under 30 minutes of CPU here. The extension (150 repetitions) is expected to take about 12 s of evaluation, based on the development slice. That is an estimate, not a measurement.
