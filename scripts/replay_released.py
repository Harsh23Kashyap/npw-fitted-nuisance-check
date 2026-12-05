"""Released-output replay: summarise the authors' per-repetition outputs into the Figure 2 quantities."""
import csv
import json
import os

import numpy as np

import _paths
from prt import integrity

ATES = ["0.0", "0.05", "0.1", "0.15", "0.2", "0.25", "0.3"]
ARMS = {"Standard": "method=Standard", "Naive": "method=Naive", "NPW v=0.01": "method=Combine/variance=0.01",
        "NPW v=0.5": "method=Combine/variance=0.5", "NPW v=1.0": "method=Combine/variance=1.0"}
BANDS = [(0.50, 0.55), (0.55, 0.60), (0.60, 0.65), (0.65, 0.70), (0.70, 0.75), (0.75, 0.80), (0.80, 0.85), (0.85, 1.0)]


def rows(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def rep_dirs(ate, arm):
    base = os.path.join(_paths.RELEASED, f"ate={ate}_hetero=1", ARMS[arm], "#samples=200")
    return [os.path.join(base, f"rep={r}") for r in range(100) if os.path.isdir(os.path.join(base, f"rep={r}"))]


def main():
    out = {"source": "github.com/MLD3/NPW checkpoints at a398bede, n_samples 200", "fig2a_ate_0.2": {}, "fig2b_cindex": {}, "dataset": {}}
    for arm in ARMS:
        errs, truth = [], None
        for d in rep_dirs("0.2", arm):
            r = rows(os.path.join(d, "rmse_eval.csv"))
            t = np.array([float(x["True AUROC"]) for x in r])
            truth = t if truth is None else truth
            errs.append(np.abs(np.array([float(x["Estimated AUROC"]) for x in r]) - t))
        errs = np.array(errs)
        per_model = errs.mean(axis=0)
        out["fig2a_ate_0.2"][arm] = {
            "n_reps": int(errs.shape[0]), "n_models": int(errs.shape[1]), "mae_mean": float(errs.mean()),
            "mae_by_true_auroc_band": {f"{lo:.2f}-{hi:.2f}": (float(per_model[(truth >= lo) & (truth < hi)].mean())
                                       if ((truth >= lo) & (truth < hi)).any() else None) for lo, hi in BANDS},
        }
    for ate in ATES:
        out["fig2b_cindex"][ate] = {}
        for arm in ARMS:
            vals = [float(rows(os.path.join(d, "rank_eval.csv"))[0]["C-Index"]) for d in rep_dirs(ate, arm)]
            first = rows(os.path.join(rep_dirs(ate, arm)[0], "rank_eval.csv"))[0]
            out["fig2b_cindex"][ate][arm] = {"n_reps": len(vals), "mean": float(np.mean(vals)), "sd": float(np.std(vals, ddof=1))}
            out["dataset"][ate] = {"ATE": float(first["ATE"]), "N": float(first["N"]), "P": float(first["P"]), "n_models": int(first["#models"])}
    with integrity.open_new(os.path.join(_paths.PKG, "results", "baseline", "released-replay.json")) as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out["fig2a_ate_0.2"], indent=1))
    print(json.dumps({a: {k: round(v["mean"], 4) for k, v in d.items()} for a, d in out["fig2b_cindex"].items()}, indent=1))
    print(json.dumps(out["dataset"]))


if __name__ == "__main__":
    main()
