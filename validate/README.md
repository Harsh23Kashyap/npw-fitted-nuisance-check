# validate

- validate_extension.py: recomputes the primary result, sign counts, mechanism check, secondary contrasts and arm means from run-1's saved records, and plants 10 corruptions that it must reject. It imports no producer code. `--dry-run` prints the checks without writing results/extension-validation.json.
- compare_rerun.py: compares results/extension/run-2 with run-1 at an absolute tolerance of 1e-9, timings excluded, and writes results/rerun.json once.

Run from the package folder: `environment/.venv/bin/python validate/validate_extension.py --dry-run`. The validator also checks the pool file's sha256, so the pool must be in the shared cache first.
