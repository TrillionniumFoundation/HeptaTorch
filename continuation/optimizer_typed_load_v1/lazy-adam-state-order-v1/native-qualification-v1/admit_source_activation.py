#!/usr/bin/env python3
"""Admit one pinned successful current SOURCE gate; never grants native qualification."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import sys
import traceback

FIXED = {
    "numeric_input": {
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
    "source_gate": {
        "path": "continuation/optimizer_typed_load_v1/lazy-adam-state-order-v1/native-qualification-v1/source_gate.py",
        "blob_sha": "0c72a4683e9fb047c5ade7e65cc9e7a01f760872",
        "bytes": 10337,
        "sha256": "0528a53e5c57a78ff020d4992bb0c6123b174146e5db24e369246c1344301420"
    },
    "source_workflow": {
        "path": ".github/workflows/hia-optimizer-lazy-adam-native-source.yml",
        "blob_sha": "f7ac47677f9f7e7a5bc8799e54a2146f2a15785d",
        "bytes": 75723,
        "sha256": "ec72dad9b402c0a5e9845232d42a9ef1d6bded29ac25939c7ca335022b558f6c"
    }
}
EXPECTED_FIELDS = {
    "declared_input_files": 117,
    "compiled_python": 68,
    "original_recursive_SOURCE_controls": 35,
    "original_boundary_SOURCE_controls": 32,
    "original_phase_SOURCE_controls": 18,
    "original_phase_emitter_controls": 2,
    "original_phase_marker_failure_controls": 2,
    "original_observation_admission_controls": 17,
    "actual_supervised_smoke_processes": 1,
    "current_binding_SOURCE_controls": 17,
    "original_lazy_state_SOURCE_controls": 20,
    "original_lazy_compiled_python": 15,
    "original_core_functions": 4005,
    "original_native_definitions": 4033,
}
FIELDS = ("st_dev", "st_ino", "st_mode", "st_size", "st_mtime_ns", "st_ctime_ns", "st_nlink")

def need(ok, message):
    if not ok:
        raise ValueError("optimizer lazy-state SOURCE activation: " + message)

def identity(raw):
    return dict(blob_sha=hashlib.sha1(b"blob "+str(len(raw)).encode()+b"\0"+raw).hexdigest(),
        bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())

def whole(path, pin=None):
    path = Path(path).absolute()
    need(path.resolve(strict=True) == path and not path.is_symlink(), "canonical whole file")
    before = path.lstat()
    need(stat.S_ISREG(before.st_mode) and before.st_nlink == 1, "one complete regular file")
    with path.open("rb") as stream:
        opened = os.fstat(stream.fileno())
        need(all(getattr(opened,k) == getattr(before,k) for k in FIELDS), "opened same file")
        raw = stream.read()
        need(stream.read(1) == b"", "whole EOF")
        closed = os.fstat(stream.fileno())
    final = path.lstat()
    need(all(getattr(before,k) == getattr(closed,k) == getattr(final,k) for k in FIELDS)
        and len(raw) == final.st_size, "stable complete bytes and physical identity")
    ident = identity(raw)
    if pin is not None:
        need(ident == {k:pin[k] for k in ("blob_sha","bytes","sha256")}, "all three fixed identities")
    return raw, dict(path=str(path), identity=ident, physical={k:getattr(final,k) for k in FIELDS})

def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--repository", required=True, type=Path)
    parser.add_argument("--input", required=True, type=Path)
    parser.add_argument("--input-sha256", required=True)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    root = args.repository.absolute()
    need(root.resolve(strict=True) == root == Path.cwd().resolve(strict=True), "exact current source checkout")
    need(sys.version_info[:2] == (3,12) and sys.flags.isolated and sys.flags.no_site
        and sys.flags.dont_write_bytecode and not sys.flags.optimize, "actual isolated CPython3.12")
    report = dict(schema="heptatorch.optimizer.lazy-adam-state.native-activation-report.v1",
        status="ENTERED", source_only=True, actual_CPython=True, actual_native=False,
        actual_Torch=False, actual_HIA=False, numerical_qualification_transferred=False,
        old_failed_run_reclassified=False, complete_retention_errors=[], primary_present=False)
    primary = None
    records = []
    try:
        raw, fact = whole(args.input.absolute())
        records.append((raw, fact))
        need(fact["identity"]["sha256"] == args.input_sha256, "whole caller-bound activation input")
        I = json.loads(raw)
        need(I["schema"] == "heptatorch.optimizer.lazy-adam-state.native-activation-input.v1"
            and I["state"] == "ACTIVE" and I["fixed"] == FIXED
            and I["fresh_same_job_all_SOURCE_required"] is True
            and I["original_core_functions"] == 4005 and I["original_native_definitions"] == 4033
            and I["original30_cases"] == 30 and I["original90_comparisons"] == 90
            and I["original_child_timeout_seconds"] == 600
            and I["old_failed_run_reclassified"] is False
            and I["numerical_qualification_transferred"] is False,
            "explicit current SOURCE-admitted original4005 experiment; HELD is refused")
        bodies = {}
        for role, pin in FIXED.items():
            body, current = whole(root/pin["path"], pin)
            records.append((body,current))
            bodies[role] = body
        evidence = I["actual_source_evidence"]
        need(type(evidence) is dict and set(evidence) ==
            {"report","run_id","job_id","attempt","head_sha","source_workflow","root_whole_report"},
            "one explicitly sealed actual SOURCE execution")
        need(evidence["root_whole_report"] is True
            and evidence["source_workflow"] == FIXED["source_workflow"]
            and all(type(evidence[k]) is int and evidence[k] > 0 for k in ("run_id","job_id","attempt"))
            and len(evidence["head_sha"]) == 40 and all(c in "0123456789abcdef" for c in evidence["head_sha"]),
            "complete original SOURCE report visibility and execution identity")
        body, current = whole(root/evidence["report"]["path"], evidence["report"])
        records.append((body,current))
        value = json.loads(body)
        need(I["expected_gate_schema"] == value["schema"] ==
            "heptatorch.optimizer.lazy-adam-state.complete-source-gate.v1"
            and I["expected_gate_status"] == value["status"] ==
            "PASS_ACTUAL_LAZY_ADAM_BINDING_AND_ALL_ORIGINAL_SOURCE_GATES_ONLY",
            "whole actual current complete SOURCE gate")
        need(value["current_numeric_input"] == FIXED["numeric_input"]
            and value["current_driver"] == FIXED["driver"]
            and all(value[k] == v for k,v in EXPECTED_FIELDS.items())
            and value["source_only"] is True and value["actual_CPython"] is True
            and value["all_source_controls_reexecuted_in_this_job"] is True
            and value["original90_comparisons_preserved"] is True
            and value["complete_current_bindings"]["same_job_source_only"] is True
            and value["complete_current_bindings"]["binding_controls"] == 17
            and value["complete_current_bindings"]["original_SOURCE20"]["controls"] == 20
            and all(value[k] is False for k in (
                "actual_HIA","actual_native","actual_Torch","actual_Runtime_constructed",
                "actual_Tensor_operations","primary_present","old_failure_reclassified",
                "numerical_qualification_transferred"))
            and value["complete_retention_errors"] == [],
            "all exact current source controls passed without numerical inference")
        numeric = json.loads(bodies["numeric_input"])
        need(value["original30_case_names"] == numeric["expected_case_names"],
            "all unchanged original30 case names")
        report.update(status="ADMITTED_CURRENT_SOURCE_FOR_FRESH_ORIGINAL30_EXPERIMENT_ONLY",
            input=fact, actual_source_evidence=evidence, complete_source_report=current,
            complete_required_gate_fields=EXPECTED_FIELDS,
            fresh_same_job_SOURCE_still_required=True)
    except BaseException as error:
        primary = error
        report["primary_present"] = True
        report["status"] = "FAIL_CURRENT_SOURCE_ACTIVATION"
        report["complete_primary"] = dict(type=type(error).__name__,message=str(error),
            traceback="".join(traceback.format_exception(error)))
    finally:
        for old_raw, old_fact in records:
            try:
                raw, fact = whole(old_fact["path"],old_fact["identity"])
                need(raw == old_raw and fact == old_fact, "entire activation input remains unchanged")
            except BaseException as error:
                report["complete_retention_errors"].append(dict(type=type(error).__name__,message=str(error)))
                if primary is None:
                    primary = error
                    report["primary_present"] = True
                    report["status"] = "FAIL_CURRENT_SOURCE_ACTIVATION"
                else:
                    primary.add_note("activation custody also failed: "+repr(error))
        output = args.output.absolute()
        need(output.parent.resolve(strict=True) == output.parent and not output.exists(), "fresh complete receipt")
        raw = (json.dumps(report,sort_keys=True,indent=2,allow_nan=False)+"\n").encode()
        with output.open("xb") as stream:
            need(stream.write(raw) == len(raw), "complete activation receipt")
            stream.flush()
            os.fsync(stream.fileno())
        need(whole(output)[0] == raw, "whole activation receipt readback")
    if primary is not None:
        raise primary
    print(report["status"],flush=True)

if __name__ == "__main__":
    main()
