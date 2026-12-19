#!/usr/bin/env python3
"""Run only the original270 successor under its unchanged original supervision."""
import argparse
import fcntl
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback
import types

SUPERVISOR = "36e3432deac48085ba0586c85547cee8432d1533c5915238db2439b43dbca523"
SOURCE_CHECK = "bcb8f2c50d3294bb019d9de9c7038187e1aa2ffab4118977a4cd3f7ec3b73274"
BUILD = "54803e9359ef508c343e77841e0c671f0a7f0b7e08306749add730cad8cb9f8e"
NATIVE = "b689e489a4c3aae20161effccabfa24cea4a04051c8ef4806aba22d37489b057"

def sha(raw):
    return hashlib.sha256(raw).hexdigest()

def need(ok, message):
    if not ok:
        raise ValueError("original270 supervised successor: " + message)

def dump(path, value):
    with path.open("x") as stream:
        stream.write(json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n")

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--prepared", type=Path, required=True)
    ap.add_argument("--repository", type=Path, required=True)
    ap.add_argument("--build-directory", type=Path, required=True)
    ap.add_argument("--torch-python", type=Path, required=True)
    ap.add_argument("--oracle-lock", type=Path, required=True)
    ap.add_argument("--output", type=Path, required=True)
    args = ap.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "original isolated -I -S -B coordinator")
    prepared = args.prepared.resolve(strict=True)
    repository = args.repository.resolve(strict=True)
    build = args.build_directory.resolve(strict=True)
    gate_raw = (prepared / "source-check.json").read_bytes()
    gate = json.loads(gate_raw)
    need(sha(gate_raw) == SOURCE_CHECK
         and gate["status"] == "PASS_COMPLETE_SOURCE_AND_WHOLE_READER_INVERSE_ONLY"
         and gate["native_executed"] is False and gate["Torch_executed"] is False,
         "completed exact source gate")
    need(sha((build / "build.json").read_bytes()) == BUILD
         and sha((build / "heptatorch").read_bytes()) == NATIVE,
         "same actual b689 image and original build")
    supervisor_path = repository / "tests/current_runtime_process.py"
    raw = supervisor_path.read_bytes()
    need(sha(raw) == SUPERVISOR, "complete original supervisor")
    supervisor = types.ModuleType("original270_unchanged_process_supervisor")
    supervisor.__file__ = str(supervisor_path)
    exec(compile(raw, str(supervisor_path), "exec", dont_inherit=True, optimize=0), supervisor.__dict__)
    output = args.output.absolute()
    need(output.resolve() == output and not output.exists(), "fresh execution output")
    output.mkdir(parents=True)
    execution = output / "execution"
    execution.mkdir()
    command = [str(args.torch_python.absolute()), "-B", str(prepared / "package/run.py"),
               "--repository", str(repository), "--build-directory", str(build),
               "--expected-build-sha256", BUILD, "--output", str(output / "native")]
    result = dict(schema="heptatorch.original270.supervised-header-successor.v1",
                  status="RUNNING", argv=command, timeout_seconds=900,
                  original_oracle_lock=str(args.oracle_lock.absolute()),
                  source_gate_sha256=SOURCE_CHECK, supervisor_sha256=SUPERVISOR,
                  build_sha256=BUILD, native_sha256=NATIVE,
                  source_package_commit="c7f51f6a987c9bf54d3eb9f950d906b2021efc53",
                  original_expected_and_population_unchanged=True,
                  full_pytorch_rewrite_complete=False)
    try:
        with args.oracle_lock.open("r+b") as lock:
            before = time.monotonic()
            print(json.dumps(dict(state="waiting-for-original-oracle-lock", lock=str(args.oracle_lock))), flush=True)
            fcntl.flock(lock.fileno(), fcntl.LOCK_EX)
            result["oracle_lock_wait_seconds"] = time.monotonic() - before
            result["receipt"] = supervisor.execute(command, execution, 900, cwd=repository, mirror_stderr=False)
        receipt = result["receipt"]
        dump(execution / "process.json", receipt)
        need(receipt.get("started") is True and receipt.get("exit_code") == 0
             and receipt.get("stdout_EOF") is True and receipt.get("stderr_EOF") is True
             and receipt.get("stderr_bytes") == 0 and not receipt.get("timed_out")
             and not receipt.get("forced_cleanup") and not receipt.get("cleanup_errors")
             and not receipt.get("running_descendants_after_cleanup") and not receipt.get("execution_error"),
             "complete original 900-second child and exact process cleanup")
        raw = (output / "native/explicit-header-binding.json").read_bytes()
        observed = json.loads(raw)
        need(observed["status"] == "PASS_ACTUAL270_AND_ORIGINAL_STRICT_READER"
             and observed["original_strict_result"]["cases"] == 270
             and observed["original_strict_result"]["frames"] == 284
             and observed["original_strict_result"]["native_sessions"] == 270
             and observed["original_strict_result"]["refusal_pairs"] == 14
             and observed["original_strict_result"]["oracle_provenance_checks"] == 11
             and observed["original_strict_result"]["actual_Torch_reference"] is True,
             "all original270 and its unchanged complete strict reader")
        result["binding_sha256"] = sha(raw)
        result["strict_result"] = observed["original_strict_result"]
        result["status"] = "PASS_ACTUAL_ORIGINAL270_AND_COMPLETE_STRICT_REPLAY"
    except BaseException:
        result.update(status="FAIL", error=traceback.format_exc())
    finally:
        dump(output / "report.json", result)
        print(json.dumps({key:result.get(key) for key in ("status", "strict_result", "error")}), flush=True)
    return 0 if result["status"] == "PASS_ACTUAL_ORIGINAL270_AND_COMPLETE_STRICT_REPLAY" else 1

if __name__ == "__main__":
    raise SystemExit(main())
