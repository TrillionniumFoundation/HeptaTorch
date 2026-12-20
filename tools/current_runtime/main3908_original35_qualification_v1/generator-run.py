#!/usr/bin/env python3
"""Explicit source, nine-process preparation, original131 run and full-readback phases."""
import argparse
import ast
import hashlib
import inspect
import json
from pathlib import Path
import struct
import sys
import traceback
import types

HERE = Path(__file__).resolve().parents[1] / "main3908_generator131_v1"
SELF = Path(__file__).resolve(strict=True)
COMMON_SHA = "dc3f3a1feb3af1184631e8fa329ff9a91bc894b86f24ac23a3ab2718def08bdf"
_raw = (HERE / "common.py").read_bytes()
if hashlib.sha256(_raw).hexdigest() != COMMON_SHA:
    raise ValueError("complete Generator131 controller common")
C = types.ModuleType("generator3908_controller_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_raw, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def load(relative, spec, inputs, name):
    return C.local_module(relative, spec["package_inputs"][relative], inputs, name)


def source_phase(args, spec, inputs, source):
    denied = {"subprocess.Popen", "os.system", "os.posix_spawn", "os.posix_spawnp",
              "os.fork", "os.forkpty", "socket.connect", "socket.bind", "ctypes.dlopen"}
    attempts = []

    def no_native(event, unused):
        if event in denied:
            attempts.append(event)
            raise RuntimeError("source-only phase cannot start native/network/FFI: " + event)
    sys.addaudithook(no_native)
    output = args.output / "source"
    proof = source.restore(args.repository, output, spec, inputs)
    package = output / "qualifier"
    compiled = {}
    for name in spec["Python_files"]:
        filename = C.path(HERE, name)
        raw = inputs.bind(filename, spec["package_inputs"][name])
        ast.parse(raw, filename=str(filename))
        compile(raw, str(filename), "exec", dont_inherit=True, optimize=0)
        compiled[name] = C.identity(raw)
    executed_package = ("run.py", "admission.py", "processes.py", "observe.py", "controls.py",
                        "test_entry.py", "qualify.py", "client.py", "reference.py",
                        "pytorch_cpu_generator_oracle.py")
    for name in executed_package:
        raw = inputs.bind(package / name)
        ast.parse(raw, filename=str(package / name))
        compile(raw, str(package / name), "exec", dont_inherit=True, optimize=0)
        compiled["qualifier/" + name] = C.identity(raw)
    controls = {}
    with source.fixture_modules(args.repository, spec, inputs):
        reader = load("reader.py", spec, inputs, "generator3908_actual_public_reader")
        with reader.readers(package, inputs) as modules:
            C.need(list(inspect.signature(modules["run"].main).parameters) == ["argv"],
                   "actual original run.main argv interface")
            C.need(list(inspect.signature(reader.qualify_generator131).parameters) == [
                "report", "repository", "build", "build_sha", "directory", "package",
                "candidate", "original26", "preparation", "stack_build", "candidate_context", "inputs"],
                "actual complete reader entry interface")
            C.need(list(inspect.signature(modules["processes"].ToolAudit).parameters) == [
                "directory", "build", "stack", "entry_output", "probe_source", "images", "probe64_request"],
                "actual ToolAudit explicit whole request interface")
            C.need(len(modules["run"].PLAN) == len(set(modules["run"].PLAN)) == 24
                   and len(modules["run"].SEEDS) == 12, "complete original24 ordered plan")
            request = modules["processes"].link_request(b"HIASTKR1", [b"a", b"bc"], b"probe")
            C.need(request == b"HIASTKR1" + struct.pack("<3Q", 2, 5, 0) + b"probe"
                   + struct.pack("<Q", 1) + b"a" + struct.pack("<Q", 2) + b"bc",
                   "original link framing, without tool execution")
            original_functions = source.complete_functions(inputs.bind(HERE / "basis/original-reader.py"))
            current_functions = source.complete_functions(inputs.bind(HERE / "reader.py"))
            C.need(original_functions.keys() == current_functions.keys()
                   and {name for name in original_functions
                        if original_functions[name] != current_functions[name]} == {
                            "tensor_owner", "audit_generator_reports",
                            "verify_current_object_links", "qualify_generator131"},
                   "all original raw Owner/wire/child/process parsers and other reader functions unchanged")
            controls["actual_original_module_loading_and_interfaces"] = True
            controls["all_original24_plan_entries"] = True
            controls["original_link_request_framing"] = True
            controls["all_unmodified_raw_reader_functions_equal"] = True
    disabled = dict(spec, native_execution_enabled=False, actual_source_qualification=None)
    try:
        C.actual_source_gate(args.repository, disabled, inputs)
    except ValueError:
        controls["disabled_native_gate_refused_before_process"] = True
    else:
        raise ValueError("disabled native gate accepted")
    C.need(attempts == [] and all(controls.values()), "no native, Torch or network attempt")
    result = {"schema": "heptatorch.main3908.generator131.source-interface.v1",
              "status": "PASS_COMPLETE_CPYTHON_SOURCE_AND_API_ONLY",
              "complete_source_proof": proof, "complete_compiled_sources": compiled,
              "complete_finite_controls": controls, "denied_process_attempts": attempts,
              "original131_qualified": False, "native_executed": False, "Torch_executed": False,
              "qualification": "HOLD"}
    C.write(output / "interface.json", result)
    return result


def actual_args(args, spec, inputs):
    C.actual_source_gate(args.repository, spec, inputs)
    candidate, built = C.context(args.repository, args.candidate_context, inputs, spec)
    context = C.decode(inputs.bind(args.candidate_context))
    C.need(context["side"] == args.side, "explicit same actual cold side")
    package = args.output / "source/qualifier"
    preparation = args.output / "preparation"
    build_sha = C.identity(inputs.bind(candidate.build / "build.json"))["sha256"]
    preparation_sha = C.identity(inputs.bind(preparation / "preparation.json"))["sha256"]
    return candidate, package, preparation, build_sha, preparation_sha


def prepare_phase(args, spec, inputs, source):
    package = args.output / "source/qualifier"
    source.verify(args.repository, package, spec, inputs)
    preparation = load("preparation.py", spec, inputs, "generator3908_actual_preparation")
    return preparation.prepare(args.repository, args.candidate_context, args.stack_build,
                               package, args.output / "preparation", spec, inputs)


def run_phase(args, spec, inputs, source):
    candidate, package, preparation, build_sha, prep_sha = actual_args(args, spec, inputs)
    source.verify(args.repository, package, spec, inputs)
    with source.fixture_modules(args.repository, spec, inputs):
        reader = load("reader.py", spec, inputs, "generator3908_native_reader_for_run")
        with reader.readers(package, inputs) as modules:
            argv = ["--repository", str(args.repository), "--candidate", str(args.candidate),
                    "--build-directory", str(candidate.build), "--preparation", str(preparation),
                    "--stack-build", str(preparation / "stack-build"), "--output", str(args.output / "application"),
                    "--candidate-context", str(args.candidate_context),
                    "--expected-native-sha256", spec["candidate_native"]["sha256"],
                    "--expected-build-sha256", build_sha, "--expected-preparation-sha256", prep_sha,
                    "--original-package-root", str(args.original_package_root), "--group", "all"]
            C.write(args.output / "original-run-argv.json", {
                "complete_argv": argv, "original_cases": 131,
                "preparation_is_not_part_of_original11_or71": True})
            code = modules["run"].main(argv)
    report = C.decode(inputs.bind(args.output / "application/report.json"))
    C.need(code == 0 and report["status"] == "PASS_CURRENT3908_GENERATOR131"
           and report["cases"] == 131, "all original Generator cases must actually pass")
    return {"status": "PASS_ORIGINAL131_PRODUCER_ONLY", "complete_original_report": report,
            "full_readback_required": True, "whole_result": C.identity(inputs.bind(
                args.output / "application/report.json")), "qualification": "HOLD"}


def qualify_phase(args, spec, inputs, source):
    candidate, package, preparation, build_sha, prep_sha = actual_args(args, spec, inputs)
    raw = inputs.bind(args.output / "application/report.json")
    report = C.decode(raw)
    with source.fixture_modules(args.repository, spec, inputs):
        reader = load("reader.py", spec, inputs, "generator3908_full_actual_generator_reader")
        verified = reader.qualify_generator131(
            report, args.repository, candidate.build, build_sha, args.output / "application",
            package, args.candidate, args.original_package_root, preparation,
            preparation / "stack-build", args.candidate_context, inputs)
    C.need(verified["cases"] == 131 and verified["entry_tool_and_probe_processes"] == 71
           and verified["dispatcher_probe_processes"] == 31
           and verified["separate_preparation_processes"] == 9,
           "complete original population and distinct preparation ledger")
    result = {"schema": "heptatorch.main3908.generator131.actual-qualification.v1",
              "status": "PASS_COMPLETE_CURRENT3908_ORIGINAL_GENERATOR131",
              "source": spec["candidate_source"], "native": spec["candidate_native"],
              "original_report": C.identity(raw), "complete_original_readback": verified,
              "canonical800_production_changed": False, "other_original35_groups_qualified": False,
              "full_project_status": "HOLD"}
    C.write(args.output / "qualification.json", result)
    return result


def custody_phase(args, spec, inputs, unused):
    rows = {}
    for path in sorted(args.output.rglob("*")):
        C.need(not path.is_symlink() and (path.is_dir() or path.is_file()), "regular complete result tree")
        if path.is_file() and path.relative_to(args.output).as_posix() not in ("custody.json", "phase-custody.json"):
            raw, fact = C.regular(path)
            rows[path.relative_to(args.output).as_posix()] = fact
    result = {"schema": "heptatorch.main3908.generator131.complete-custody.v1",
              "self_exclusions": ["custody.json", "phase-custody.json"],
              "complete_files": rows, "file_count": len(rows),
              "bytes": sum(row["identity"]["bytes"] for row in rows.values()),
              "source": spec["candidate_source"], "native": spec["candidate_native"],
              "failure_records_are_preserved": True}
    C.write(args.output / "custody.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--phase", choices=("run",), required=True)
    parser.add_argument("--torch-python", type=Path, required=True)
    parser.add_argument("--expected-torch-python-sha256", required=True)
    parser.add_argument("--expected-torch-python-bytes", type=int, required=True)
    parser.add_argument("--controller-edits-sha256", required=True)
    for name in ("repository", "candidate-context", "candidate", "original-package-root", "stack-build", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--side", choices=("a", "b"), required=True)
    args = parser.parse_args()
    C.need(args.phase == "run" and sys.implementation.name == "cpython" and __debug__
           and not sys.flags.optimize and sys.flags.dont_write_bytecode
           and not sys.flags.isolated and not sys.flags.no_site,
           "original explicit private Torch run uses -B with its normal site initialization")
    requested_python = args.torch_python.absolute()
    C.need(args.torch_python.is_absolute() and Path(sys.executable).absolute() == requested_python,
           "the actual original Torch invocation path is the explicitly requested interpreter")
    for key in ("repository", "candidate_context", "candidate", "original_package_root", "stack_build"):
        path = getattr(args, key)
        C.need(path.is_absolute() and path.resolve(strict=True) == path, "explicit canonical input " + key)
    args.output = args.output.absolute()
    C.need(args.output.resolve() == args.output
           and all(not args.output.is_relative_to(root) and not root.is_relative_to(args.output)
                   for root in (args.repository, args.candidate, args.original_package_root, args.stack_build)),
           "separate result directory cannot overwrite an input tree")
    if args.phase == "source":
        C.need(not args.output.exists(), "fresh complete original131 result root")
        args.output.mkdir(parents=True)
    else:
        C.need(args.output.is_dir(), "existing phase-owned result root")
    inputs = C.Inputs()
    report = {"schema": "heptatorch.main3908.generator131.phase.v1", "phase": args.phase,
              "status": "FAIL", "error": None}
    try:
        spec = C.contract(args.repository, inputs)
        source = load("source.py", spec, inputs, "generator3908_full_source_definition")
        ledger_path = SELF.with_name("generator-run-edits.json")
        ledger_raw = inputs.bind(ledger_path, args.controller_edits_sha256)
        ledger = C.decode(ledger_raw)
        original = inputs.bind(HERE / "run.py", ledger["original"])
        current = inputs.bind(SELF, ledger["current"])
        derived, derivation = source.apply(original, ledger["complete_edits"])
        C.need(derived == current and derivation["complete_coordinate_inverse"] is True
               and ledger["schema"] == "heptatorch.main3908.generator131.private-run-controller-edits.v1",
               "whole original controller and all explicit private-run inverses")
        before_functions, after_functions = source.complete_functions(original), source.complete_functions(current)
        C.need(before_functions.keys() == after_functions.keys()
               and [name for name in before_functions if before_functions[name] != after_functions[name]] == ["main"],
               "all original run/oracle and other phase function bodies remain unchanged")
        python_entity = requested_python.resolve(strict=True)
        python_raw = inputs.bind(python_entity, {"bytes": args.expected_torch_python_bytes,
                                                "sha256": args.expected_torch_python_sha256})
        report["private_run_interpreter"] = {
            "requested": str(requested_python), "actual_sys_executable": sys.executable,
            "resolved_entity": str(python_entity), "identity": C.identity(python_raw),
            "complete_original_argv": list(sys.orig_argv), "isolated": sys.flags.isolated,
            "no_site": sys.flags.no_site, "dont_write_bytecode": sys.flags.dont_write_bytecode,
            "complete_original_Torch_provenance_still_required": True}
        report["complete_controller_derivation"] = {
            "original": C.identity(original), "current": C.identity(current),
            "ledger": C.identity(ledger_raw), "whole_coordinate_inverse": True,
            "changed_definitions": ["main"], "original_run_phase_body_unchanged": True,
            "private_Torch_oracle_body_unchanged": True}
        handler = {"source": source_phase, "prepare": prepare_phase, "run": run_phase,
                   "qualify": qualify_phase, "custody": custody_phase}[args.phase]
        report["complete_result"] = handler(args, spec, inputs, source)
        report["after"] = inputs.recheck()
        report["status"] = "PASS"
        return 0
    except BaseException:
        report["error"] = traceback.format_exc()
        print(report["error"], file=sys.stderr, flush=True)
        return 1
    finally:
        report["complete_inputs"] = inputs.rows
        C.write(args.output / ("phase-" + args.phase + ".json"), report)
        print(json.dumps({"phase": args.phase, "status": report["status"],
                          "complete_report": "phase-" + args.phase + ".json"}, sort_keys=True), flush=True)


if __name__ == "__main__":
    raise SystemExit(main())
