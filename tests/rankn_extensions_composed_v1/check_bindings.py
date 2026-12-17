#!/usr/bin/env python3
"""Validate all three composed bindings and unchanged CLI help without running HIA."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import time
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("source-admission", "binary", "build-report", "copy-parent", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--copy-parent-sha256", default="5936df74b21a29e85726f6a2dc774e98beca947a655d0da120904d985f77dd09")
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("extensions_composed_binding_checker", HERE / "adapter.py")
    adapter = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(adapter)
    adapter.need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
                 "run binding review with Python -I -S -B and assertions enabled")
    args.output.mkdir(parents=True, exist_ok=False)
    before = {str(path.relative_to(ROOT)):identity(path.read_bytes()) for path in adapter.source_paths()}
    receipts = {}
    started = time.monotonic()
    try:
        for suite in ("arg", "logical", "copy"):
            native = adapter.runner(suite, args.source_admission)
            adapter.need(native.DERIVATION["changed_function_definitions"] == []
                         and native.DERIVATION["complete_original_inverse"],
                         "all original runner predicates retain the complete byte inverse")
            if suite == "copy":
                bound = native.binder.bind(args.build_report, args.binary, native.binder.SOURCE_SHA256,
                                           args.copy_parent, args.copy_parent_sha256)
                adapter.need(bound["complete_original_copy_inverse"]
                             and bound["source_admission"]["original2462_copy_admission"]["functions"] == 2462,
                             "original complete copy reconstruction and logical inverse executed")
            else:
                bound = native.binder.bind(args.build_report, args.binary, native.binder.SOURCE_SHA256)
                adapter.need(bound["original_binding_derivation"]["complete_original_inverse"]
                             and set(bound["retained_dependency_projection"]) == {"rankn_descriptor_valid"}
                             and bound["original_dependency_lock_unchanged"],
                             "exact original reduction checks and one fully inverted retained dependency")
            adapter.need(bound["functions"] == 2506 and bound["objects"] == 45
                         and bound["source_sha256"] == native.binder.SOURCE_SHA256
                         and bound["native_sha256"] == "cbb95a8f4bf109bcaf8c361e8f4c206730ef0847500a2df29bc4f7e78f1a44d1",
                         "the same complete2506 source and actual45-unit ELF for every binding")
            target = args.output / (suite + "-binding.json")
            target.write_text(json.dumps(bound, indent=2, sort_keys=True) + "\n")
            command = [sys.executable, "-I", "-S", "-B", str(HERE / "run.py"), "--suite", suite, "--help"]
            process = subprocess.run(command, cwd=ROOT, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE,
                                     stderr=subprocess.PIPE, check=False, timeout=60)
            (args.output / (suite + "-help.stdout")).write_bytes(process.stdout)
            (args.output / (suite + "-help.stderr")).write_bytes(process.stderr)
            adapter.need(process.returncode == 0 and process.stderr == b""
                         and b"--binary" in process.stdout and b"--build-report" in process.stdout
                         and b"--reference" in process.stdout and b"--output" in process.stdout,
                         "complete original CLI help remains callable without executing the native gate")
            receipts[suite] = dict(binding=dict(path=str(target.resolve()), **identity(target.read_bytes())),
                runner_derivation=native.DERIVATION,
                help=dict(argv=command, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True,
                          stdout=identity(process.stdout), stderr=identity(process.stderr)),
                source_sha256=bound["source_sha256"], native_sha256=bound["native_sha256"],
                original_dependency_locks_unchanged=True, native_executed=False)
            print(json.dumps(dict(suite=suite, status="PASS_COMPLETE_BINDING_AND_HELP")), flush=True)
        adapter.need(before == {str(path.relative_to(ROOT)):identity(path.read_bytes()) for path in adapter.source_paths()},
                     "every original and new producer remains unchanged through all binding checks")
        report = dict(schema="heptatorch.rankn-extensions-composed.binding-check.v1",
            status="PASS_ALL_THREE_COMPLETE_BINDINGS_AND_ORIGINAL_HELP", suites=receipts, source_files=before,
            original_runner_functions_unchanged=True, original_dependency_locks_unchanged=True,
            original_files_modified=False, mathematical_kernel_edits=False,
            numerical_gate_executed=False, native_executed=False, torch_executed=False,
            qualification_transferred=False, elapsed_seconds=time.monotonic()-started,
            full_pytorch_rewrite_complete=False)
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps(dict(status=report["status"], suites=len(receipts), native_executed=False)), flush=True)
    except BaseException:
        (args.output / "failure.json").write_text(json.dumps(dict(
            schema="heptatorch.rankn-extensions-composed.binding-check.failure.v1",
            completed_suites=receipts, traceback=traceback.format_exc(), native_executed=False,
            torch_executed=False, elapsed_seconds=time.monotonic()-started), indent=2, sort_keys=True) + "\n")
        raise


if __name__ == "__main__":
    main()
