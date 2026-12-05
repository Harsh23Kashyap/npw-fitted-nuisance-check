"""Run one expensive command and keep a gzip receipt: with_receipt.py <receipt.json.gz> -- <cmd ...>"""
import sys

import _paths  # noqa: F401
from prt import integrity

receipt_path, cmd = sys.argv[1], sys.argv[sys.argv.index("--") + 1:]
rec = integrity.run_with_receipt(cmd, receipt_path, cwd=_paths.PKG, timeout=3600)
sys.stdout.write(rec["stdout"][-4000:])
sys.stderr.write(rec["stderr"][-2000:])
print(f"receipt {receipt_path}: returncode {rec['returncode']}, {rec['seconds']} s")
sys.exit(0 if rec["returncode"] == 0 else 1)
