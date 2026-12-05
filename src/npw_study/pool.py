"""Reduced model pool. Same model family, search space, scorer and training sizes as MLD3/NPW
src/gen_sim.py and src/model/xgb.py (Apache License 2.0); the search is 5 draws by 3 folds
instead of 100 by 5, and every training size has its own seeded stream so workers can run in parallel."""
import math

import numpy as np
import scipy.stats
import xgboost as xgb
from joblib import Parallel, delayed
from sklearn.metrics import brier_score_loss, make_scorer, roc_auc_score
from sklearn.model_selection import RandomizedSearchCV

from .dgp import sigmoid

SPACE = {
    "learning_rate": scipy.stats.uniform(loc=1e-3, scale=1e-1),
    "max_depth": scipy.stats.randint(5, 30),
    "max_leaves": scipy.stats.randint(5, 30),
    "min_child_weight": scipy.stats.uniform(loc=0.1, scale=10),
    "gamma": scipy.stats.uniform(loc=0.0, scale=0.5),
    "colsample_bytree": scipy.stats.uniform(loc=0.0, scale=1.0),
    "colsample_bylevel": scipy.stats.uniform(loc=0.0, scale=1.0),
    "colsample_bynode": scipy.stats.uniform(loc=0.0, scale=1.0),
    "reg_lambda": scipy.stats.uniform(loc=0.0, scale=5.0),
    "max_delta_step": scipy.stats.uniform(loc=0.0, scale=10.0),
    "scale_pos_weight": scipy.stats.uniform(1, 10),
    "n_estimators": [10, 100, 200, 300, 400, 500],
}


def _auroc_minus_brier(y_true, y_prob):
    return roc_auc_score(y_true, y_prob) - brier_score_loss(y_true, y_prob)


SCORER = make_scorer(_auroc_minus_brier, response_method="predict_proba")
TRAIN_SIZES = np.concatenate((np.arange(0, 100, 1), np.arange(100, 1510, 10)))


def _training_set(n_train, W, base_rate, seed):
    rs = np.random.RandomState(seed + int(n_train))
    p = len(W)
    if n_train == 0:
        return rs.uniform(size=(100, p)), rs.binomial(n=1, p=base_rate, size=100)
    X = rs.normal(size=(n_train, p))
    Y = rs.binomial(n=1, p=sigmoid(np.dot(X, W)))
    if n_train < 100:
        X = np.vstack((X, rs.uniform(size=(100 - n_train, p))))
        Y = np.concatenate((Y, rs.binomial(n=1, p=base_rate, size=100 - n_train)))
    return X, Y


def _fit_and_score(n_train, W, base_rate, X_eval, Y_t0, n_iter, cv, seed):
    X, Y = _training_set(n_train, W, base_rate, seed)
    search = RandomizedSearchCV(
        xgb.XGBClassifier(seed=42, tree_method="hist", n_jobs=1), SPACE, n_iter=n_iter, cv=cv,
        scoring=SCORER, n_jobs=1, refit=True, random_state=seed + int(n_train))
    search.fit(X, Y)
    pred = search.best_estimator_.predict_proba(X_eval)[:, 1]
    return pred.astype(np.float32), float(roc_auc_score(Y_t0, pred))


def build_pool(data, n_iter=5, cv=3, seed=42, n_jobs=14, step=0.005):
    base_rate = float(np.mean(data["Y_t0"]))
    out = Parallel(n_jobs=n_jobs)(
        delayed(_fit_and_score)(n, data["W"], base_rate, data["X"], data["Y_t0"], n_iter, cv, seed) for n in TRAIN_SIZES)
    preds = np.stack([o[0] for o in out])
    aucs = np.array([o[1] for o in out])
    rs = np.random.RandomState(seed)
    keep = []
    for k in range(math.ceil((aucs.max() - 0.5) / step)):
        lo, hi = 0.5 + step * k, 0.5 + step * (k + 1)
        idx = np.where((aucs >= lo) & (aucs < hi))[0]
        if len(idx):
            keep.append(int(rs.choice(idx)))
    return {"pred": preds[keep], "true_auc": aucs[keep], "train_size": TRAIN_SIZES[keep], "all_auc": aucs}
