# tests

- test_estimators.py: AUROC against scikit-learn with ties, the concordance index against the released loop, NPW with no treated rows, the omega term with the true omega, the generator against the released dataset summary, cross-fitting, the slope and the decision rule.
- test_runner_guard.py: the sealed runner refuses to start without the seal, after a sealed file changes, or over an existing run, and starts when the seal is intact.

Run from the package folder: `environment/.venv/bin/python -m pytest -q tests`. Both files are sealed in results/freeze.json; 12 of 12 tests passed on 2026-12-02.
