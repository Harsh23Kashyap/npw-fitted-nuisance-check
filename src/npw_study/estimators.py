"""AUROC estimators from MLD3/NPW src/eval/auroc.py (commit a398bed, Apache License 2.0),
vectorised over a stack of model scores (rows are models, columns are sampled patients)."""
import numpy as np
from scipy.stats import rankdata


def auroc(y, scores):
    """Mann-Whitney AUROC per model with ties counted 0.5, equal to sklearn roc_auc_score."""
    y = np.asarray(y).astype(bool)
    n_pos, n_neg = int(y.sum()), int((~y).sum())
    if n_pos == 0 or n_neg == 0:
        return np.full(scores.shape[0], np.nan)
    ranks = rankdata(scores, axis=1)
    return (ranks[:, y].sum(axis=1) - n_pos * (n_pos + 1) / 2) / (n_pos * n_neg)


def weighted_pair_auroc(pos_scores, neg_scores, pos_w=None, neg_w=None):
    """Released evaluate_weighted_auroc: strict pairwise wins, weighted, divided by the pair count."""
    n_pos, n_neg = pos_scores.shape[1], neg_scores.shape[1]
    if n_pos * n_neg == 0:
        return np.full(pos_scores.shape[0], np.nan)
    pos_w = np.ones(n_pos) if pos_w is None or np.sum(pos_w) == 0 else np.asarray(pos_w, dtype=float)
    neg_w = np.ones(n_neg) if neg_w is None or np.sum(neg_w) == 0 else np.asarray(neg_w, dtype=float)
    wins = (pos_scores[:, :, None] > neg_scores[:, None, :]).astype(np.float64)
    return np.einsum("mij,i,j->m", wins, pos_w, neg_w) / (n_pos * n_neg)


def standard(Y, T, scores):
    return auroc(Y[T == 0], scores[:, T == 0])


def naive(Y, T, scores):
    n = len(Y)
    out = np.zeros(scores.shape[0])
    for arm in (0, 1):
        m = T == arm
        if m.sum() > 0:
            out += auroc(Y[m], scores[:, m]) * m.sum() / n
    return out


def empirical_cdf(scores):
    return rankdata(scores, axis=1) / scores.shape[1]


def npw_terms(Y, T, omega, cate, scores):
    """The two treated-arm terms of the released Combine estimator (direct is AUC_omega, indirect is AUC_tau)."""
    mu_0 = np.mean(omega)
    ate = np.mean(cate)
    mu_1 = mu_0 + ate
    direct = weighted_pair_auroc(scores, scores, omega, 1 - omega) / (mu_0 * (1 - mu_0))
    treated_pos, treated_neg = (T == 1) & (Y == 1), (T == 1) & (Y == 0)
    indirect = mu_1 * (1 - mu_1) * weighted_pair_auroc(scores[:, treated_pos], scores[:, treated_neg])
    indirect -= np.mean(cate[None, :] * empirical_cdf(scores), axis=1)
    indirect += (mu_1 - 0.5 * ate) * ate
    indirect /= mu_0 * (1 - mu_0)
    return direct, indirect


def npw(Y, T, omega, cate, scores):
    pi = np.mean(T)
    out = np.zeros(scores.shape[0])
    if (T == 0).sum() > 0:
        out += auroc(Y[T == 0], scores[:, T == 0]) * (1 - pi)
    if (T == 1).sum() > 0:
        direct, indirect = npw_terms(Y, T, omega, cate, scores)
        out += (direct + indirect) / 2 * pi
    return out


def concordance_index(truth, estimate):
    """Released concordance_index: pairs with distinct truth; a tie in the estimate counts 0.5."""
    truth, estimate = np.asarray(truth, dtype=float), np.asarray(estimate, dtype=float)
    i, j = np.triu_indices(len(truth), k=1)
    dt, de = np.sign(truth[i] - truth[j]), np.sign(estimate[i] - estimate[j])
    usable = dt != 0
    if usable.sum() == 0:
        return 0.5
    score = np.where(de == 0, 0.5, (dt == de).astype(float))
    return float(score[usable].sum() / usable.sum())
