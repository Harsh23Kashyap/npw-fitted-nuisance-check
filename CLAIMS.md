# Claims

Every sentence and number planned for the site or the email, with its evidence label and evidence files. Machine copy: claims.json. Written 2026-12-02.

## C1

On 150 sealed synthetic repetitions (ATE 0.2, 200 rows each, 60 models), NPW with cross-fitted logistic nuisance estimates had a mean absolute AUROC error 0.00620 higher than NPW with independent noise of the same size (95% interval 0.00495 to 0.00746).

- Label: `separately implemented local validation`
- Evidence: `results/extension/run-1/summary.json#/primary_mae_fitted_minus_matched/mean`, `results/extension/run-1/summary.json#/primary_mae_fitted_minus_matched/ci95`, `results/extension-validation.json#/recomputed/primary`
- Display values: 150, 0.2, 200, 60, 0.00620, 95, 0.00495, 0.00746

## C2

The result is recorded as inconclusive: the protocol's precision floor was a 95% half-width of 0.001 and the run gave 0.00126, because the per-repetition SD was 0.00796 against the 0.00506 used to size the cohort.

- Label: `actual local execution`
- Evidence: `results/extension-run.json#/precision_floor`, `results/extension/run-1/summary.json#/primary_mae_fitted_minus_matched/half_width`, `results/extension/run-1/summary.json#/primary_mae_fitted_minus_matched/sd`, `PROTOCOL.md#Evaluation cohort`
- Display values: 95, 0.001, 0.00126, 0.00796, 0.00506

## C3

The sealed decision rule, which does not use the floor, returns supported: the interval lies above zero and the difference is above the 0.002 margin.

- Label: `separately implemented local validation`
- Evidence: `results/extension/run-1/summary.json#/primary_decision`, `results/extension-validation.json#/recomputed/primary_decision`, `PROTOCOL.md#Analysis plan`
- Display values: 0.002

## C4

The difference was positive in 121 of 150 repetitions and negative in 29.

- Label: `separately implemented local validation`
- Evidence: `results/extension/run-1/summary.json#/primary_sign_counts`, `results/extension-validation.json#/recomputed/sign`
- Display values: 121, 150, 29

## C5

Mean absolute error over 60 models and 150 repetitions: Standard 0.0404, Naive 0.0406, NPW with the paper's noise at v = 0.01 0.0264, NPW fitted 0.0333, NPW matched 0.0271.

- Label: `separately implemented local validation`
- Evidence: `results/extension/run-1/summary.json#/arm_means`, `results/extension-validation.json#/checks`
- Display values: 60, 150, 0.0404, 0.0406, 0.01, 0.0264, 0.0333, 0.0271

## C6

With fitted estimates NPW still beat the control-rows-only Standard estimate, by 0.00705 in mean absolute error (95% interval 0.00577 to 0.00836), against 0.01325 (95% interval 0.01219 to 0.01438) with matched noise; these comparisons are descriptive.

- Label: `separately implemented local validation`
- Evidence: `results/extension/run-1/summary.json#/secondary_mae_fitted_minus_standard`, `results/extension/run-1/summary.json#/secondary_mae_matched_minus_standard`, `results/extension-validation.json#/recomputed/secondary_mae_fitted_minus_standard`
- Display values: 0.00705, 95, 0.00577, 0.00836, 0.01325, 0.01219, 0.01438

## C7

The shrinkage of the fitted omega estimate tracked the omega term's error: Spearman rho 0.825 (95% interval 0.768 to 0.866) between the calibration slope minus 1 and the error slope, with a mean calibration slope of 0.825.

- Label: `separately implemented local validation`
- Evidence: `results/extension/run-1/summary.json#/mechanism_spearman_s_omega_minus_1_vs_direct_slope`, `results/extension/run-1/summary.json#/diag_means/s_omega`, `results/extension-validation.json#/recomputed/mechanism`
- Display values: 0.825, 95, 0.768, 0.866, 1

## C8

On 30 development repetitions our reimplementation reproduced the paper's ordering, with NPW at v = 0.01 cutting Standard's mean absolute error by 36.3% (0.0398 to 0.0254).

- Label: `actual local execution`
- Evidence: `results/baseline/dev-slice/summary.json#/arm_means`, `BASELINE_FIDELITY.md#Verdict`
- Display values: 30, 0.01, 36.3, 0.0398, 0.0254

## C9

The authors' released outputs at ATE 0.2 (62 models by 100 repetitions) give 0.0411 for Standard and 0.0263 for NPW at v = 0.01, a 36% reduction.

- Label: `released-output replay`
- Evidence: `results/baseline/released-replay.json#/fig2a_ate_0.2`
- Display values: 0.2, 62, 100, 0.0411, 0.0263, 0.01, 36

## C10

A separately written validator recomputed the primary result from the saved per-repetition records and rejected 10 of 10 planted corruptions.

- Label: `separately implemented local validation`
- Evidence: `results/extension-validation.json#/recomputed`, `results/extension-validation.json#/corruption_tests`
- Display values: 10

## C11

A clean rerun of the sealed code in the same environment matched all 65 summary fields and 5,550 per-repetition fields exactly.

- Label: `clean rerun`
- Evidence: `results/rerun.json#/fields_compared`, `results/rerun.json#/max_abs_difference`
- Display values: 65, 5550

## C12

This covers one synthetic data-generating process, one reduced pool of 60 XGBoost models and one logistic nuisance learner.

- Label: `actual local execution`
- Evidence: `PROTOCOL.md#Validation scope`, `results/pool.json#/n_selected`
- Display values: 60

## C13

Not run here: the gradient-boosted nuisance learner the paper uses on real data, ATEs 0.1 and 0.3, other sample sizes, the released full-scale pool, and the AMR-UTI and readmission data.

- Label: `unrun`
- Evidence: `PROTOCOL.md#Unrun`
- Display values: 0.1, 0.3
