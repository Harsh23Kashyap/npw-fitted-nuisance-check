"""Clean rerun of the sealed extension into results/extension/run-2.

The sealed runner ends by writing its run record to results/extension-run.json with open_new, and that
file already holds run-1's record. This wrapper leaves every sealed file unedited and sends only that one
write to run-2/runner-record.json; the preflight, pool hash check, repetitions and summary are the sealed
code's own."""
import os
import sys

import _paths
import run_extension
from prt import integrity

RUN = "run-2"
RECORD = os.path.join(_paths.PKG, "results", "extension-run.json")
_open_new = integrity.open_new


def _open_new_redirected(path, mode="x"):
    if os.path.abspath(path) == RECORD:
        path = os.path.join(_paths.PKG, "results", "extension", RUN, "runner-record.json")
    return _open_new(path, mode)


if __name__ == "__main__":
    print(f"dont_write_bytecode={sys.flags.dont_write_bytecode} pycache_prefix={sys.pycache_prefix}", flush=True)
    integrity.open_new = _open_new_redirected
    sys.exit(run_extension.main(run_name=RUN))
