# Environment setup on a fresh machine

Needs uv and a CPython 3.11 interpreter (macOS arm64 tested). XGBoost on macOS also needs libomp (`brew install libomp`).

```
cd environment
UV_PROJECT_ENVIRONMENT=.venv uv sync --python python3.11 --frozen
.venv/bin/python -m pytest -q ../tests
```

`uv.lock` pins every package; `--frozen` installs exactly those versions. `pyproject.toml` lists the direct pins.

Inputs the scripts expect, all outside the package:

- The professor-research `toolkit/` folder two levels up, for `prt.integrity` (seal checks, write-once outputs, receipts).
- `cache/datasets/npw-a398bed-reduced-pool/pool.npz`, built by `scripts/build_pool.py` (about 1.5 minutes on 14 cores). The sealed config records its sha256; a rebuilt pool with a different hash makes the runner refuse to start.
- For the released-output replay only: `cache/code/NPW-a398bed-tree/`, a blob-less clone of github.com/MLD3/NPW at a398bede with a sparse checkout of `checkpoints/eval/Simulation` (the patterns are listed in FEASIBILITY.md).

Order of scripts: `build_pool.py`, `replay_released.py`, `run_baseline.py` (development slice), then the sealed `run_extension.py`. Run long steps through `python3 -m prt heavy -- ...` from `toolkit/`, wrapped in `scripts/with_receipt.py` to keep a gzip receipt.
