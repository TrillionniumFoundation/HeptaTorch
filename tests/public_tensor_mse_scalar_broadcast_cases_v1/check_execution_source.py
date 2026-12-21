#!/usr/bin/env python3
"""Run the real Root19 and scalar61 SOURCE loaders without an Owner or Torch."""
import argparse
import hashlib
import json
import os
import sys
import traceback
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
COMMON_PATH = "tests/public_tensor_training_f64_mse_reductions_v1/installation_common.py"
COMMON_SHA256 = "42ebaa636859069bc93ecabded86488273bcca2fc864e5c88e82445582f65fc1"

def need(value, message):
    if not value:
        raise ValueError(message)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--root19-execution-sha256", required=True)
    parser.add_argument("--scalar61-execution-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output = Path(args.output).absolute()
    need(not output.exists(), "new complete SOURCE report directory")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.actual-execution-source-loaders.v1", status="ENTERED",
        actual_CPython=True, actual_native=False, actual_Torch=False,
        Owner_constructed=False, numeric_qualification=False,
        complete_contexts=[], complete_failures=[])
    primary = None
    try:
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
             and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
             and __debug__ and not sys.flags.optimize, "actual isolated CPython3.12 -I -S -B")
        need("torch" not in sys.modules and "heptatorch" not in sys.modules,
             "SOURCE-only interpreter has no imported numerical backend")
        common_path = ROOT / COMMON_PATH
        raw = common_path.read_bytes()
        need(hashlib.sha256(raw).hexdigest() == COMMON_SHA256,
             "complete current installation helper")
        C = types.ModuleType("execution_source_actual_installation_common")
        C.__file__ = str(common_path)
        exec(compile(raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)
        public, outer_inputs = C.sources(args.contract_sha256)
        report["public_installation_contract"] = public
        populations = (
            ("root19", "tools/public_tensor_training_f64_mse_reductions_v1/reductions19-execution.json",
             args.root19_execution_sha256, 19, 38),
            ("scalar61", "tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json",
             args.scalar61_execution_sha256, 61, 122),
        )
        for population, relative, expected_sha, cases, comparisons in populations:
            path = C.relative(ROOT, relative)
            eraw = outer_inputs.read(path)
            need(C.identity(eraw)["sha256"] == expected_sha,
                 "exact complete " + population + " execution declaration")
            execution = C.decode(eraw)
            need(execution["counts"]["reference_cases"] == cases
                 and execution["counts"]["native_per_cold"] == cases
                 and execution["counts"]["comparisons"] == comparisons,
                 "complete unchanged population count")
            pin = execution["production_files"]["worker"]
            for reference_source_branch in (False, True):
                label = population + ("_reference_source" if reference_source_branch else "_native_source")
                worker = outer_inputs.module(C.relative(ROOT, pin["path"]), pin,
                                              "actual_source_loader_" + label)
                actual_public, actual_inputs, actual_execution = worker.source_inputs(
                    args.contract_sha256, reference_source_branch, expected_sha)
                need(actual_public == public and actual_execution == execution,
                     "real worker SOURCE loader returned the complete exact declarations")
                need("torch" not in sys.modules and "heptatorch" not in sys.modules,
                     "SOURCE loader did not import a numerical backend")
                complete_recheck = actual_inputs.recheck()
                report["complete_contexts"].append(dict(
                    population=population, reference_source_branch=reference_source_branch,
                    worker=pin, complete_execution=actual_execution,
                    complete_input_recheck=complete_recheck,
                    actual_native=False, actual_Torch=False, numeric_qualification=False))
        report["complete_outer_input_recheck"] = outer_inputs.recheck()
        need(len(report["complete_contexts"]) == 4, "all four real SOURCE loader branches")
        report["status"] = "PASS_ACTUAL_CPYTHON_EXECUTION_SOURCE_LOADERS_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_ACTUAL_EXECUTION_SOURCE_LOADER"
        report["complete_failures"].append(dict(type=type(error).__name__,
            message=str(error), traceback=traceback.format_exc()))
    finally:
        report["complete_context_count"] = len(report["complete_contexts"])
        data = (json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
        path = output / "report.json"
        with path.open("xb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        need(path.read_bytes() == data, "complete SOURCE report readback")
        print(json.dumps(dict(status=report["status"],
            contexts=report["complete_context_count"], report_bytes=len(data),
            report_sha256=hashlib.sha256(data).hexdigest(), actual_native=False,
            actual_Torch=False, numeric_qualification=False), sort_keys=True), flush=True)
    if primary is not None:
        raise primary

if __name__ == "__main__":
    main()
