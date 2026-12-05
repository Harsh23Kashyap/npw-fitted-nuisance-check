# Extension ideas

Written 2026-12-02 at quick depth, after GAP.md. All ideas are `proposed`.

## Candidates

1. Fitted against magnitude-matched nuisance error (chosen). Keep the paper's synthetic setting (n = 200, ATE 0.2, the same estimators). Compare NPW with cross-fitted T-learner estimates of omega and tau against NPW with independent Gaussian noise whose mean squared error equals the fitted estimate's, per repetition and per parameter. This separates the structure of the nuisance error from its size, which the paper's v sweep does not.
2. Coverage of interval estimates for NPW. The paper names the variance of augmented AUROCs as future work. Check whether a percentile bootstrap over the 200 trial rows gives 95% intervals for AUC_NPW that cover the true AUROC 95% of the time. Same pipeline, one extra loop.
3. Slope correction. If candidate 1 shows a bias that tracks the calibration slope of omega_hat, rescale omega_hat around its mean by an estimated slope before weighting, and measure how much MAE that recovers. Depends on candidate 1.
4. Unequal allocation. The treated terms carry weight pi, so NPW's gain should shrink as the treatment share drops from 0.5. Sweep pi in {0.2, 0.35, 0.5} at fixed n. Needs new data generation only.

## Novelty check

Not searched (quick depth). The closest paper met in the reading is the target paper itself (arXiv 2511.05805v2). Its synthetic study varies only the variance of independent noise added to the true nuisance parameters, and its real-data experiments use cross-fitted estimates. In the sections read, it does not compare the two at matched error size. No citing or later work was checked, so novelty against the wider literature is unknown.

## Chosen hypothesis

Mechanism. For pair weights w_i (1 - w_j) with w = omega_hat, the omega term is approximately 0.5 + cov(w, F(f)) / (mu0 (1 - mu0)), where F(f) is the model's score rank. The true AUROC is approximately 0.5 + cov(omega, F(f)) / (mu0 (1 - mu0)) (second-order pair terms dropped in both). Independent zero-mean noise leaves cov(w, F(f)) unchanged in expectation. An estimate of the form omega_hat = mu0 + s (omega - mu0) + noise scales it by s. Its omega-term error is then about (s - 1)(A - 0.5), so the error grows with the model's true AUROC A and its sign follows s - 1. A cross-fitted logistic T-learner trained on about 80 rows per arm and fold will not have s = 1, so its error has this structure.

Hypothesis. At ATE 0.2 and n = 200, NPW with cross-fitted nuisance estimates has a higher mean absolute AUROC error than NPW with independent noise of the same per-parameter mean squared error (primary endpoint, paired by repetition).

Mechanism check. Across repetitions, the omega-term error slope against (A - 0.5) has a positive Spearman correlation with s_omega - 1 for fitted estimates. Its mean is near zero for matched noise.

Outcomes that can be told apart:

- Supported: the paired difference in MAE (fitted minus matched) has a 95% interval above zero and a mean of at least 0.002, and the mechanism check holds.
- Tie: the interval lies inside plus or minus 0.002; error size alone predicts NPW's accuracy.
- Opposite: the interval lies below zero.
- Mechanism not supported: the primary difference is positive but the slope correlation interval includes zero. In that case the extra error comes from something other than the scaling described above, and the result is reported that way.
