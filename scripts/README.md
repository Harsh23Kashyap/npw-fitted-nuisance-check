# scripts

Run from the package folder with `environment/.venv/bin/python`, in this order:

1. build_pool.py: trains the reduced pool once and writes it to the shared cache (refuses to overwrite).
2. replay_released.py: recomputes Figure 2 values from the authors' released per-repetition files.
3. run_baseline.py: the 30-repetition development slice.
4. run_extension.py: the sealed extension on repetitions 2000 to 2149, configured by extension_config.json.
5. rerun_extension.py: the clean rerun of the sealed runner into results/extension/run-2.

with_receipt.py wraps a long command and keeps a gzip receipt in results/receipts/. _paths.py holds the shared paths. run_extension.py, extension_config.json and _paths.py are sealed (results/freeze.json). Outputs in results/ are write-once.
