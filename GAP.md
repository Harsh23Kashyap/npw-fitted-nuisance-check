# Gap analysis

Paper: Chen, Sjoding, Wiens, "Measuring Model Performance in the Presence of an Intervention", AAAI 2026, arXiv 2511.05805v2. Depth: express reading (7 of 16 pages read, 9 skimmed; see READ_COVERAGE.json). Written 2026-12-02.

## Demonstrated

- Method: in a randomized trial, the AUROC of a risk model for the outcome without intervention is estimated with NPW, AUC_NPW = (1 - pi) AUC_D0 + pi (AUC_omega + AUC_tau) / 2. The control term is the usual AUROC on control rows; the two treated-arm terms reweight rows with the nuisance parameters omega(x) (baseline outcome probability) and tau(x) (conditional effect). Released code: the `Combine` method in `src/eval/auroc.py`.
- Theory (skimmed, not checked here): the naive estimate that pools both arms is biased, the paper gives the condition under which it picks the wrong model, and NPW is unbiased when the nuisance estimates are unbiased.
- Synthetic evidence: 100,000 generated rows, 20 features, treatment share 0.5, heterogeneous effect, ATE from 0.0 to 0.3; each repetition samples n = 200 rows; 100 repetitions per setting. Nuisance estimates are the true omega and tau plus independent zero-mean Gaussian noise of variance v in {0.01, 0.5, 1.0} (paper source, Nuisance Parameter Estimation subsection).
- Released outputs, replayed here (`results/baseline/released-replay.json`, 62 models by 100 repetitions at ATE 0.2): mean MAE Standard 0.0411, Naive 0.0382, NPW v = 0.01 0.0263, v = 0.5 0.0314, v = 1.0 0.0361. Mean C-index at ATE 0.2: Standard 0.8913, Naive 0.9086, NPW 0.9315, 0.9205 and 0.9108 for the three variances.
- Real data: AMR-UTI (PhysioNet credentialed) and a Michigan Medicine readmission trial (private), both with cross-fitted nuisance estimates.

## Reproducible here

- The synthetic dataset. Our generator follows the released draw order, and the regenerated data match the released summary values exactly at ATE 0.0, 0.2 and 0.3 (ATE, share of negatives N = 0.55274, treated-outcome rate P = 0.45325, 0.64864 and 0.74914), compared against the released `rank_eval.csv` files.
- The estimators (Standard, Naive, NPW), reimplemented from the Apache 2.0 code and vectorized over models; unit tests compare them against scikit-learn and the released loop code.
- Not the released model pool: the released search is 100 draws by 5 folds for each of 241 training sizes, and the released runs used 65, 62 and 59 models at ATE 0.0, 0.2 and 0.3. We train one reduced pool (5 draws by 3 folds, same 241 sizes, same search space and scorer) and reuse it for every arm, so per-repetition estimates cannot match the released ones; only aggregate orderings and magnitudes can.
- The released per-repetition outputs for Standard, Naive and NPW at all 7 ATEs (11,700 CSV files, 51 MB, in the shared cache), which give the exact Figure 2 values instead of values read off the plot.
- Out of scope: the AMR-UTI and readmission results (Figures 3 and 4) and the power analysis, because the data are credentialed or private.

## Weakness

- The synthetic noise model is the one case in which the omega-weighted term stays unbiased by construction. The pair weight is omega_hat_i (1 - omega_hat_j); independent zero-mean noise averages out over pairs whatever the model's scores are. A fitted estimate's error is a function of x, so it can correlate with the model's score rank F(f). To first order the AUC_omega error is cov(e, F(f)) / (mu0 (1 - mu0)) for error e. If omega_hat is shrunk or stretched around its mean by slope s, the error is about (s - 1)(A - 0.5) for a model with true AUROC A (derivation in IDEAS.md, not yet checked numerically). The synthetic study therefore varies the size of the nuisance error but never its structure.
- The paper's claim that the improvement "is robust against degradations in the quality of nuisance parameter estimates" rests on that magnitude sweep. Its stated limitation ("our empirical results heavily depend on the quality of the nuisance parameter estimates") comes with no diagnostic for which kind of error hurts.
- Smaller points from the reading: v = 0.5 and 1.0 put noise with standard deviation 0.71 and 1.0 on probabilities in [0, 0.9], so most perturbed values fall outside [0, 1]; the paper's equation for tau differs from the released code (open question 1 in READ_COVERAGE.json); the omega term in the code runs over all n rows, not only treated rows (open question 3). We follow the code.

## Prior work

- Inside the paper: the synthetic study sweeps the noise variance only. The real-data experiments use cross-fitted estimates. In the sections read, no experiment compares fitted estimates with noise of the same size.
- Later work and related estimators: not searched (quick depth). The closest work met in the reading is the paper itself, above.

## Outcomes

- Useful: on the sealed evaluation cohort, NPW with cross-fitted nuisance estimates has a higher MAE than NPW with independent noise of the same per-parameter mean squared error, by at least the 0.002 margin with the 95% interval above zero. The mechanism check must also hold: the error slope of the omega term tracks s_omega - 1. Together these would show that the paper's noise model understates NPW's error for realistic estimates, and they would give a concrete check for practitioners (the calibration slope of omega_hat).
- Tie: the 95% interval of the paired difference lies inside plus or minus 0.002. The paper's noise model is then an adequate stand-in at matched error size, and its synthetic results carry over to fitted estimates of that size. This is also a reportable result.
- Opposite: the interval lies below zero (fitted estimates do better than matched noise). Reported as found.
- Failure: the baseline does not reproduce the reported ordering (the extension is then not run), the interval is wider than the margin (inconclusive), or the sealed runner fails (kept with its logs).
