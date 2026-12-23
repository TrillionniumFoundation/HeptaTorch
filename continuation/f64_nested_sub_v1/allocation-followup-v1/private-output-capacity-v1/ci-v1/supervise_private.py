#!/usr/bin/env python3
"""Run the fresh private-capacity builder under the unchanged original supervisor."""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[4]
INPUT = ROOT / "continuation/f64_nested_sub_v1/allocation-followup-v1/allocation-input.json"
INPUT_SHA = "963c567bcfd95facd288eca40b36fdd4258f0d754da207927aba99de3079f06c"
COMMON = ROOT / "tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1/common.py"
common_raw = COMMON.read_bytes()
if len(common_raw) != 5155 or hashlib.sha256(common_raw).hexdigest() != "3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605":
    raise ValueError("complete original common source")
C = types.ModuleType("private_capacity_original_common")
C.__file__ = str(COMMON)
exec(compile(common_raw, str(COMMON), "exec", dont_inherit=True, optimize=0), C.__dict__)


def whole(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode("ascii") + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--scope", type=Path, required=True)
    parser.add_argument("--prepared", type=Path, required=True)
    args = parser.parse_args()
    C.need(__debug__ and sys.implementation.name == "cpython" and sys.version_info[:2] == (3, 12)
           and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
           "actual isolated CPython3.12 with assertions")
    scope = args.scope.resolve(strict=True)
    directory = scope / "private-capacity-build-gate"
    C.need(not directory.exists(), "fresh private capacity supervision")
    directory.mkdir()
    process_dir = directory / "process"
    process_dir.mkdir()
    output = scope / "private-capacity-build"
    inputs, primary, gate, receipt, argv = C.Inputs(), None, None, None, None
    report = dict(schema="heptatorch.f64.nested-sub.private-capacity.supervised.v1",
                  status="FAIL_PRIVATE_CAPACITY_SUPERVISION", original_timeout_seconds=600,
                  actual_Torch=False, actual_allocation3_qualified=False, error=None,
                  retention_errors=[])
    try:
        inputs.bind(Path(__file__).resolve())
        raw = inputs.bind(INPUT, INPUT_SHA)
        I = C.decode(raw)

        def module(pin, name):
            path = C.relative(ROOT, pin["path"])
            body = inputs.bind(path, pin)
            C.need(whole(body) == {key: pin[key] for key in ("blob_sha", "bytes", "sha256")},
                   "complete fixed supervision dependency")
            return inputs.module(path, pin, name)

        F_raw = inputs.bind(C.relative(ROOT, I["main_fixture"]["path"]), I["main_fixture"])
        F = C.decode(F_raw)
        C.need(I["supervisor"] == F["dependencies"]["supervisor"], "unchanged original supervisor pin")
        supervisor = module(I["supervisor"], "private_capacity_original_supervisor")
        gate = module(F["programs"]["gate"], "private_capacity_original_build_gate")
        specification = I["private_output_capacity"]
        builder_pin = specification["programs"]["build"]
        builder_path = C.relative(ROOT, builder_pin["path"])
        builder_raw = inputs.bind(builder_path, builder_pin)
        C.need(whole(builder_raw) == {key: builder_pin[key] for key in ("blob_sha", "bytes", "sha256")},
               "whole newly published private capacity builder")
        toolchain = scope / "toolchain"
        argv = [sys.executable, "-I", "-S", "-B", str(builder_path),
                "--prepared", str(args.prepared.resolve(strict=True)),
                "--compiler", str(toolchain / "bootstrap/hepta-stack-budget/native/stack-module-compiler"),
                "--bootstrap-linker", str(toolchain / "runtime/processes/04-link-bootstrap/tool"),
                "--runtime-linker", str(toolchain / "runtime/stack-linker-runtime-image16"),
                "--runtime-tool-report", str(toolchain / "runtime/build.json"),
                "--project-build", str(scope / "nested-build"), "--output", str(output)]
        receipt = supervisor.execute(argv, process_dir, 600, cwd=ROOT)
        terminal = gate.bind_terminal(process_dir, receipt, argv, report)
        gate.require_success(terminal["complete_original_receipt"], argv, 600)
        stdout, unused = C.regular(process_dir / "runner.stdout")
        stderr, unused = C.regular(process_dir / "runner.stderr")
        C.need(stderr == b"", "complete clean private capacity child stderr")
        child_raw = inputs.bind(output / "report.json")
        child = C.decode(child_raw)
        C.need(child["status"] == "PASS_NEW_SOURCE_PRIVATE_CAPACITY_AND_PROJECT_RELINK"
               and child["actual_allocation3_qualified"] is False and child["actual_Torch"] is False,
               "actual fresh source, capacity controls, and separate original project relink only")
        original_build = scope / "nested-build"
        gate.validate_build_directory(original_build, whole(F_raw), report)
        original_raw = inputs.bind(original_build / "result.json")
        admitter = module(specification["programs"]["admission"], "private_capacity_readonly_admission")
        unused_path, unused_probe, fact = admitter.admit(
            C, ROOT, specification, output, original_build, original_raw, inputs)
        report.update(status="PASS_SUPERVISED_FRESH_PRIVATE_CAPACITY_AND_RELINK",
                      complete_private_build=whole(child_raw), readonly_admission=fact,
                      complete_stdout=whole(stdout), complete_stderr=whole(stderr),
                      complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary = error
        report["error"] = traceback.format_exc()
    finally:
        if gate is not None and (process_dir / "runner.json").is_file():
            try:
                gate.bind_terminal(process_dir, receipt, argv, report)
            except BaseException:
                report["retention_errors"].append(traceback.format_exc())
        report["complete_inputs"] = inputs.rows
        if report["retention_errors"]:
            report["status"] = "FAIL_PRIVATE_CAPACITY_SUPERVISION"
            if primary is None:
                primary = ValueError("complete original terminal retention failed")
        C.write(directory / "report.json", report)
        actual, unused = C.regular(directory / "report.json")
        print(json.dumps(dict(status=report["status"], complete_report=whole(actual),
                              actual_Torch=False, actual_allocation3_qualified=False), sort_keys=True), flush=True)
    if primary is not None:
        raise primary


if __name__ == "__main__":
    main()
