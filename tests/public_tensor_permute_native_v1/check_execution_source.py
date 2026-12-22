#!/usr/bin/env python3
"""Run both real fixed27 permute SOURCE loaders without an Owner or Torch."""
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
SCALAR_EXECUTION_PATH = "tools/public_tensor_mse_scalar_broadcast_cases_v1/execution.json"
DIAGNOSTIC_EXECUTION_PATH = "tools/public_tensor_permute_native_v1/execution.json"

def need(value, message):
    if not value:
        raise ValueError(message)

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--contract-sha256", required=True)
    parser.add_argument("--execution-sha256", required=True)
    parser.add_argument("--diagnostic-sha256", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    output = Path(args.output).absolute()
    need(output.resolve() == output and not output.exists(),
         "fresh canonical diagnostic SOURCE report directory")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.permute.fixed27.actual-source-preflight.v1",
        status="ENTERED", actual_CPython=True, actual_native=False, actual_Torch=False,
        Owner_constructed=False, numeric_qualification=False, included_in_core61=False,
        complete_contexts=[], complete_failures=[], secondary=[], rejected_execution_events=[])
    primary = None
    def no_backends():
        need(not any(name in ("torch", "heptatorch", "heptatorch_optimizer")
                     or name.startswith(("torch.", "heptatorch.")) for name in sys.modules),
             "SOURCE-only interpreter has no imported numerical backend")
    def audit(event, arguments):
        if (event in ("subprocess.Popen", "os.system", "os.fork", "os.forkpty",
                      "os.posix_spawn", "os.exec", "os.spawn", "ctypes.dlopen",
                      "socket.__new__", "socket.connect")
                or event == "import" and arguments and isinstance(arguments[0], str)
                and (arguments[0] in ("torch", "heptatorch", "heptatorch_optimizer")
                     or arguments[0].startswith(("torch.", "heptatorch.")))):
            report["rejected_execution_events"].append(event)
            raise ValueError("diagnostic SOURCE preflight forbids execution: " + event)
    try:
        need(sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
             and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
             and __debug__ and not sys.flags.optimize, "actual isolated CPython3.12 -I -S -B")
        no_backends()
        sys.addaudithook(audit)
        common_path = ROOT / COMMON_PATH
        raw = common_path.read_bytes()
        need(hashlib.sha256(raw).hexdigest() == COMMON_SHA256,
             "complete current installation helper")
        C = types.ModuleType("permute27_source_actual_installation_common")
        C.__file__ = str(common_path)
        exec(compile(raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)
        public, outer_inputs = C.sources(args.contract_sha256)
        report["complete_public_installation_contract"] = public
        eraw = outer_inputs.read(C.relative(ROOT, SCALAR_EXECUTION_PATH))
        draw = outer_inputs.read(C.relative(ROOT, DIAGNOSTIC_EXECUTION_PATH))
        need(C.identity(eraw)["sha256"] == args.execution_sha256
             and C.identity(draw)["sha256"] == args.diagnostic_sha256,
             "both exact whole SOURCE declarations before loading a worker")
        execution, diagnostic = C.decode(eraw), C.decode(draw)
        report["complete_parent_scalar_execution"] = execution
        report["complete_diagnostic_declaration"] = diagnostic
        need(diagnostic["parent_scalar_execution"]["path"] == SCALAR_EXECUTION_PATH
             and diagnostic["parent_scalar_execution"]["sha256"] == args.execution_sha256
             and diagnostic["public_installation_contract"] == execution["public_installation_contract"]
             and diagnostic["public_installation_contract"]["sha256"] == args.contract_sha256
             and diagnostic["counts"] == dict(reference_cases=27,native_per_cold=27,comparisons=54,processes=3,
                 permute_calls_per_cold=30,as_strided_calls_per_cold=4,clone_calls_per_cold=1,
                 backward_calls_per_cold=19,retain_calls_per_cold=24,mutations_per_cold=1,
                 expected_refusals_per_cold=5)
             and diagnostic["included_in_core61"] is False and diagnostic["numeric_qualified"] is False,
             "complete separate fixed27 permute diagnostic declaration")
        pin = diagnostic["production_files"]["worker"]
        need(pin["path"] == "tests/public_tensor_permute_native_v1/permute_worker.py"
             and pin != execution["production_files"]["worker"]
             and execution["production_files"]["worker"]["path"]
                 == "tests/public_tensor_mse_scalar_broadcast_cases_v1/scalar_worker.py",
             "select the new diagnostic worker, never the original E.worker")
        for role in ("worker", "supervisor"):
            role_pin = diagnostic["production_files"][role]
            body = outer_inputs.read(C.relative(ROOT, role_pin["path"]), role_pin)
            need(hashlib.sha1(b"blob "+str(len(body)).encode("ascii")+b"\0"+body).hexdigest()
                 == role_pin["blob_sha"], "complete diagnostic source identity " + role)
            compile(body, str(C.relative(ROOT, role_pin["path"])), "exec", dont_inherit=True, optimize=0)
        for reference_source_branch in (False, True):
            label = "reference_source" if reference_source_branch else "native_source"
            row = dict(branch=label, reference_source_branch=reference_source_branch,
                       worker=pin, phase="BEFORE_REAL_SOURCE_INPUTS")
            report["complete_contexts"].append(row)
            worker = outer_inputs.module(C.relative(ROOT, pin["path"]), pin,
                                          "actual_permute27_source_" + label)
            actual_public, actual_inputs, actual_execution = worker.source_inputs(
                args.contract_sha256, reference_source_branch, args.execution_sha256)
            row.update(phase="BEFORE_REAL_DIAGNOSTIC_INPUTS",
                       complete_public_return=actual_public,
                       complete_execution_return=actual_execution)
            need(actual_public == public and actual_execution == execution,
                 "actual diagnostic worker returned the entire original current declarations")
            actual_diagnostic = worker.diagnostic_inputs(
                actual_public, actual_inputs, actual_execution, args.diagnostic_sha256)
            row["complete_diagnostic_return"] = actual_diagnostic
            need(actual_diagnostic == diagnostic
                 and actual_diagnostic["production_files"]["worker"] == pin
                 and Path(worker.__file__).resolve().relative_to(ROOT).as_posix() == pin["path"],
                 "actual diagnostic loader and module use the diagnostic body pin")
            no_backends()
            need(not report["rejected_execution_events"], "no forbidden process or backend attempts")
            row["complete_input_recheck"] = actual_inputs.recheck()
            row.update(phase="COMPLETE_REAL_SOURCE_LOADERS_ONLY",
                       actual_native=False, actual_Torch=False, numeric_qualification=False)
        report["complete_outer_input_recheck"] = outer_inputs.recheck()
        need(len(report["complete_contexts"]) == 2
             and all(row["phase"] == "COMPLETE_REAL_SOURCE_LOADERS_ONLY"
                     for row in report["complete_contexts"]),
             "both real diagnostic SOURCE loader branches completed")
        report["status"] = "PASS_ACTUAL_CPYTHON_PERMUTE27_SOURCE_LOADERS_ONLY"
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_ACTUAL_DIAGNOSTIC_SOURCE_LOADER"
        report["complete_failures"].append(dict(type_module=type(error).__module__,
            type_name=type(error).__qualname__, message=str(error), repr=repr(error),
            notes=list(getattr(error, "__notes__", [])), complete_traceback=traceback.format_exc()))
    finally:
        report["complete_context_count"] = len(report["complete_contexts"])
        try:
            data = (json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False) + "\n").encode("utf-8")
            path = output / "report.json"
            with path.open("xb") as stream:
                need(stream.write(data) == len(data), "complete diagnostic SOURCE report write")
                stream.flush()
                os.fsync(stream.fileno())
            need(path.read_bytes() == data, "complete diagnostic SOURCE report readback")
        except BaseException as persistence:
            if primary is not None:
                primary.add_note("diagnostic SOURCE report persistence also failed: "
                                 + repr(persistence))
                raise primary.with_traceback(primary.__traceback__)
            raise
        print(json.dumps(dict(status=report["status"],
            contexts=report["complete_context_count"], report_bytes=len(data),
            report_sha256=hashlib.sha256(data).hexdigest(), actual_native=False,
            actual_Torch=False, numeric_qualification=False), sort_keys=True), flush=True)
    if primary is not None:
        raise primary.with_traceback(primary.__traceback__)

if __name__ == "__main__":
    main()
