"""Pre-registered analysis: paired differences over repetitions, bootstrap intervals, decision rule."""
import numpy as np
from scipy.stats import binomtest, spearmanr


def paired_summary(diffs, n_boot=10_000, seed=7):
    d = np.asarray(diffs, dtype=float)
    rs = np.random.RandomState(seed)
    boots = d[rs.randint(0, len(d), size=(n_boot, len(d)))].mean(axis=1)
    lo, hi = np.percentile(boots, [2.5, 97.5])
    return {"n": int(len(d)), "mean": float(d.mean()), "sd": float(d.std(ddof=1)), "ci95": [float(lo), float(hi)],
            "half_width": float((hi - lo) / 2)}


def decide(summary, margin):
    """supported: interval above +margin side of zero; tie: interval inside (-margin, margin); opposite: below zero."""
    lo, hi = summary["ci95"]
    if lo > 0:
        return "supported" if summary["mean"] >= margin else "supported, below margin"
    if -margin < lo and hi < margin:
        return "tie"
    if hi < 0:
        return "opposite"
    return "inconclusive"


def reps_for_precision(sd, half_width):
    """Repetitions for a normal-approximation 95% half-width at the given per-repetition SD."""
    return int(np.ceil((1.96 * sd / half_width) ** 2))


def spearman_with_ci(x, y, n_boot=2_000, seed=11):
    x, y = np.asarray(x, dtype=float), np.asarray(y, dtype=float)
    rho = float(spearmanr(x, y).statistic)
    rs = np.random.RandomState(seed)
    boots = []
    for _ in range(n_boot):
        i = rs.randint(0, len(x), size=len(x))
        boots.append(spearmanr(x[i], y[i]).statistic)
    lo, hi = np.nanpercentile(boots, [2.5, 97.5])
    return {"rho": rho, "ci95": [float(lo), float(hi)]}


def sign_summary(diffs, floor=10):
    """Counts of positive and negative paired differences; sign test only when the minority count reaches the floor."""
    d = np.asarray(diffs, dtype=float)
    pos, neg = int((d > 0).sum()), int((d < 0).sum())
    out = {"positive": pos, "negative": neg, "zero": int((d == 0).sum()), "sign_test_p": None}
    if min(pos, neg) >= floor:
        out["sign_test_p"] = float(binomtest(pos, pos + neg, 0.5).pvalue)
    return out
