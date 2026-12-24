#!/usr/bin/env python3
"""Run the complete frontend and fixed protocol fixtures. This does not execute HIA."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

COMMON = {"path":"continuation/public_tensor_truth_value_v1/common.py","blob_sha":"f90eac5292c19f5be6318f1fb29ec9d5893877a3","bytes":9157,"sha256":"0eef6631d4ca36c9504bf3ef4a1b2c5b8db229288b8caf7e459fc305a4328670"}


def bootstrap():
    root = Path(__file__).resolve(strict=True).parents[2]
    # This program lives at repository/continuation/public_tensor_truth_value_v1/.
    path = root / COMMON["path"]
    raw = path.read_bytes()
    got = {"blob_sha": hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
           "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
    if got != {k: COMMON[k] for k in got}:
        raise ValueError("fixed complete common program")
    module = types.ModuleType("truth_common")
    module.__file__ = str(path)
    if "truth_common" in sys.modules:
        raise ValueError("fresh common module")
    sys.modules["truth_common"] = module
    exec(compile(raw, str(path), "exec", dont_inherit=True, optimize=0), module.__dict__)
    module.physical(path, COMMON)
    return module


def run(C, root, inputs, own_input, output):
    report = {"schema": "heptatorch.tensor-truth-value.source-report.v1",
              "status": "RUNNING", "native_execution_performed": False,
              "protocol_fixture_only": True, "full_PyTorch_qualification": False,
              "input": own_input, "primary": None, "retention": []}
    package_state = None
    try:
        suite = C.load_module("truth_suite", root / inputs["programs"]["suite"]["path"],
                              inputs["programs"]["suite"])
        package, name, old_path = C.load_package(root, inputs)
        package_state = (name, old_path)
        result = suite.source_cases(root, inputs, package)
        C.need(result["cases_passed"] == 79 and result["truth_operations_passed"] == 395
               and result["original_mismatches_reproduced"] == 24
               and len(result["negative_protocol_controls"]) == 4,
               "complete actual CPython source population")
        report.update(result)
        report["status"] = "PASS_ACTUAL_TENSOR_TRUTH_FRONTEND_SOURCE_ONLY"
    except BaseException as exc:
        report["status"] = "FAIL_TENSOR_TRUTH_FRONTEND_SOURCE_PRESERVED"
        report["primary"] = {**C.error(exc), "traceback": traceback.format_exc()}
    finally:
        if package_state is not None:
            try:
                C.unload_package(*package_state)
                report["complete_package_namespace_cleanup"] = True
            except BaseException as exc:
                report["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
        sys.modules.pop("truth_suite", None)
        try:
            C.stable()
            report["all_inputs_after"] = list(C.WATCH.values())
        except BaseException as exc:
            report["retention"].append({**C.error(exc), "traceback": traceback.format_exc()})
    if report["retention"]:
        report["status"] = "FAIL_TENSOR_TRUTH_FRONTEND_SOURCE_PRESERVED"
    report["actual_python"] = {"implementation": sys.implementation.name, "version": sys.version,
                               "executable": str(Path(sys.executable).resolve(strict=True)),
                               "isolated": sys.flags.isolated, "no_site": sys.flags.no_site,
                               "dont_write_bytecode": sys.dont_write_bytecode}
    report["public_job"] = {k: os.environ.get(k) for k in
                           ("GITHUB_REPOSITORY", "GITHUB_SHA", "GITHUB_RUN_ID", "GITHUB_RUN_ATTEMPT")}
    report_pin = C.put(output / "report.json", report)
    return report, report_pin


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for key in ("repository", "input", "input-sha256", "output"):
        parser.add_argument("--" + key, required=True)
    args = parser.parse_args()
    C = bootstrap()
    root = Path(args.repository)
    output = C.output_directory(root, args.output)
    try:
        root, inputs, own = C.load_inputs(root, args.input, args.input_sha256)
        C.need(inputs["programs"]["source"]["path"] == str(Path(__file__).relative_to(root)),
               "actual fixed source entrypoint")
        report, result = run(C, root, inputs, own, output)
    except BaseException as exc:
        report = {"schema": "heptatorch.tensor-truth-value.source-report.v1",
                  "status": "FAIL_TENSOR_TRUTH_SOURCE_INPUT_PRESERVED",
                  "primary": {**C.error(exc), "traceback": traceback.format_exc()},
                  "native_execution_performed": False, "full_PyTorch_qualification": False}
        result = C.put(output / "report.json", report)
    print(json.dumps({"status": report["status"], "complete_report": result,
                      "native_execution_performed": False}, sort_keys=True, allow_nan=False))
    return 0 if report["status"] == "PASS_ACTUAL_TENSOR_TRUTH_FRONTEND_SOURCE_ONLY" else 1


if __name__ == "__main__":
    raise SystemExit(main())
