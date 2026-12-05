import os
import sys

import numpy as np
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "src"))
from npw_study import estimators as est  # noqa: E402
from npw_study.dgp import make_rct, released_summary  # noqa: E402
from npw_study.nuisance import crossfit_tlearner, slope  # noqa: E402


def released_cindex(r1, r2):
    conc, perm = 0.0, 0
    for i in range(len(r1)):
        for j in range(i + 1, len(r1)):
            if r1[i] != r1[j]:
                perm += 1
                if (r1[i] < r1[j] and r2[i] < r2[j]) or (r1[i] > r1[j] and r2[i] > r2[j]):
                    conc += 1
                elif r2[i] == r2[j]:
                    conc += 0.5
    return conc / perm if perm else 0.5


def test_auroc_matches_sklearn_with_ties():
    rs = np.random.RandomState(0)
    y = rs.binomial(1, 0.4, size=150)
    s = np.round(rs.normal(size=(5, 150)), 1)
    np.testing.assert_allclose(est.auroc(y, s), [roc_auc_score(y, row) for row in s], atol=1e-12)


def test_concordance_matches_released_loop():
    rs = np.random.RandomState(1)
    a, b = rs.randint(0, 6, size=30).astype(float), rs.randint(0, 6, size=30).astype(float)
    assert abs(est.concordance_index(a, b) - released_cindex(a, b)) < 1e-12


def test_npw_with_no_treated_rows_is_standard():
    rs = np.random.RandomState(2)
    y, t = rs.binomial(1, 0.5, size=80), np.zeros(80, dtype=int)
    s = rs.normal(size=(3, 80))
    np.testing.assert_allclose(est.npw(y, t, np.full(80, 0.5), np.zeros(80), s), est.standard(y, t, s))


def test_omega_term_is_unbiased_with_true_omega():
    # Population check of the identity behind AUC_omega: with the true omega the weighted term recovers the AUROC.
    rs = np.random.RandomState(3)
    x = rs.normal(size=3000)
    omega = 1 / (1 + np.exp(-2 * x))
    y = rs.binomial(1, omega)
    score = (x + rs.normal(scale=0.5, size=3000))[None, :]
    direct = est.weighted_pair_auroc(score, score, omega, 1 - omega) / (omega.mean() * (1 - omega.mean()))
    assert abs(direct[0] - est.auroc(y, score)[0]) < 0.02


def test_dgp_reproduces_released_dataset_summary():
    # Values recorded in the released rmse_eval.csv files at ATE 0.2 (MLD3/NPW checkpoints, commit a398bede).
    s = released_summary(make_rct(ate=0.2))
    assert abs(s["ATE"] - 0.2) < 1e-12 and s["N"] == 0.55274 and s["P"] == 0.64864


def test_crossfit_is_out_of_fold_and_bounded():
    rs = np.random.RandomState(4)
    X = rs.normal(size=(200, 5))
    T = rs.binomial(1, 0.5, size=200)
    Y = rs.binomial(1, 1 / (1 + np.exp(-X[:, 0])))
    omega_hat, tau_hat = crossfit_tlearner(X, T, Y, seed=0)
    assert omega_hat.shape == (200,) and np.all((omega_hat > 0) & (omega_hat < 1))
    assert np.all(np.abs(tau_hat) < 1)


def test_slope():
    assert abs(slope([0, 1, 2, 3], [1, 3, 5, 7]) - 2.0) < 1e-12


def test_decision_rule_and_sign_floor():
    from npw_study.analysis import decide, sign_summary
    assert decide({"mean": 0.004, "ci95": [0.003, 0.005]}, 0.002) == "supported"
    assert decide({"mean": 0.001, "ci95": [0.0005, 0.0015]}, 0.002) == "supported, below margin"
    assert decide({"mean": 0.0, "ci95": [-0.001, 0.001]}, 0.002) == "tie"
    assert decide({"mean": -0.004, "ci95": [-0.005, -0.003]}, 0.002) == "opposite"
    assert decide({"mean": 0.001, "ci95": [-0.001, 0.003]}, 0.002) == "inconclusive"
    assert sign_summary([1.0] * 20 + [-1.0] * 5)["sign_test_p"] is None
    assert sign_summary([1.0] * 20 + [-1.0] * 12)["sign_test_p"] is not None
