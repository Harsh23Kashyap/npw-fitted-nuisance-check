"""Check a comparison exported from the repetition bench against the site's data.json.

Usage: python3 website/tools/check_export.py <export.json> [data.json]
Exit 0 when the export's provenance and every exported figure match the data; exit 1 otherwise.
"""
import hashlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_DATA = [os.path.join(HERE, "..", "dist", "data.json"), os.path.join(HERE, "..", "public", "data.json")]


def main(argv):
    if len(argv) < 2:
        print("usage: check_export.py <export.json> [data.json]")
        return 1
    export = json.load(open(argv[1]))
    data_path = argv[2] if len(argv) > 2 else next((p for p in DEFAULT_DATA if os.path.exists(p)), None)
    if not data_path:
        print("FAIL no data.json found; build the site first")
        return 1
    data = json.load(open(data_path))
    problems = []
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data.get("data_sha256"):
        problems.append("data.json does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256"):
        if export.get(key) != data.get(key):
            problems.append(f"{key} {export.get(key)!r} does not match data.json ({data.get(key)!r})")
    known = {c["id"] for c in data["claims"]}
    ids = export.get("claim_ids") or []
    if not ids or not set(ids) <= known:
        problems.append(f"claim_ids {ids} are missing or not in data.json")
    reps = {r["rep"]: r for r in data["repetitions"]}
    pair = []
    for role in ("selected", "compared"):
        rec = export.get(role)
        if not isinstance(rec, dict) or rec.get("rep") not in reps:
            problems.append(f"{role} repetition missing or unknown")
            continue
        if rec != reps[rec["rep"]]:
            problems.append(f"{role} repetition {rec['rep']} differs from data.json")
        pair.append(reps[rec["rep"]])
    if len(pair) == 2:
        diff = export.get("selected_minus_compared", {})
        expect = {"d": pair[0]["d"] - pair[1]["d"], "s_omega": pair[0]["s_omega"] - pair[1]["s_omega"]}
        for key, value in expect.items():
            if not isinstance(diff.get(key), (int, float)) or abs(diff[key] - value) > 1e-12:
                problems.append(f"selected_minus_compared.{key} is not the difference of the two records")
    for p in problems:
        print("FAIL", p)
    if not problems:
        print(f"PASS export matches data.json (repetitions {pair[0]['rep']} and {pair[1]['rep']}, claims {', '.join(ids)})")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
