"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")
RUN = "results/extension/run-1"
CONFIG = "scripts/extension_config.json"


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def main():
    data = json.load(open(DIST))
    problems = []
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    if len(data["claims"]) != len(claims):
        problems.append(f"{len(data['claims'])} claims projected, {len(claims)} in claims.json")
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
            continue
        for key in ("text", "label", "evidence", "display_values"):
            if src[key] != c[key]:
                problems.append(f"claim {c['id']} {key} differs from claims.json")

    rows = [json.loads(line) for line in open(os.path.join(PKG, RUN, "progress.jsonl")) if line.strip()]
    if len(rows) != len(data["repetitions"]):
        problems.append(f"{len(data['repetitions'])} repetitions projected, {len(rows)} in progress.jsonl")
    for i, (row, rec) in enumerate(zip(rows, data["repetitions"])):
        m, d = row["metrics"], row["diag"]
        expect = {"rep": row["rep"], "line": i + 1, "mae": {a: m[a]["mae"] for a in data["arms"]},
                  "d": m["NPW fitted"]["mae"] - m["NPW matched"]["mae"], "n_treated": d["n_treated"],
                  "s_omega": d["s_omega"], "s_tau": d["s_tau"], "slope_fitted": d["direct_slope_fitted"],
                  "slope_matched": d["direct_slope_matched"]}
        if rec != expect:
            problems.append(f"repetition {row['rep']} differs from progress.jsonl line {i + 1}")

    summary = json.load(open(os.path.join(PKG, RUN, "summary.json")))
    primary = summary["primary_mae_fitted_minus_matched"]
    cohort = data["cohort"]
    expect = {"n": primary["n"], "mean": primary["mean"], "ci95": primary["ci95"],
              "margin": json.load(open(os.path.join(PKG, CONFIG)))["tie_margin"], "decision": summary["primary_decision"],
              "rep_first": rows[0]["rep"], "rep_last": rows[-1]["rep"]}
    if cohort != expect:
        problems.append("cohort block differs from summary.json and the sealed config")
    nearest = min(data["repetitions"], key=lambda r: abs(r["d"] - primary["mean"]))["rep"]
    if data["saved_rep"] != nearest:
        problems.append(f"saved_rep {data['saved_rep']} is not the repetition nearest the mean ({nearest})")
    for rel, digest in data["sources"].items():
        if sha256(os.path.join(PKG, rel)) != digest:
            problems.append(f"source {rel} hash differs")

    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS", f"({len(data['repetitions'])} repetitions, {len(data['claims'])} claims)")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
