import importlib.util
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "scripts"))
spec = importlib.util.spec_from_file_location("run_extension", os.path.join(PKG, "scripts", "run_extension.py"))
run_extension = importlib.util.module_from_spec(spec)
spec.loader.exec_module(run_extension)
from prt import integrity  # noqa: E402


def make_pkg(tmp_path):
    for rel in ("PROTOCOL.md", run_extension.SELF, run_extension.CONFIG):
        path = tmp_path / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(f"content of {rel}\n")
    return tmp_path


def test_refuses_without_seal(tmp_path):
    pkg = make_pkg(tmp_path)
    assert any("no seal" in p for p in run_extension.preflight(str(pkg), str(pkg / "results/extension/run-1")))


def test_refuses_when_a_sealed_file_changed(tmp_path):
    pkg = make_pkg(tmp_path)
    integrity.seal(str(pkg), ["PROTOCOL.md", run_extension.SELF, run_extension.CONFIG])
    (pkg / "PROTOCOL.md").write_text("edited after the seal\n")
    assert any("changed: PROTOCOL.md" in p for p in run_extension.preflight(str(pkg), str(pkg / "results/extension/run-1")))


def test_refuses_to_overwrite_a_run(tmp_path):
    pkg = make_pkg(tmp_path)
    integrity.seal(str(pkg), ["PROTOCOL.md", run_extension.SELF, run_extension.CONFIG])
    (pkg / "results/extension/run-1").mkdir(parents=True)
    assert any("never overwritten" in p for p in run_extension.preflight(str(pkg), str(pkg / "results/extension/run-1")))


def test_passes_with_intact_seal(tmp_path):
    pkg = make_pkg(tmp_path)
    integrity.seal(str(pkg), ["PROTOCOL.md", run_extension.SELF, run_extension.CONFIG])
    assert run_extension.preflight(str(pkg), str(pkg / "results/extension/run-1")) == []
    assert json.load(open(pkg / "results/freeze.json"))["files"]
