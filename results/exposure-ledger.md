# Exposure ledger

Every look at data or results before the seal, in order. The evaluation cohort (repetitions 2000 to 2149 of the sampling stream) has not been touched.

| Time (2026-12-02) | What was looked at | Seeds or slice | Used for |
|---|---|---|---|
| about 00:42 | Dataset summary values (ATE, N, P) of our regenerated data against the released `rank_eval.csv` files | generator seed 42; ATE 0.0, 0.2, 0.3 | generator fidelity (preflight) |
| 00:43 | Released per-repetition outputs: Standard, Naive and NPW at 3 variances, all 7 ATEs (C-index) and ATE 0.2 (MAE) | released repetitions 0 to 99 | Reported values in BASELINE_FIDELITY.md and GAP.md |
| 00:45 to 00:46 | Unit tests on small synthetic arrays and the full dataset summary | test seeds 0 to 4; generator seed 42 | code checks |
| 00:48 | Model pool true AUROCs (60 models, 0.502 to 0.862) | pool seeds 42 plus training size | pool description |
| 00:48 | Development slice, every arm including the two extension arms | repetitions 1000 to 1029 | baseline verdict, discriminating-power check, cohort size, hypothesis direction |

The development slice showed the extension's primary difference before the protocol was written (fitted minus matched MAE: mean 0.0046, 95% interval 0.0029 to 0.0065, 30 repetitions). PROTOCOL.md was written after that look. The sealed test runs on repetitions that were never used.
