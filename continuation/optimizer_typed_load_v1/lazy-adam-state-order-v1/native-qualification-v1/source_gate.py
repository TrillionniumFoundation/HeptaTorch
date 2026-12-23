#!/usr/bin/env python3
"""Whole same-job SOURCE admission before any HIA or numeric collection."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback
import types

FIXED = {
    "input": {
        "path": "continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/native-qualification-v1/complete-inputs.json",
        "blob_sha": "cee02aaf48a6cb3bc6257586563699217c4b1bb2",
        "bytes": 68455,
        "sha256": "f0c41518a97fa1da41ca0cdea0f55d40f92d8388ee887f234fbb2f02005df2f4"
    },
    "driver": {
        "path": "continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/native-qualification-v1/run_optimizer_candidate.py",
        "blob_sha": "ed1a1be3d987d8c01f4fefbe7af1cd78bf4dc4cd",
        "bytes": 87121,
        "sha256": "4a539e030344788043f95a22bfaa67dcf9201a752fb436d2f517bb484036e720"
    },
    "helper": {
        "path": "continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/native-qualification-v1/binding_source_controls.py",
        "blob_sha": "28828599dd5dfdf9c0d3ab7d20a49254976aeed4",
        "bytes": 21677,
        "sha256": "5da7f1e0a31353267bd0d2c2bba03505c6a1a312e1c3f41f9512b200d838f42e"
    }
}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")

def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest(),
        blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode("ascii")+b"\0"+raw).hexdigest())

def fixed(root, pin):
    path = root/pin["path"]
    assert path.resolve(strict=True) == path and not path.is_symlink()
    before = path.lstat()
    assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        assert all(getattr(opened,key) == getattr(before,key) for key in FIELDS)
        raw = stream.read()
        assert stream.read(1) == b""
        ended = os.fstat(stream.fileno())
    after = path.lstat()
    assert all(getattr(after,key) == getattr(ended,key) == getattr(before,key) for key in FIELDS)
    assert identity(raw) == {key:pin[key] for key in ("bytes","sha256","blob_sha")}
    return raw

def verify(context, source_report, admit_observation):
    report = {}
    args = types.SimpleNamespace(source_report=Path(source_report))
    C, I, env = context["C"], context["I"], context["env"]
    root = context["root"]
    source_raw, source_fact = C.whole(args.source_report.absolute())
    source = C.decode(source_raw)
    report["complete_source_preflight"] = dict(fact=source_fact, value=source)
    C.need(source["schema"] == "heptatorch.optimizer.lazy-adam-state.actual-source-preflight.v1"
        and source["status"] == "PASS_LAZY_ADAM_ORIGINAL_SOURCE_AND_CURRENT_BINDING_ONLY"
        and source["optimizer_SOURCE_controls"] == 35 and source["boundary_SOURCE_controls"] == 32
        and source["actual_supervised_smoke_processes"] == 1
        and source["actual_CPython"] is True and source["actual_native"] is False
        and source["actual_Torch"] is False and source["complete_retention_errors"] == []
        and source["complete_fixed_input"] == context["input_fact"],
        "complete actual SOURCE preflight precedes this separate native experiment")
    phase_source = source["complete_phase_source_controls"]
    phase_raw, phase_fact = C.whole(phase_source["fact"]["path"])
    phase_value = C.decode(phase_raw)
    C.need(phase_fact == phase_source["fact"] and phase_value == phase_source["value"]
        and source["phase_SOURCE_controls"] == 18
        and phase_value["schema"] == "heptatorch.optimizer30.native-phase.actual-source-controls.v1"
        and phase_value["status"] == "PASS_ACTUAL_DURABLE_PHASE_SOURCE_CONTROLS_ONLY"
        and phase_value["actual_total_controls"] == 18
        and phase_value["actual_emitter_file_controls"] == 2
        and phase_value["actual_positive_controls"] == 6
        and phase_value["actual_rejection_controls"] == 12
        and phase_value["actual_marker_failure_controls"] == 2
        and phase_value["acquired_resource_handoff_before_marker_failure"] is True
        and phase_value["all_original_cleanup_callbacks_run_after_marker_failure"] is True
        and phase_value["original_callback_exception_preserved_after_marker_failure"] is True
        and phase_value["source_only"] is True
        and phase_value["actual_native"] is False
        and phase_value["actual_Torch"] is False
        and phase_value["actual_HIA"] is False
        and phase_value["actual_Runtime_constructed"] is False
        and phase_value["primary_present"] is False
        and phase_value["complete_retention_errors"] == [],
        "whole actual current phase SOURCE precedes unchanged original numeric collection")
    env["inputs"].read(phase_source["fact"]["path"], phase_fact["identity"])
    context["adapter"].recorded_inputs(env, source["complete_inputs_after"])
    env["inputs"].read(args.source_report.absolute(), source_fact["identity"])
    report["complete_observation_admission"] = admit_observation(context)
    C.need(source["complete_observation_admission"] == report["complete_observation_admission"],
           "current SOURCE and collection share all exact actual observation gate facts")
    lazy_controls = context["original"]("lazy_binding_controls")
    report["complete_current_lazy_state_SOURCE_admission"] = lazy_controls.readback_source_gates(
        context, source)
    C.need(source["actual_HIA"] is False and source["actual_Runtime_constructed"] is False
        and source["actual_Tensor_operations"] is False
        and source["original_phase_controls_run_with_exact_parent_context"] is True
        and source["compiled"] == [pin for pin in I["files"] if pin["path"].endswith(".py")]
        and len(source["compiled"]) == I["current_complete_Python_files"] == 68,
        "complete actual current source compile and non-native scope")
    return dict(schema="heptatorch.optimizer.lazy-adam-state.complete-source-gate.v1",
        status="PASS_ACTUAL_LAZY_ADAM_BINDING_AND_ALL_ORIGINAL_SOURCE_GATES_ONLY",
        actual_CPython=True, actual_HIA=False, actual_native=False, actual_Torch=False,
        actual_Runtime_constructed=False, actual_Tensor_operations=False,
        source_only=True, complete_source_report=source_fact,
        current_numeric_input=FIXED["input"], current_driver=FIXED["driver"],
        original_executed_parent_input=I["lazy_adam_binding"]["parent_numeric_input"],
        complete_current_bindings=report["complete_current_lazy_state_SOURCE_admission"],
        declared_input_files=len(I["files"]), compiled_python=len(source["compiled"]),
        original_recursive_SOURCE_controls=35, original_boundary_SOURCE_controls=32,
        original_phase_SOURCE_controls=18, original_phase_emitter_controls=2,
        original_phase_marker_failure_controls=2, original_observation_admission_controls=17,
        actual_supervised_smoke_processes=1, current_binding_SOURCE_controls=17,
        original_lazy_state_SOURCE_controls=20, original_lazy_compiled_python=15,
        original_core_functions=4005, original_native_definitions=4033,
        original30_case_names=I["expected_case_names"], original90_comparisons_preserved=True,
        all_source_controls_reexecuted_in_this_job=True, primary_present=False,
        old_failure_reclassified=False, numerical_qualification_transferred=False,
        complete_retention_errors=[])

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--source-report", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root = args.repository.absolute()
    assert root.resolve(strict=True) == root == Path.cwd().resolve(strict=True)
    assert sys.version_info[:2] == (3, 12) and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode
    context = None
    primary = None
    report = dict(schema="heptatorch.optimizer.lazy-adam-state.complete-source-gate.v1",
        status="ENTERED", actual_CPython=True, actual_HIA=False, actual_native=False,
        actual_Torch=False, source_only=True, complete_retention_errors=[], primary_present=False)
    try:
        fixed(root, FIXED["input"])
        raw = fixed(root, FIXED["driver"])
        fixed(root, FIXED["helper"])
        D = types.ModuleType("optimizer_lazy_state_actual_driver_source_gate")
        D.__file__ = str(root/FIXED["driver"]["path"])
        exec(compile(raw, D.__file__, "exec", dont_inherit=True, optimize=0), D.__dict__)
        options = types.SimpleNamespace(repository=root, input=root/FIXED["input"]["path"],
            input_sha256=FIXED["input"]["sha256"])
        context = D.load_context(options, False)
        report = verify(context, args.source_report.absolute(), D.admit_observation)
    except BaseException as error:
        primary = error
        report["status"] = "FAIL_LAZY_ADAM_SOURCE_GATE"
        report["primary_present"] = True
        report["complete_primary"] = dict(type=type(error).__name__, message=str(error),
            traceback="".join(traceback.format_exception(error)))
    finally:
        if context is not None:
            try:
                report["complete_inputs_after"] = context["env"]["inputs"].recheck()
            except BaseException as error:
                report["complete_retention_errors"].append(dict(type=type(error).__name__,message=str(error)))
                if primary is None:
                    primary = error
                    report["status"] = "FAIL_LAZY_ADAM_SOURCE_GATE"
                    report["primary_present"] = True
                else:
                    primary.add_note("complete source gate custody also failed: "+repr(error))
        output = args.output.absolute()
        assert output.parent.resolve(strict=True) == output.parent and not output.exists()
        raw = (json.dumps(report, sort_keys=True, indent=2, allow_nan=False)+"\n").encode()
        with output.open("xb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
    if primary is not None:
        raise primary
    print(report["status"], flush=True)

if __name__ == "__main__":
    main()
