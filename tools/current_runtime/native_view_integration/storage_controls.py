#!/usr/bin/env python3
"""Exercise the ENOSPC preflight refusal without consuming shared disk space."""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import sys
import tempfile
from types import SimpleNamespace
from unittest.mock import patch

HERE = Path(__file__).resolve().parent


def load(name):
    spec = importlib.util.spec_from_file_location("storage_controls_" + name, HERE / (name + ".py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run():
    storage = load("storage")
    accepted, rejected = [], []
    for separate in (False, True):
        for entry in (False, True):
            native, observer = storage.requirements(separate, entry)
            storage.admit(native, observer, separate, entry)
            accepted.append({"separate": separate, "entry": entry})
            for which in ("native", "observer"):
                free_native = native - (which == "native")
                free_observer = observer - (which == "observer")
                try:
                    storage.admit(free_native, free_observer, separate, entry)
                except ValueError:
                    rejected.append({"separate": separate, "entry": entry, "short": which})
                else:
                    raise AssertionError("insufficient filesystem capacity was admitted")
    assert storage.requirements(False, True) == ((512 + 2048) << 20,) * 2
    assert storage.requirements(False, False) == ((64 + 128) << 20,) * 2
    ci = load("ci")
    started = []

    def unexpected_run(args):
        started.append(True)
        raise AssertionError("storage refusal must precede all native/oracle work")

    with tempfile.TemporaryDirectory(prefix="heptatorch-storage-control-") as directory:
        output = Path(directory) / "refused"
        argv = [str(HERE / "ci.py"), "--prepared-runtime", directory,
                "--install-report", str(Path(directory) / "unused.json"),
                "--oracle-python", str(Path(directory) / "unused-python"), "--output", str(output)]
        with patch.object(sys, "argv", argv), patch.object(ci, "run", unexpected_run), \
             patch.object(os, "statvfs", return_value=SimpleNamespace(f_bavail=1, f_frsize=4096)):
            try:
                ci.main()
            except ValueError as error:
                assert "insufficient storage headroom" in str(error)
            else:
                raise AssertionError("low-capacity entry must refuse")
        failure = json.loads((output / "failure.json").read_bytes())
        assert not started and failure["status"] == "FAIL"
        assert not failure["full_candidate_qualified"] and failure["original19_qualification_pending"]
        assert not (output / "run.json").exists() and not list((output / "logs").iterdir())
        assert not (output / "failure-reserve.bin").exists()
    return {"schema": "heptatorch.native-view-storage-controls.v1",
            "status": "PASS_STORAGE_CONTROLS_ONLY", "boundary_acceptances": accepted,
            "boundary_refusals": rejected, "entry_refused_before_execution": True,
            "reserved_failure_receipt_preserved": True, "native_execution_performed": False,
            "canonical_credit": False, "full_pytorch_rewrite_complete": False}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if sys.flags.optimize or args.output.exists():
        raise ValueError("unoptimized Python and a fresh control output are required")
    report = run()
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": report["status"], "capacity_refusals": len(report["boundary_refusals"])}))
