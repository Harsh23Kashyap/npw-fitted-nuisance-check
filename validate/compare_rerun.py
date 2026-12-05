"""Compare the clean rerun (results/extension/run-2) with the sealed run (run-1) under the PROTOCOL.md rule:
every number in summary.json within an absolute 1e-9. Per-repetition records are compared under the same
rule. Timings are excluded. Writes results/rerun.json once and never overwrites it."""
import gzip
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOL = 1e-9
EXCLUDED = {"seconds", "t"}


def flatten(obj, prefix=""):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k not in EXCLUDED:
                yield from flatten(v, f"{prefix}.{k}" if prefix else k)
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            yield from flatten(v, f"{prefix}[{i}]")
    else:
        yield prefix, obj


def diff(a, b, where):
    fa, fb = dict(flatten(a)), dict(flatten(b))
    out, worst = [], 0.0
    for key in sorted(set(fa) | set(fb)):
        x, y = fa.get(key), fb.get(key)
        if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool):
            worst = max(worst, abs(x - y))
            if abs(x - y) > TOL:
                out.append({"file": where, "field": key, "run-1": x, "run-2": y})
        elif x != y:
            out.append({"file": where, "field": key, "run-1": x, "run-2": y})
    return out, len(fa), worst


def load(run):
    base = os.path.join(PKG, "results", "extension", run)
    with open(os.path.join(base, "progress.jsonl")) as f:
        rows = [json.loads(line) for line in f if line.strip()]
    return json.load(open(os.path.join(base, "summary.json"))), rows


def main():
    s1, r1 = load("run-1")
    s2, r2 = load("run-2")
    differences, n_summary, worst_summary = diff(s1, s2, "summary.json")
    rows_diff, n_rows, worst_rows = diff(r1, r2, "progress.jsonl")
    differences += rows_diff
    receipt = json.load(gzip.open(os.path.join(PKG, "results", "receipts", "extension-run-2.json.gz")))
    py = f"{PKG}/environment/.venv/bin/python"
    record = {
        "label": "clean rerun",
        "environment": ("the sealed uv environment (environment/.venv, Python 3.11.15, uv.lock unchanged), no new build; "
                        "python -B with PYTHONDONTWRITEBYTECODE=1, PYTHONPYCACHEPREFIX set to an empty, never-created "
                        "directory so no existing __pycache__ was read, PYTHONNOUSERSITE=1; 0 .pyc files written during the run"),
        "commands": [
            "cd ../../toolkit && python3 -m prt heavy -- /usr/bin/env "
            f"PYTHONDONTWRITEBYTECODE=1 PYTHONPYCACHEPREFIX={PKG}/private/no-pycache PYTHONNOUSERSITE=1 "
            f"{py} -B {PKG}/scripts/with_receipt.py {PKG}/results/receipts/extension-run-2.json.gz -- {py} -B scripts/rerun_extension.py",
            f"cd {PKG} && {py} -B validate/compare_rerun.py"],
        "wrapper": ("scripts/rerun_extension.py runs the sealed scripts/run_extension.py main(run_name='run-2') unedited; "
                    "it redirects only the final run record from results/extension-run.json (run-1's, already present) "
                    "to results/extension/run-2/runner-record.json"),
        "receipt": {"path": "results/receipts/extension-run-2.json.gz", "returncode": receipt["returncode"],
                    "seconds": receipt["seconds"], "stderr_empty": not receipt["stderr"]},
        "methods_rerun": ["Standard", "Naive", "NPW v=0.01", "NPW v=0.5", "NPW v=1.0", "NPW fitted", "NPW matched"],
        "compared": ["results/extension/run-1/summary.json against run-2/summary.json, every field",
                     "results/extension/run-1/progress.jsonl against run-2/progress.jsonl, every field of every repetition"],
        "fields_compared": {"summary.json": n_summary, "progress.jsonl": n_rows},
        "excluded_fields": ["seconds (summary.json)", "t (progress.jsonl elapsed time)"],
        "tolerances": {"numeric_absolute": TOL, "strings": "exact", "source": "PROTOCOL.md, Rerun tolerance"},
        "max_abs_difference": {"summary.json": worst_summary, "progress.jsonl": worst_rows},
        "matched": not differences and receipt["returncode"] == 0,
        "differences": differences,
    }
    with open(os.path.join(PKG, "results", "rerun.json"), "x") as f:
        json.dump(record, f, indent=1)
        f.write("\n")
    print(json.dumps({k: record[k] for k in ("matched", "fields_compared", "max_abs_difference")}, indent=1))
    print(f"{len(differences)} differences")
    return 0 if record["matched"] else 1


if __name__ == "__main__":
    sys.exit(main())
