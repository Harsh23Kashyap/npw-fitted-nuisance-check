"""Nuisance estimates for NPW: the paper's synthetic noise model and a cross-fitted T-learner."""
import numpy as np
from sklearn.linear_model import LogisticRegression


def paper_noise(omega, tau, sd, z_omega, z_tau):
    """The released synthetic model: true omega and tau plus independent zero-mean Gaussian noise."""
    return omega + sd * z_omega, tau + sd * z_tau


def matched_noise(omega, tau, omega_hat, tau_hat, rs):
    """Independent noise with the same mean squared error as a given estimate, per parameter."""
    sd_o = np.sqrt(np.mean((omega_hat - omega) ** 2))
    sd_t = np.sqrt(np.mean((tau_hat - tau) ** 2))
    return omega + sd_o * rs.normal(size=len(omega)), tau + sd_t * rs.normal(size=len(tau))


def crossfit_tlearner(X, T, Y, folds=5, seed=0, C=1.0):
    """omega(x) from control rows and mu_1(x) from treated rows, each predicted out of fold; tau = mu_1 - omega."""
    rs = np.random.RandomState(seed)
    fold = np.empty(len(Y), dtype=int)
    for arm in (0, 1):
        idx = np.where(T == arm)[0]
        fold[idx] = rs.permutation(np.arange(len(idx)) % folds)
    omega_hat, mu1_hat = np.empty(len(Y)), np.empty(len(Y))
    for k in range(folds):
        test, train = fold == k, fold != k
        for arm, target in ((0, omega_hat), (1, mu1_hat)):
            rows = train & (T == arm)
            if len(np.unique(Y[rows])) < 2:
                target[test] = np.mean(Y[rows]) if rows.any() else 0.5
                continue
            model = LogisticRegression(C=C, max_iter=2000).fit(X[rows], Y[rows])
            target[test] = model.predict_proba(X[test])[:, 1]
    return omega_hat, mu1_hat - omega_hat


def slope(x, y):
    """OLS slope of y on x."""
    x = np.asarray(x, dtype=float) - np.mean(x)
    return float(np.dot(x, np.asarray(y, dtype=float) - np.mean(y)) / np.dot(x, x))
