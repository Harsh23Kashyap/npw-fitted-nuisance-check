# Substance

## What an expert learns

In the paper's synthetic setting (ATE 0.2, 200 rows, 150 sealed repetitions), cross-fitted logistic nuisance estimates raised NPW's mean AUROC error by 0.00620 (95% interval 0.00495 to 0.00746) over independent noise of the same mean squared error, in step with the shrinkage of the omega estimate (Spearman rho 0.825), but the interval's half-width of 0.00126 missed the 0.001 precision floor, so the result is recorded as inconclusive.

## Strongest objection

The matched arm equalizes only each parameter's mean squared error. The fitted errors are also coupled between omega and tau (tau_hat = mu1_hat - omega_hat), and the tau estimate is shrunk as well (mean s_tau 0.851). The mechanism check looks only at the omega term, so it does not show how much of the 0.00620 gap comes from omega shrinkage. With one reduced pool of 60 models and one logistic learner on about 80 rows per arm and fold, the size of the gap may not carry over to the gradient-boosted learner the paper uses on real data.

## Auditor verdict

Accept, not thin. The package answers one sealed question against a control arm with errors of the same size, checks it with a separately written validator (10 of 10 planted corruptions rejected) and an exact clean rerun (65 summary and 5,550 per-repetition fields), and keeps the verdict at inconclusive because the 0.00126 half-width missed the 0.001 floor. The objection above is a real limit, and FINDINGS.md and the site state it.
