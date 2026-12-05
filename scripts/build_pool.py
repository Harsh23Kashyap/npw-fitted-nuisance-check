"""Train the reduced model pool once (it does not depend on the ATE) and record the data check."""
import json
import os
import time

import numpy as np

import _paths
from npw_study.dgp import make_rct, released_summary
from npw_study.pool import build_pool
from prt import integrity

out_npz = os.path.join(_paths.POOL_DIR, "pool.npz")
out_json = os.path.join(_paths.PKG, "results", "pool.json")
if os.path.exists(out_npz) or os.path.exists(out_json):
    raise SystemExit("pool already built; refusing to overwrite")
t0 = time.time()
data = make_rct(ate=0.2)
pool = build_pool(data)
with integrity.open_new(out_npz, "xb") as f:
    np.savez_compressed(f, **pool)
record = {
    "seconds": round(time.time() - t0, 1), "n_trained": int(len(pool["all_auc"])), "n_selected": int(len(pool["true_auc"])),
    "true_auc_min": float(pool["true_auc"].min()), "true_auc_max": float(pool["true_auc"].max()),
    "search": "RandomizedSearchCV n_iter 5, cv 3, XGBoost 2.0.3 hist", "pool_path": out_npz,
    "pool_sha256": integrity.sha256_file(out_npz), "data_summary_ate_0.2": released_summary(data),
}
with integrity.open_new(out_json) as f:
    json.dump(record, f, indent=1)
print(json.dumps(record, indent=1))
