# Baseline fidelity

Reported, Ours and Tolerance were written on 2026-12-02 (file saved 00:48:41), after the released-output replay and the pool build and before the development-slice baseline ran (its output folder was created at 00:48:49). Two checks ran before this file was written and are recorded as preflight, not as tolerance tests: the dataset summary comparison (about 00:42) and the released-output replay (00:43).

## Reported

Source: Figure 2 of arXiv 2511.05805v2 (synthetic data, n = 200 rows per repetition, 100 repetitions), with exact values recomputed from the authors' released per-repetition outputs (github.com/MLD3/NPW at a398bede, `checkpoints/eval/Simulation/...`; summary in `results/baseline/released-replay.json`, evidence label `released-output replay`).

- Figure 2(A), ATE 0.2, 62 models by 100 repetitions, mean absolute error of the AUROC estimate: Standard 0.0411, Naive 0.0382, NPW v = 0.01 0.0263, NPW v = 0.5 0.0314, NPW v = 1.0 0.0361. By true-AUROC band, Standard falls from 0.0458 (0.50 to 0.55) to 0.0299 (0.85 and above). Naive rises from 0.0350 to 0.0459. NPW v = 0.01 falls from 0.0308 to 0.0183.
- Figure 2(B), mean C-index at ATE 0.2: Standard 0.8913, Naive 0.9086, NPW 0.9315, 0.9205 and 0.9108 for v = 0.01, 0.5 and 1.0. Across all 7 ATEs, NPW v = 0.01 is above Standard (0.9273 to 0.9320 against 0.8860 to 0.8913) and above Naive (0.8929 to 0.9214).
- These replayed values agree with the values read off the plotted figure during reading (for example Standard C-index about 0.886 to 0.891, NPW v = 0.01 about 0.927 to 0.932).

## Ours

- Same: data generator and draw order (summary values match exactly, see FEASIBILITY.md), n = 200, the released per-repetition sampling order (reseed with the repetition index, sample rows, then tau noise, then omega noise), the Standard, Naive and NPW estimators, and the MAE and C-index definitions.
- Different: one reduced model pool for every arm, trained with 5 search draws by 3 folds instead of 100 by 5, on our own seeded training streams. It has 60 models with true AUROC 0.502 to 0.862 (released: 62 models at ATE 0.2). Per-repetition estimates therefore cannot match the released ones.
- Development slice: repetitions 1000 to 1029 (30), ATE 0.2 only, disjoint from the released repetitions (0 to 99) and from the evaluation cohort (from 2000).
- Software: scikit-learn 1.5.0 and xgboost 2.0.3 as the paper lists, on Python 3.11.15 rather than 3.11.5.

## Tolerance

Stated before the development slice ran. The baseline passes if all of these hold on the 30 development repetitions:

1. Ordering of mean MAE: NPW v = 0.01 below NPW v = 0.5 below NPW v = 1.0, and NPW v = 0.01 below Standard, with the paired 95% bootstrap interval of (NPW v = 0.01 minus Standard) below zero.
2. Magnitude: Standard mean MAE within 0.035 to 0.047, and NPW v = 0.01 mean MAE within 0.021 to 0.032. The relative reduction of NPW v = 0.01 against Standard falls within 20% to 50% (released: 36%).
3. Ranking: mean C-index ordered NPW v = 0.01 above Naive above Standard. Absolute C-index values are not compared, because they depend on how closely the pool's AUROCs are spaced.

Naive against Standard on MAE is reported but not tested. The released gap is 0.0029 and the curves cross, which 30 repetitions cannot resolve.

## Verdict

Within tolerance on all three criteria (`actual local execution`, 30 development repetitions, 60 models, `results/baseline/dev-slice/summary.json`, receipt `results/receipts/dev_slice.json.gz`, 2.4 s of evaluation).

1. Mean MAE: NPW v = 0.01 0.0254, v = 0.5 0.0305, v = 1.0 0.0353, Standard 0.0398. Paired NPW v = 0.01 minus Standard: mean -0.0145, 95% bootstrap interval -0.0165 to -0.0122.
2. Standard 0.0398 is inside 0.035 to 0.047, and NPW v = 0.01 0.0254 is inside 0.021 to 0.032. The relative reduction is 36.3% (released 36%).
3. Mean C-index: NPW v = 0.01 0.9283, Naive 0.9042, Standard 0.8850, the reported order.

Reported, not tested: Naive mean MAE 0.0378 against Standard 0.0398 (released 0.0382 against 0.0411).

Limits of this verdict: one reduced pool, one ATE (0.2) and 30 repetitions. It shows that our pipeline reproduces the reported ordering and size of the effect. It does not show that our pool matches the released pool model for model.
