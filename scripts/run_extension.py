"""Sealed extension runner. Refuses to start unless the seal in results/freeze.json is intact and covers
this file and its config, and refuses to write into an existing run directory."""
import json
import os
import sys
import time

import numpy as np

import _paths
from prt import integrity

CONFIG = "scripts/extension_config.json"
SELF = "scripts/run_extension.py"


def preflight(pkg, run_dir):
    seal_path = os.path.join(pkg, "results", "freeze.json")
    if not os.path.exists(seal_path):
        return ["no seal: results/freeze.json is missing"]
    problems = integrity.check_seal(pkg)
    covered = json.load(open(seal_path)).get("files", {})
    problems += [f"seal does not cover {rel}" for rel in ("PROTOCOL.md", SELF, CONFIG) if rel not in covered]
    if os.path.exists(run_dir):
        problems.append(f"{os.path.relpath(run_dir, pkg)} exists; results are never overwritten")
    return problems


def main(pkg=_paths.PKG, run_name="run-1"):
    from npw_study.analysis import decide, paired_summary, sign_summary, spearman_with_ci
    from npw_study.dgp import make_rct
    from npw_study.experiment import evaluate_rep

    run_dir = os.path.join(pkg, "results", "extension", run_name)
    problems = preflight(pkg, run_dir)
    if problems:
        print("refusing to run:\n" + "\n".join(problems))
        return 2
    cfg = json.load(open(os.path.join(pkg, CONFIG)))
    pool_path = os.path.join(_paths.POOL_DIR, "pool.npz")
    if integrity.sha256_file(pool_path) != cfg["pool_sha256"]:
        print("refusing to run: pool sha256 differs from the sealed config")
        return 2
    os.makedirs(run_dir, exist_ok=False)
    pool = dict(np.load(pool_path))
    data = make_rct(ate=cfg["ate"])
    reps = range(cfg["eval_rep_start"], cfg["eval_rep_start"] + cfg["eval_reps"])
    t0, per_rep = time.time(), []
    for rep in reps:
        metrics, diag, _ = evaluate_rep(data, pool, rep, n_samples=cfg["n_samples"], matched_seed=cfg["matched_seed"])
        rec = {"rep": rep, "metrics": metrics, "diag": diag, "t": round(time.time() - t0, 2)}
        integrity.append_progress(os.path.join(run_dir, "progress.jsonl"), rec)
        per_rep.append(rec)
    mae = {a: np.array([r["metrics"][a]["mae"] for r in per_rep]) for a in per_rep[0]["metrics"]}
    boot = {"n_boot": cfg["bootstrap_draws"], "seed": cfg["bootstrap_seed"]}
    primary = paired_summary(mae["NPW fitted"] - mae["NPW matched"], **boot)
    s_minus_1 = np.array([r["diag"]["s_omega"] - 1 for r in per_rep])
    summary = {
        "n_reps": len(per_rep), "n_models": int(len(pool["true_auc"])), "seconds": round(time.time() - t0, 1),
        "primary_mae_fitted_minus_matched": primary,
        "primary_decision": decide(primary, cfg["tie_margin"]),
        "primary_sign_counts": sign_summary(mae["NPW fitted"] - mae["NPW matched"]),
        "mechanism_spearman_s_omega_minus_1_vs_direct_slope": spearman_with_ci(
            s_minus_1, [r["diag"]["direct_slope_fitted"] for r in per_rep]),
        "mechanism_mean_direct_slope": {k: float(np.mean([r["diag"][k] for r in per_rep]))
                                        for k in ("direct_slope_fitted", "direct_slope_matched")},
        "secondary_mae_fitted_minus_standard": paired_summary(mae["NPW fitted"] - mae["Standard"], **boot),
        "secondary_mae_matched_minus_standard": paired_summary(mae["NPW matched"] - mae["Standard"], **boot),
        "arm_means": {a: {k: float(np.mean([r["metrics"][a][k] for r in per_rep])) for k in ("mae", "bias", "cindex", "err_slope")}
                      for a in mae},
        "diag_means": {k: float(np.mean([r["diag"][k] for r in per_rep])) for k in per_rep[0]["diag"] if k != "rep"},
    }
    with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    with integrity.open_new(os.path.join(pkg, "results", "extension-run.json")) as f:
        json.dump({"ran": True, "exit_code": 0, "run_dir": os.path.relpath(run_dir, pkg),
                   "outputs": [os.path.relpath(os.path.join(run_dir, n), pkg) for n in ("progress.jsonl", "summary.json")]}, f, indent=1)
    print(json.dumps(summary, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
