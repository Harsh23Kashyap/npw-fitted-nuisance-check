# src/npw_study

The study's own Python package, sealed in results/freeze.json before the extension ran. Do not edit these files; corrections go in an AMENDMENT file.

- dgp.py: the synthetic data generator, adapted from MLD3/NPW (Apache License 2.0, copy in src/LICENSE-NPW).
- pool.py: trains and selects the reduced XGBoost model pool.
- nuisance.py: the paper's synthetic noise model and the cross-fitted logistic T-learner.
- estimators.py: the Standard, Naive and NPW AUROC estimates.
- experiment.py: one repetition across all arms.
- analysis.py: the paired difference, bootstrap intervals, sign test and mechanism check.

Tests are in tests/; run them with `environment/.venv/bin/python -m pytest -q tests` from the package folder.
