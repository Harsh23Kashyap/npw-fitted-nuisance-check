"""Write public/data.json from validated results only. Fails if a validation did not pass or its input hash changed."""
import hashlib
import json
import os

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
OUT = os.path.join(os.path.dirname(__file__), "..", "public", "data.json")
RUN = "results/extension/run-1"
CONFIG = "scripts/extension_config.json"
ARMS = ["Standard", "Naive", "NPW v=0.01", "NPW fitted", "NPW matched"]


def sha256(path):
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def load_rows():
    with open(os.path.join(PKG, RUN, "progress.jsonl")) as f:
        return [json.loads(line) for line in f if line.strip()]


def repetition(row, line):
    m, d = row["metrics"], row["diag"]
    return {
        "rep": row["rep"],
        "line": line,
        "mae": {a: m[a]["mae"] for a in ARMS},
        "d": m["NPW fitted"]["mae"] - m["NPW matched"]["mae"],
        "n_treated": d["n_treated"],
        "s_omega": d["s_omega"],
        "s_tau": d["s_tau"],
        "slope_fitted": d["direct_slope_fitted"],
        "slope_matched": d["direct_slope_matched"],
    }


def main():
    validations = [f for f in os.listdir(os.path.join(PKG, "results")) if f.endswith("-validation.json")]
    assert validations, "no validation results"
    for name in validations:
        rec = json.load(open(os.path.join(PKG, "results", name)))
        assert rec["passed"] is True, f"{name} did not pass"
        for rel, digest in rec["inputs"].items():
            assert sha256(os.path.join(PKG, rel)) == digest, f"{rel} changed after {name}"
    validated = json.load(open(os.path.join(PKG, "results", "extension-validation.json")))["inputs"]
    for rel in (f"{RUN}/progress.jsonl", f"{RUN}/summary.json"):
        assert rel in validated, f"{rel} is not an input of the extension validation"

    claims = json.load(open(os.path.join(PKG, "claims.json")))["claims"]
    summary = json.load(open(os.path.join(PKG, RUN, "summary.json")))
    config = json.load(open(os.path.join(PKG, CONFIG)))
    rows = load_rows()
    reps = [repetition(r, i + 1) for i, r in enumerate(rows)]
    primary = summary["primary_mae_fitted_minus_matched"]
    saved = min(reps, key=lambda r: abs(r["d"] - primary["mean"]))
    data = {
        "schema": 1,
        "package_version": "1.0.0",
        "claims": [{k: c[k] for k in ("id", "text", "label", "evidence", "display_values")} for c in claims],
        "arms": ARMS,
        "cohort": {
            "n": primary["n"],
            "mean": primary["mean"],
            "ci95": primary["ci95"],
            "margin": config["tie_margin"],
            "decision": summary["primary_decision"],
            "rep_first": reps[0]["rep"],
            "rep_last": reps[-1]["rep"],
        },
        "saved_rep": saved["rep"],
        "repetitions": reps,
        "sources": {rel: sha256(os.path.join(PKG, rel)) for rel in (f"{RUN}/progress.jsonl", f"{RUN}/summary.json", CONFIG)},
    }
    body = json.dumps(data, sort_keys=True)
    data["data_sha256"] = hashlib.sha256(body.encode()).hexdigest()
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        json.dump(data, f, indent=1)
    print("wrote", os.path.relpath(OUT, PKG), len(reps), "repetitions")


if __name__ == "__main__":
    main()
