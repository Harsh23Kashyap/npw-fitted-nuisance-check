"""One repetition: sample n rows as the released eval_models.py does, then score every arm."""
import random

import numpy as np

from . import estimators as est
from .nuisance import crossfit_tlearner, matched_noise, paper_noise, slope

PAPER_VARIANCES = (0.01, 0.5, 1.0)


def sample_rep(n_rows, rep, n_samples=200):
    """Released draw order: reseed with rep, sample rows, then tau noise, then omega noise."""
    random.seed(rep)
    np.random.seed(rep)
    idx = np.random.choice(n_rows, size=n_samples, replace=False)
    z_tau = np.random.normal(loc=0, scale=1, size=n_samples)
    z_omega = np.random.normal(loc=0, scale=1, size=n_samples)
    return idx, z_omega, z_tau


def arm_metrics(estimate, truth):
    err = estimate - truth
    return {"mae": float(np.mean(np.abs(err))), "bias": float(np.mean(err)),
            "cindex": est.concordance_index(truth, estimate), "err_slope": slope(truth - 0.5, err)}


def evaluate_rep(data, pool, rep, n_samples=200, extension=True, matched_seed=1_000_000):
    idx, z_omega, z_tau = sample_rep(len(data["Y"]), rep, n_samples)
    Y, T = data["Y"][idx], data["T"][idx]
    omega, tau = data["omega"][idx], data["tau"][idx]
    S = pool["pred"][:, idx].astype(np.float64)
    truth = pool["true_auc"]
    estimates = {"Standard": est.standard(Y, T, S), "Naive": est.naive(Y, T, S)}
    for v in PAPER_VARIANCES:
        o, t = paper_noise(omega, tau, np.sqrt(v), z_omega, z_tau)
        estimates[f"NPW v={v}"] = est.npw(Y, T, o, t, S)
    diag = {"rep": rep, "n_treated": int(T.sum())}
    if extension:
        o_hat, t_hat = crossfit_tlearner(data["X"][idx], T, Y, seed=rep)
        o_m, t_m = matched_noise(omega, tau, o_hat, t_hat, np.random.RandomState(matched_seed + rep))
        estimates["NPW fitted"] = est.npw(Y, T, o_hat, t_hat, S)
        estimates["NPW matched"] = est.npw(Y, T, o_m, t_m, S)
        direct_fit, _ = est.npw_terms(Y, T, o_hat, t_hat, S)
        direct_match, _ = est.npw_terms(Y, T, o_m, t_m, S)
        diag.update({
            "mse_omega": float(np.mean((o_hat - omega) ** 2)), "mse_tau": float(np.mean((t_hat - tau) ** 2)),
            "s_omega": slope(omega, o_hat), "s_tau": slope(tau, t_hat),
            "direct_slope_fitted": slope(truth - 0.5, direct_fit - truth),
            "direct_slope_matched": slope(truth - 0.5, direct_match - truth),
        })
    metrics = {arm: arm_metrics(e, truth) for arm, e in estimates.items()}
    return metrics, diag, estimates
