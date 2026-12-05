"""Independent check of the sealed extension outputs in results/extension/run-1.

Written without the producer code and importing none of it. Inputs: progress.jsonl (per-repetition arm
metrics), summary.json, the runner's receipt, PROTOCOL.md, the sealed config and seal, the pool file and the
development slice. Per-model estimates are not saved, so recomputation starts from the per-repetition arm
metrics. Usage: validate_extension.py [--dry-run]"""
import copy
import gzip
import hashlib
import json
import math
import os
import re
import sys

import numpy as np
from scipy import stats

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(PKG))
POOL = os.path.join(ROOT, "cache", "datasets", "npw-a398bed-reduced-pool", "pool.npz")
RUN = "results/extension/run-1"
RECEIPT = "results/receipts/extension-run-1.json.gz"
DEV = "results/baseline/dev-slice/progress.jsonl"
INPUTS = [f"{RUN}/progress.jsonl", f"{RUN}/summary.json", RECEIPT, "PROTOCOL.md", "scripts/extension_config.json",
          "results/freeze.json", "results/pool.json", DEV]
OUT = "results/extension-validation.json"
ARMS = ["Standard", "Naive", "NPW v=0.01", "NPW v=0.5", "NPW v=1.0", "NPW fitted", "NPW matched"]
METRICS = ["mae", "bias", "cindex", "err_slope"]
RELEASED_REPS = set(range(100))  # PROTOCOL.md, evaluation cohort: released outputs cover repetitions 0 to 99
MARGIN = 0.002                   # PROTOCOL.md, primary endpoint and decision rule
BOOT = (10000, 7)                # PROTOCOL.md, analysis plan: resamples and seed for paired differences
RHO_BOOT = (2000, 11)            # PROTOCOL.md, mechanism check
EXACT = 1e-9                     # PROTOCOL.md rerun tolerance, applied to every deterministic recomputation
# Independent bootstrap endpoints, within Monte Carlo error fixed before the first run: about ten standard
# errors of a 10,000-draw endpoint at SD 0.008 and n 150; about six for 2,000 draws of a rho near 0.8.
BOOT_TOL, RHO_BOOT_TOL = 2e-4, 0.01


def sha256(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    return h.hexdigest()


def read_jsonl(rel):
    with open(os.path.join(PKG, rel)) as f:
        return [json.loads(line) for line in f if line.strip()]


def protocol_facts():
    text = open(os.path.join(PKG, "PROTOCOL.md")).read()
    start, end, n = map(int, re.search(r"repetitions (\d+) to (\d+) \((\d+)\)", text).groups())
    return {"cohort": list(range(start, end + 1)), "n": n, "pool_sha256": re.search(r"sha256 ([0-9a-f]{64})", text).group(1)}


def boot_ci(x, draws, seed):
    idx = np.random.default_rng(seed).integers(0, len(x), size=(draws, len(x)))
    return [float(v) for v in np.percentile(x[idx].mean(axis=1), [2.5, 97.5])]


def rho_ci(a, b, draws, seed):
    rng = np.random.default_rng(seed)
    draws_out = []
    for _ in range(draws):
        i = rng.integers(0, len(a), len(a))
        draws_out.append(stats.spearmanr(a[i], b[i])[0])
    return [float(v) for v in np.percentile(draws_out, [2.5, 97.5])]


def decide(mean, ci):
    if ci[0] > 0:
        return "supported" if mean >= MARGIN else "supported, below margin"
    if -MARGIN < ci[0] and ci[1] < MARGIN:
        return "tie"
    return "opposite" if ci[1] < 0 else "inconclusive"


def sign_p(pos, neg):
    n, k = pos + neg, min(pos, neg)
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n)


def close(a, b, tol):
    return abs(float(a) - float(b)) <= tol


def paired(x, rec, tol_boot):
    """Mean, SD (ddof 1 or 0, which one matched is reported), interval and half-width against one record."""
    mean, ci = float(np.mean(x)), boot_ci(x, *BOOT)
    sd1, sd0 = float(np.std(x, ddof=1)), float(np.std(x, ddof=0))
    sd_ok = close(rec["sd"], sd1, EXACT) or close(rec["sd"], sd0, EXACT)
    ci_diff = max(abs(ci[0] - rec["ci95"][0]), abs(ci[1] - rec["ci95"][1]))
    ok = (rec["n"] == len(x) and close(rec["mean"], mean, EXACT) and sd_ok and ci_diff <= tol_boot
          and close(rec["half_width"], (rec["ci95"][1] - rec["ci95"][0]) / 2, 1e-12))
    detail = (f"n {len(x)}, mean {mean:.10g} (reported {rec['mean']:.10g}), sd ddof1 {sd1:.6g} ddof0 {sd0:.6g} "
              f"(reported {rec['sd']:.6g}), interval {ci[0]:.6g} to {ci[1]:.6g}, max endpoint difference {ci_diff:.2g}")
    return ok, detail, {"mean": mean, "sd_ddof1": sd1, "ci95": ci, "max_ci_endpoint_difference": ci_diff}


def content_checks(records, summary, printed, dev_reps, n_models, facts):
    """Checks that depend only on the data passed in, so planted corruptions can be run through them."""
    checks, out = [], {}

    def add(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    reps = [r["rep"] for r in records]
    add("repetitions are the protocol cohort in run order, each once", reps == facts["cohort"],
        f"{len(reps)} records, first {reps[0]}, last {reps[-1]}, unique {len(set(reps))}, cohort size {facts['n']}")
    add("cohort is disjoint from the development slice and the released repetitions",
        not (set(reps) & set(dev_reps)) and not (set(reps) & RELEASED_REPS),
        f"overlap with development slice {len(set(reps) & set(dev_reps))} of {len(dev_reps)}, with released 0 to 99 {len(set(reps) & RELEASED_REPS)}")
    ts = [r["t"] for r in records]
    add("elapsed time is non-decreasing in run order", all(a <= b for a, b in zip(ts, ts[1:])), f"t from {ts[0]} to {ts[-1]} s")
    bad = [r["rep"] for r in records if r["diag"].get("rep") != r["rep"] or sorted(r["metrics"]) != sorted(ARMS)
           or any(sorted(r["metrics"][a]) != sorted(METRICS) for a in ARMS)]
    add("each record has its own repetition index and all 7 arms with 4 metrics", not bad, f"bad records {bad[:5]}")

    pairs = n_models * (n_models - 1) / 2
    bad = []
    for r in records:
        for a in ARMS:
            m = r["metrics"][a]
            if not all(math.isfinite(m[k]) for k in METRICS):
                bad.append((r["rep"], a, "not finite"))
            elif not (0 <= m["mae"] <= 0.5 and abs(m["bias"]) <= m["mae"] + 1e-12 and 0 <= m["cindex"] <= 1):
                bad.append((r["rep"], a, "range or |bias| > MAE"))
            elif abs(m["cindex"] * pairs * 2 - round(m["cindex"] * pairs * 2)) > 1e-6:
                bad.append((r["rep"], a, "C-index not a count of half pairs"))
        nt = r["diag"]["n_treated"]
        if nt != int(nt) or not 0 < nt < 200:
            bad.append((r["rep"], "diag", "n_treated"))
    add("per-record identities: |mean signed error| <= MAE, C-index is a count over model pairs, n_treated is a count",
        not bad, f"{len(bad)} violations over {len(records)} records by {len(ARMS)} arms; first {bad[:3]}; pairs {pairs:.0f}")

    add("n_reps and n_models", summary["n_reps"] == len(records) == facts["n"] and summary["n_models"] == n_models,
        f"n_reps {summary['n_reps']} against {len(records)} records, n_models {summary['n_models']} against {n_models} pool models")

    mae = {a: np.array([r["metrics"][a]["mae"] for r in records]) for a in ARMS}
    d = mae["NPW fitted"] - mae["NPW matched"]
    ok, detail, out["primary"] = paired(d, summary["primary_mae_fitted_minus_matched"], BOOT_TOL)
    add("primary endpoint D = MAE(NPW fitted) - MAE(NPW matched): mean, SD, 95% interval", ok, detail)

    label = decide(out["primary"]["mean"], out["primary"]["ci95"])
    reported = summary["primary_mae_fitted_minus_matched"]
    out["decision"] = label
    add("primary decision under the protocol rule", label == summary["primary_decision"] == decide(reported["mean"], reported["ci95"]),
        f"recomputed {label}, reported {summary['primary_decision']}")

    pos, neg, zero = int((d > 0).sum()), int((d < 0).sum()), int((d == 0).sum())
    sc = summary["primary_sign_counts"]
    p = sign_p(pos, neg) if min(pos, neg) >= 10 else None
    p_ok = (p is None and sc.get("sign_test_p") is None) or (p is not None and sc.get("sign_test_p") is not None
                                                             and abs(p - sc["sign_test_p"]) <= 1e-6 * p)
    out["sign"] = {"positive": pos, "negative": neg, "zero": zero, "sign_test_p": p}
    add("sign counts and two-sided exact sign test", (pos, neg, zero) == (sc["positive"], sc["negative"], sc["zero"]) and p_ok,
        f"positive {pos}, negative {neg}, zero {zero} of {len(d)}; p {p} (reported {sc.get('sign_test_p')})")

    s1 = np.array([r["diag"]["s_omega"] - 1 for r in records])
    slope = np.array([r["diag"]["direct_slope_fitted"] for r in records])
    rho, rci = float(stats.spearmanr(s1, slope)[0]), rho_ci(s1, slope, *RHO_BOOT)
    mech = summary["mechanism_spearman_s_omega_minus_1_vs_direct_slope"]
    rdiff = max(abs(rci[0] - mech["ci95"][0]), abs(rci[1] - mech["ci95"][1]))
    out["mechanism"] = {"rho": rho, "ci95": rci, "holds": rci[0] > 0}
    add("mechanism: Spearman rho of s_omega - 1 against the fitted omega-term error slope",
        close(rho, mech["rho"], EXACT) and rdiff <= RHO_BOOT_TOL and (rci[0] > 0) == (mech["ci95"][0] > 0),
        f"rho {rho:.10g} (reported {mech['rho']:.10g}), interval {rci[0]:.4f} to {rci[1]:.4f}, max endpoint difference {rdiff:.2g}")

    for key, arm in (("secondary_mae_fitted_minus_standard", "NPW fitted"), ("secondary_mae_matched_minus_standard", "NPW matched")):
        ok, detail, out[key] = paired(mae[arm] - mae["Standard"], summary[key], BOOT_TOL)
        add(f"{key}: mean, SD, 95% interval", ok, detail)

    ident = summary["secondary_mae_fitted_minus_standard"]["mean"] - summary["secondary_mae_matched_minus_standard"]["mean"]
    arm_gap = summary["arm_means"]["NPW fitted"]["mae"] - summary["arm_means"]["NPW matched"]["mae"]
    add("identity: D equals the gap between the two secondary means and between the two arm MAEs",
        close(reported["mean"], ident, 1e-12) and close(reported["mean"], arm_gap, 1e-12),
        f"D {reported['mean']:.12g}, secondary gap {ident:.12g}, arm MAE gap {arm_gap:.12g}")

    bad = [(a, k) for a in ARMS for k in METRICS
           if not close(summary["arm_means"][a][k], np.mean([r["metrics"][a][k] for r in records]), EXACT)]
    add("arm means of MAE, signed error, C-index and error slope (7 arms by 4)", not bad and sorted(summary["arm_means"]) == sorted(ARMS),
        f"{len(bad)} of 28 differ; first {bad[:3]}")
    keys = [k for k in records[0]["diag"] if k != "rep"]
    bad = [k for k in keys if not close(summary["diag_means"][k], np.mean([r["diag"][k] for r in records]), EXACT)]
    bad += [k for k in ("direct_slope_fitted", "direct_slope_matched") if summary["mechanism_mean_direct_slope"][k] != summary["diag_means"][k]]
    add("nuisance diagnostic means and mechanism mean slopes", not bad and sorted(summary["diag_means"]) == sorted(keys),
        f"{len(bad)} of {len(keys) + 2} differ; {bad[:3]}")

    add("summary.json equals the summary the runner printed into its receipt", printed == summary,
        "receipt stdout parsed as JSON and compared key by key")
    return checks, out


def file_checks(facts):
    checks = []
    cfg = json.load(open(os.path.join(PKG, "scripts/extension_config.json")))
    pool_rec = json.load(open(os.path.join(PKG, "results/pool.json")))
    digest = sha256(POOL)
    checks.append({"name": "pool file sha256 matches PROTOCOL.md, the sealed config and results/pool.json",
                   "ok": digest == facts["pool_sha256"] == cfg["pool_sha256"] == pool_rec["pool_sha256"], "detail": digest})
    seal = json.load(open(os.path.join(PKG, "results/freeze.json")))["files"]
    changed = [rel for rel, h in seal.items() if not os.path.exists(os.path.join(PKG, rel)) or sha256(os.path.join(PKG, rel)) != h]
    checks.append({"name": "sealed files unchanged since the seal", "ok": not changed and all(
        f in seal for f in ("PROTOCOL.md", "scripts/run_extension.py", "scripts/extension_config.json")),
        "detail": f"{len(seal) - len(changed)} of {len(seal)} files match; changed {changed}"})
    checks.append({"name": "config matches the protocol cohort", "ok": list(range(cfg["eval_rep_start"], cfg["eval_rep_start"] + cfg["eval_reps"])) == facts["cohort"]
                   and (cfg["bootstrap_draws"], cfg["bootstrap_seed"]) == BOOT and cfg["tie_margin"] == MARGIN,
                   "detail": f"start {cfg['eval_rep_start']}, reps {cfg['eval_reps']}, bootstrap {cfg['bootstrap_draws']} seed {cfg['bootstrap_seed']}"})
    rec = json.load(gzip.open(os.path.join(PKG, RECEIPT)))
    checks.append({"name": "receipt: sealed runner, exit code 0, empty stderr",
                   "ok": rec["returncode"] == 0 and rec["cmd"][-1] == "scripts/run_extension.py" and not rec["stderr"] and not rec["timed_out"],
                   "detail": f"returncode {rec['returncode']}, {rec['seconds']} s"})
    return checks, json.loads(rec["stdout"])


def corruptions(records, summary):
    def reorder(rs, s):
        rs[10], rs[11] = rs[11], rs[10]

    def score_change(rs, s):
        rs[40]["metrics"]["NPW fitted"]["mae"] += 0.01

    def tiny_score_change(rs, s):
        rs[75]["metrics"]["NPW matched"]["mae"] += 1e-6

    def swap_two_scores(rs, s):
        a, b = rs[3]["metrics"]["NPW fitted"], rs[97]["metrics"]["NPW fitted"]
        a["mae"], b["mae"] = b["mae"], a["mae"]

    def membership_dev_rep(rs, s):
        rs[-1]["rep"] = rs[-1]["diag"]["rep"] = 1000

    def membership_drop(rs, s):
        del rs[60]

    def membership_duplicate(rs, s):
        rs[61] = copy.deepcopy(rs[60])

    def arm_label_flip(rs, s):
        m = rs[20]["metrics"]
        m["NPW fitted"], m["NPW matched"] = m["NPW matched"], m["NPW fitted"]

    def decision_label_flip(rs, s):
        s["primary_decision"] = "tie"

    def count_change(rs, s):
        s["primary_sign_counts"]["positive"] += 1
        s["primary_sign_counts"]["negative"] -= 1

    tests = [("reorder two repetitions", reorder), ("score change +0.01 in one MAE", score_change),
             ("score change +1e-6 in one MAE", tiny_score_change), ("swap two repetitions' scores", swap_two_scores),
             ("membership: last repetition relabelled as development repetition 1000", membership_dev_rep),
             ("membership: one repetition dropped", membership_drop), ("membership: one repetition duplicated over another", membership_duplicate),
             ("label flip: NPW fitted and NPW matched swapped in one repetition", arm_label_flip),
             ("label flip: decision changed to tie", decision_label_flip), ("count change: one positive moved to negative", count_change)]
    for name, fn in tests:
        rs, s = copy.deepcopy(records), copy.deepcopy(summary)
        fn(rs, s)
        yield name, rs, s


def main(dry_run):
    facts = protocol_facts()
    records, summary = read_jsonl(f"{RUN}/progress.jsonl"), json.load(open(os.path.join(PKG, RUN, "summary.json")))
    dev_reps = [r["rep"] for r in read_jsonl(DEV)]
    n_models = int(len(np.load(POOL)["true_auc"]))
    fchecks, printed = file_checks(facts)
    checks, recomputed = content_checks(records, summary, printed, dev_reps, n_models, facts)
    tests = []
    for name, rs, s in corruptions(records, summary):
        caught = [c["name"] for c in content_checks(rs, s, printed, dev_reps, n_models, facts)[0] if not c["ok"]]
        tests.append({"name": name, "rejected": bool(caught), "caught_by": caught})
    all_checks = fchecks + checks
    passed = all(c["ok"] for c in all_checks) and all(t["rejected"] for t in tests)
    record = {
        "validator": "validate/validate_extension.py", "label": "separately implemented local validation",
        "inputs": {rel: sha256(os.path.join(PKG, rel)) for rel in INPUTS},
        "pool_file": {"path": os.path.relpath(POOL, ROOT), "sha256": sha256(POOL), "n_models": n_models},
        "passed": passed, "checks": all_checks, "corruption_tests": tests,
        "recomputed": {"primary_endpoint": recomputed["primary"]["mean"], "primary": recomputed["primary"],
                       "primary_decision": recomputed["decision"], "sign": recomputed["sign"], "mechanism": recomputed["mechanism"],
                       "secondary_mae_fitted_minus_standard": recomputed["secondary_mae_fitted_minus_standard"],
                       "secondary_mae_matched_minus_standard": recomputed["secondary_mae_matched_minus_standard"],
                       "n_reps": len(records), "n_models": n_models},
        "tolerances": {"deterministic": EXACT, "bootstrap_endpoint": BOOT_TOL, "rho_bootstrap_endpoint": RHO_BOOT_TOL},
        "not_checked": [
            "Per-model estimates are not saved, so each repetition's MAE, signed error, C-index and error slope are taken from progress.jsonl, not recomputed from estimates.",
            "The data generator, the 200-row sampling, the nuisance fits and the NPW estimator are not reimplemented here; the clean rerun repeats them with the sealed code."],
    }
    for c in all_checks:
        print(("ok   " if c["ok"] else "FAIL ") + c["name"] + ": " + c["detail"])
    for t in tests:
        print(("rejected " if t["rejected"] else "MISSED   ") + t["name"] + f" ({len(t['caught_by'])} checks)")
    print("passed" if passed else "FAILED")
    if not dry_run:
        with open(os.path.join(PKG, OUT), "x") as f:
            json.dump(record, f, indent=1)
            f.write("\n")
        print(f"wrote {OUT}")
    return 0 if passed else 1


if __name__ == "__main__":
    sys.exit(main("--dry-run" in sys.argv[1:]))
