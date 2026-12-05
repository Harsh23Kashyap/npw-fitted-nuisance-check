"""Synthetic RCT generator adapted from MLD3/NPW (commit a398bed, src/data/simulation.py and
src/gen_sim.py, Apache License 2.0, copy in src/LICENSE-NPW).

The draw order follows the released gen_sim.py, so seed 42 should regenerate the released
dataset. The model pool uses its own seeded streams (see pool.py), so it is not the released pool.
"""
import random

import numpy as np


def sigmoid(x):
    x = np.clip(x, -700, 700)
    return 1 / (1 + np.exp(-x))


def make_rct(ate, n=100_000, p=20, pi=0.5, max_proba=0.9, skewness=1.0, seed=42):
    random.seed(seed)
    np.random.seed(seed)
    X = np.random.normal(loc=0, scale=1, size=(n, p))
    W = np.random.normal(size=p, scale=1)
    W *= np.array(random.choices([0.0, 1], weights=[0.6, 0.4], k=p))
    omega = sigmoid(np.dot(X, W)) ** skewness
    omega *= max_proba / max(np.max(omega), max_proba)
    # The released code draws an outcome here and redraws it below; the draw is kept so the stream matches.
    np.random.binomial(n=1, p=omega)
    effect_weight = np.array(random.choices([0.0, 0.1, 0.2, 0.3, 0.4], weights=[0.8, 0.05, 0.05, 0.05, 0.05], k=p))
    effect = sigmoid(np.dot(X, effect_weight)) * (1 - omega) * 0.9
    effect = effect / np.mean(effect) * ate
    proba_t1 = np.minimum(1, np.maximum(0, omega + effect))
    tau = proba_t1 - omega
    T = np.random.binomial(n=1, p=[pi] * n)
    Y_t0 = np.random.binomial(n=1, p=omega)
    Y_t1 = np.random.binomial(n=1, p=proba_t1)
    Y = Y_t0 * (1 - T) + Y_t1 * T
    return {"X": X, "W": W, "omega": omega, "tau": tau, "T": T, "Y_t0": Y_t0, "Y_t1": Y_t1, "Y": Y}


def released_summary(data):
    """The three dataset-level numbers the released rmse_eval.csv files record."""
    return {"ATE": float(np.mean(data["tau"])), "N": float(1 - np.mean(data["Y_t0"])), "P": float(np.mean(data["Y_t1"]))}
