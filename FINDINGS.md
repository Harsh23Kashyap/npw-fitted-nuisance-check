# Findings

Paper: Chen, Sjoding, Wiens, "Measuring Model Performance in the Presence of an Intervention", AAAI 2026, arXiv 2511.05805v2. Code: github.com/MLD3/NPW at a398bede (Apache License 2.0). Written 2026-12-02.

Question: in the paper's synthetic setting at ATE 0.2 and n = 200, does NPW lose accuracy when its nuisance estimates come from a cross-fitted logistic T-learner instead of the paper's independent Gaussian noise, with the size of the error held equal?

## Primary result: inconclusive (precision floor missed)

- On the sealed evaluation cohort (repetitions 2000 to 2149, 150 of 150 run, 60 pool models per repetition), D = MAE(NPW fitted) minus MAE(NPW matched) was 0.00620, with a 95% bootstrap interval of 0.00495 to 0.00746. D was positive in 121 of 150 repetitions and negative in 29 (sign test p = 1.5e-14).
- PROTOCOL.md set a precision floor of a 95% half-width of at most 0.001. The run gave 0.00126, because the per-repetition SD of D was 0.00796, against the 0.00506 from the development slice that sized the cohort and above that SD's 90% upper bound of 0.00613. The study plan says a result below its precision floor is recorded as inconclusive and never as favourable, so the recorded verdict is inconclusive.
- The sealed decision rule in PROTOCOL.md does not use the floor. Applied as written it returns "supported": the interval is above zero and D is above the 0.002 margin. That output sits next to the verdict here and does not replace it.
- Computed after the run, not part of the protocol: at the observed SD a 0.001 half-width would need 244 repetitions, and the minimum detectable effect at 80% power is 0.00182 (planned: 0.00116). The protocol forbids extending the cohort, so it was not extended.

Evidence: `actual local execution` (results/extension/run-1/summary.json, receipt results/receipts/extension-run-1.json.gz), `separately implemented local validation` (results/extension-validation.json), `clean rerun` (results/rerun.json).

## Control

The primary control is NPW matched. It runs the same estimator on the same 200 rows, using the true omega and tau plus independent Gaussian noise whose standard deviation equals the fitted estimates' root mean squared error on those rows. The two arms differ only in the structure of the error.

Means over 60 models by 150 repetitions:

| Arm | Mean MAE | Mean C-index |
|---|---|---|
| Standard (control rows only) | 0.0404 | 0.886 |
| Naive (both arms pooled) | 0.0406 | 0.902 |
| NPW, paper's noise, v = 0.01 | 0.0264 | 0.927 |
| NPW fitted | 0.0333 | 0.908 |
| NPW matched | 0.0271 | 0.925 |

Secondary, descriptive, paired against Standard (the control for the practitioner question): NPW fitted minus Standard was -0.00705 (95% interval -0.00836 to -0.00577), and NPW matched minus Standard was -0.01325 (-0.01438 to -0.01219). In this setting NPW with fitted estimates still had a lower MAE than Standard, as the paper reports for its noise model. The gain was 0.00705 instead of 0.01325.

## Mechanism check

IDEAS.md predicted that if omega_hat is shrunk around its mean with calibration slope s_omega, the omega term's error for a model with true AUROC A is about (s_omega - 1)(A - 0.5). Across the 150 repetitions, the Spearman correlation between s_omega - 1 and the fitted arm's omega-term error slope was 0.825 (95% interval 0.768 to 0.866). Mean s_omega was 0.825 and mean s_tau 0.851. The mean omega-term error slope was -0.143 for the fitted arm and 0.0064 for the matched arm. The interval's lower end is above zero, so the check holds as the protocol defines it. Because the primary verdict is inconclusive, this check is descriptive.

## Baseline

On a 30-repetition development slice (repetitions 1000 to 1029), our reimplementation reproduced the paper's ordering. Mean MAE was 0.0254 for NPW v = 0.01 and 0.0398 for Standard, a 36.3% reduction. The authors' released per-repetition outputs at ATE 0.2 (62 models by 100 repetitions, `released-output replay`) give 0.0263 and 0.0411, a 36% reduction. The C-index order NPW above Naive above Standard also held (0.9283, 0.9042, 0.8850). The baseline was within tolerance on 3 of 3 criteria, all set before the slice ran (BASELINE_FIDELITY.md).

## Relation to the paper

This does not contradict the paper's results. With the paper's own noise model our numbers follow its ordering, and NPW with fitted estimates still beat Standard. The study changes the setup (fitted nuisance estimates in place of independent noise), and its primary comparison is inconclusive.

## What failed

- The precision floor: half-width 0.00126 against the 0.001 target, from an SD of 0.00796 against the planned 0.00506.
- Nothing else failed. The sealed run exited 0 on 150 of 150 repetitions. The validator passed every check and rejected 10 of 10 planted corruptions. The clean rerun matched run-1 with a largest absolute difference of 0.0 over 65 summary fields and 5,550 per-repetition fields.

## Validation and rerun

- `separately implemented local validation`: validate/validate_extension.py imports no producer module. From run-1's saved records it recomputed D (match to 1e-9), the sign counts, the Spearman rho, both secondary endpoints, 28 of 28 arm means and the decision. Its bootstrap intervals came from a separate draw and agreed within 4.3e-5 (tolerance 2e-4). The rho interval agreed within 0.0024 (tolerance 0.01).
- The validator does not recompute per-repetition MAE from model estimates, because those are not saved. It does not reimplement the generator, the sampling, the nuisance fits or the NPW estimator.
- `clean rerun`: the sealed code ran again, unedited, into a new run directory in the same sealed environment. Same code and same environment means it is not a fresh reproduction.

## Limits

- Scope: one data-generating process, one ATE (0.2), one sample size (200) and one treatment share (0.5). One reduced pool of 60 XGBoost models (true AUROC 0.502 to 0.862, trained with 5 search draws by 3 folds instead of the released 100 by 5) and one nuisance learner, a logistic T-learner on about 80 rows per arm and fold. The paper's real-data experiments use a gradient-boosted learner, so these results say nothing about the size of any effect on AMR-UTI or the readmission trial.
- All results are conditional on the one pool. The 60 models in a repetition share a sample and are averaged inside the repetition, never counted as independent.
- The matched arm holds each parameter's mean squared error equal. It does not copy other features of the fitted error, such as the coupling of the omega and tau errors through tau_hat = mu1_hat - omega_hat.
- Express reading: 7 of 16 paper pages read and 9 skimmed. Where the paper and the code differ (the tau formula, and the omega term running over all rows), the code was followed.

## Unrun

- A gradient-boosted nuisance learner with randomized search, as in the paper's real-data experiments.
- ATEs 0.1 and 0.3, and other sample sizes, on our pool.
- The released full-scale model pool (120,500 fits per ATE).
- A cohort large enough to meet the precision floor (about 244 repetitions at the observed SD). This would need a new sealed protocol, because this one does not allow extension.
- Reruns of the development slice (scripts/run_baseline.py) and of the released-output replay (scripts/replay_released.py).
- A validator that rebuilds per-model estimates from the generator and the pool.
- The AMR-UTI and readmission experiments (credentialed or private data).
