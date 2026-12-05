"""Development slice (before the seal): reported ordering with our pool, and the discriminating-power check."""
import json
import os
import sys
import time

import numpy as np

import _paths
from npw_study.analysis import paired_summary, reps_for_precision
from npw_study.dgp import make_rct
from npw_study.experiment import evaluate_rep
from prt import integrity

DEV_REPS = range(1000, 1030)
out_dir = os.path.join(_paths.PKG, "results", "baseline", "dev-slice")
os.makedirs(out_dir, exist_ok=False)
pool_rec = json.load(open(os.path.join(_paths.PKG, "results", "pool.json")))
pool_path = os.path.join(_paths.POOL_DIR, "pool.npz")
if integrity.sha256_file(pool_path) != pool_rec["pool_sha256"]:
    sys.exit("pool sha256 does not match results/pool.json")
pool = dict(np.load(pool_path))
data = make_rct(ate=0.2)
t0 = time.time()
per_rep = []
for rep in DEV_REPS:
    metrics, diag, _ = evaluate_rep(data, pool, rep)
    record = {"rep": rep, "metrics": metrics, "diag": diag}
    integrity.append_progress(os.path.join(out_dir, "progress.jsonl"), record)
    per_rep.append(record)
arms = list(per_rep[0]["metrics"])
mean = {a: {k: float(np.mean([r["metrics"][a][k] for r in per_rep])) for k in ("mae", "bias", "cindex", "err_slope")} for a in arms}
mae = {a: np.array([r["metrics"][a]["mae"] for r in per_rep]) for a in arms}
primary = paired_summary(mae["NPW fitted"] - mae["NPW matched"])
secondary = paired_summary(mae["NPW fitted"] - mae["Standard"])
ordering = paired_summary(mae["NPW v=0.01"] - mae["Standard"])
diag_keys = [k for k in per_rep[0]["diag"] if k not in ("rep",)]
summary = {
    "dev_reps": [DEV_REPS.start, DEV_REPS.stop - 1], "ate": 0.2, "n_samples": 200, "n_models": int(len(pool["true_auc"])),
    "seconds": round(time.time() - t0, 1), "arm_means": mean,
    "diag_means": {k: float(np.mean([r["diag"][k] for r in per_rep])) for k in diag_keys},
    "paired_mae_fitted_minus_matched": primary, "paired_mae_fitted_minus_standard": secondary,
    "paired_mae_npw001_minus_standard": ordering,
    "reps_for_half_width_0.001": {"fitted_minus_matched": reps_for_precision(primary["sd"], 0.001),
                                  "fitted_minus_standard": reps_for_precision(secondary["sd"], 0.001)},
}
with integrity.open_new(os.path.join(out_dir, "summary.json")) as f:
    json.dump(summary, f, indent=1)
print(json.dumps(summary, indent=1))
