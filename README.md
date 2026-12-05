# NPW with fitted nuisance estimates: a check in a published synthetic setting

This package reproduces the synthetic experiment of Chen, Sjoding and Wiens, "Measuring Model Performance in the Presence of an Intervention" (AAAI 2026, arXiv 2511.05805v2, code github.com/MLD3/NPW at a398bede), runs one sealed extension, and shows the result on a static website. Written 2026-12-02.

## Question

In the paper's synthetic setting at ATE 0.2 and n = 200, does NPW lose accuracy when its nuisance estimates come from a cross-fitted logistic T-learner instead of the paper's independent Gaussian noise, with the size of the error held equal?

## Finding

- On 150 sealed repetitions (2000 to 2149, 60 models each), D = MAE(NPW fitted) minus MAE(NPW matched) was 0.00620, 95% bootstrap interval 0.00495 to 0.00746. D was positive in 121 of 150 repetitions and negative in 29.
- Verdict: inconclusive. The protocol's precision floor was a 95% half-width of 0.001 and the run gave 0.00126, because the per-repetition SD was 0.00796 against the 0.00506 used to size the cohort. The sealed decision rule ignores the floor and returns "supported". Both are reported, with the verdict as the headline.
- Control: NPW matched runs the same estimator on the same rows with the true omega and tau plus independent Gaussian noise whose SD equals the fitted estimates' RMSE. Mean MAE over 60 models by 150 repetitions: Standard 0.0404, Naive 0.0406, NPW with the paper's noise at v = 0.01 0.0264, NPW fitted 0.0333, NPW matched 0.0271.
- Descriptive: NPW fitted still beat Standard by 0.00705 (95% interval 0.00577 to 0.00836); NPW matched beat it by 0.01325 (0.01219 to 0.01438).

## What was reproduced, extended and measured

- Reproduced: on 30 development repetitions (1000 to 1029) our reimplementation kept the paper's ordering. NPW at v = 0.01 cut Standard's MAE by 36.3% (0.0398 to 0.0254). The authors' released outputs at ATE 0.2 (62 models by 100 repetitions) give 0.0411 and 0.0263, a 36% reduction.
- Extended: fitted nuisance estimates against matched noise, under a protocol sealed before the run (PROTOCOL.md, results/freeze.json, 15 files).
- Measured: the primary difference and its sign counts, two contrasts against Standard, and a mechanism check: Spearman rho 0.825 (95% interval 0.768 to 0.866) between the omega calibration slope minus 1 and the omega term's error slope.
- Checked: a separately written validator recomputed the primary result from the saved per-repetition records and rejected 10 of 10 planted corruptions. A clean rerun of the sealed code matched 65 summary fields and 5,550 per-repetition fields with a largest absolute difference of 0.0.

## What the website does

website/ is a static Vite site. It states the question, the paper's released result, our finding with its denominator, the verdict and the control arms. A bench lets a reader pick any of the 150 repetitions, step to the previous or next one, compare two repetitions and export the comparison as JSON. One chart shows the 150 paired differences with their mean, 95% interval and the 0.002 margin. Claim sentences are copied verbatim from claims.json with their ids and evidence labels.

## Run it

Layout: this folder sits two levels below a root that holds `toolkit/` (the `prt` checks) and a shared `cache/` (the model pool). Commands run from this folder.

Environment (uv, Python 3.11; macOS also needs libomp):

```
cd environment && UV_PROJECT_ENVIRONMENT=.venv uv sync --python python3.11 --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
PYTHONPATH=../../toolkit python3 -B -m prt check-seal .
```

Model pool, about 1.5 minutes on 14 cores. It writes to `../../cache/datasets/npw-a398bed-reduced-pool/` and refuses to overwrite; its sha256 must equal `pool_sha256` in results/pool.json or the sealed runner will not start:

```
environment/.venv/bin/python scripts/build_pool.py
```

Validator on the saved outputs, without writing a record:

```
environment/.venv/bin/python validate/validate_extension.py --dry-run
```

Rerun: results/ is write-once and run-2 already exists. To repeat the clean rerun, start from a copy without results/extension/run-2 and results/rerun.json, then run `environment/.venv/bin/python -B scripts/rerun_extension.py` and `environment/.venv/bin/python validate/compare_rerun.py`.

Website:

```
cd website
npm ci
npm run build
npm run check
npm run preview
```

`npm run build` projects data.json from results/ and builds dist/; `npm run check` compares data.json back to the results files; `npm run preview` serves dist/ on 127.0.0.1. Export check: `python3 website/tools/check_export.py qa/exports/npw-repetitions-2025-vs-2049.json`.

## Evidence labels

- `released-output replay`: numbers recomputed from the authors' released per-repetition files.
- `actual local execution`: our code ran here and wrote the cited file.
- `locally frozen`: the protocol, code and lockfile sealed before the extension ran.
- `separately implemented local validation`: recomputed by validate/validate_extension.py, which imports no producer code.
- `clean rerun`: the sealed code ran again, unedited, in the same environment, so it does not count as a fresh reproduction.
- `locally QA checked`: the site passed 42 of 42 local QA checks.
- `unrun`: not done; see the list in FINDINGS.md.

## Limits

- One data-generating process, one ATE (0.2), one sample size (200), one treatment share (0.5), one reduced pool of 60 XGBoost models and one logistic nuisance learner. The paper's real-data experiments use a gradient-boosted learner, which was not run.
- The 60 models in a repetition share a sample, so they are averaged inside the repetition and never counted as independent.
- The matched arm holds each parameter's mean squared error equal. It does not copy the coupling of the omega and tau errors.
- The paper was read at express depth (7 of 16 pages read, 9 skimmed). Where paper and code differ, the code was followed.

## Licenses and credits

- Our code and text: MIT License (LICENSE).
- The estimators are reimplemented from MLD3/NPW (Apache License 2.0); see THIRD_PARTY_NOTICES.md.
- Paper: arXiv 2511.05805v2, listed under CC BY 4.0. Data sources and their terms: DATA_AND_LICENSES.md.

## Assistance and affiliation

- Prepared by Harsh Kashyap with AI coding and writing assistance. Every number above comes from a results file named in CLAIMS.md.
- Not affiliated with or endorsed by the paper's authors or the University of Michigan.

## Running the scripts from this repository

The scripts import one helper module, prt.integrity (file hashes and run receipts), which is included in vendor/prt/. Run them from the repository root with PYTHONPATH=vendor, for example `PYTHONPATH=vendor python3 -B scripts/<script>.py`. Where a command above sets PYTHONPATH=../../toolkit, use PYTHONPATH=vendor instead.
