#!/usr/bin/env python3
"""Execute the untouched 731-case gate and the additive four-integer gate.

Every output is compared with a separately executed fixed Torch capture.
The baseline/main/source qualifications remain distinct from this numerical
gate.  This file cannot become ready from expected or synthetic observations.
"""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys
import time
import traceback
from types import FunctionType

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def enc(value):
    return (json.dumps(value, sort_keys=True, indent=2, allow_nan=False) + "\n").encode()


def functions(raw):
    lines = raw.splitlines(keepends=True)
    return {n.name: "".join(lines[n.lineno - 1:n.end_lineno])
            for n in ast.parse(raw).body if isinstance(n, ast.FunctionDef)}


def derived_controls(original, scopes, cases, strict):
    relation_raw = strict.read(HERE / "COMPLETE_ROUTE_RELATIONS.json")
    relations = json.loads(relation_raw)
    original_functions = functions(original.scope["source"])
    answer, proof = {}, {}
    for name, function_name, filename in (
        ("additive_allocation_failures", "resources", "additional_resources_body.py"),
        ("additive_integer_protocol", "controls", "additional_protocol_body.py"),
    ):
        row = relations[name]
        before = original_functions[function_name]
        strict.need(before == row["before_utf8"], "whole current original control before: " + name)
        value = before.encode()
        for edit in row["edits"]:
            strict.need(strict.pin(value) == edit["whole_before"], "whole control intermediate before")
            at, old, new = edit["offset"], edit["before_utf8"].encode(), edit["after_utf8"].encode()
            strict.need(value[at:at + len(old)] == old, "exact control edit offset")
            value = value[:at] + new + value[at + len(old):]
            strict.need(strict.pin(value) == edit["whole_after"], "whole control intermediate after")
        strict.need(value.decode() == row["after_utf8"]
                    and strict.read(HERE / filename) == value + b"\n", "whole derived control body")
        back = value
        for edit in reversed(row["edits"]):
            at, old, new = edit["offset"], edit["before_utf8"].encode(), edit["after_utf8"].encode()
            strict.need(back[at:at + len(new)] == new, "complete reverse control slice")
            back = back[:at] + old + back[at + len(new):]
        strict.need(back == before.encode(), "whole original control restored")
        scope = dict(getattr(original, function_name).__globals__)
        scope.update(s=scopes.support, cases=cases, n=scopes.native, operation=scopes.native.operation)
        exec(compile(value, str(HERE / filename), "exec"), scope)
        answer[function_name] = scope[function_name]
        proof[name] = {"whole_before": strict.pin(back), "whole_after": strict.pin(value),
                       "edits": len(row["edits"]), "complete_inverse": True}
    return answer, proof


def input_rows(strict, q):
    strict.need(set(q) == {"schema", "ready", "source_manifest", "cold", "legacy_reference",
                           "added_reference", "output"}
                and q["schema"] == "heptatorch.r54.smallint-classify.native-request.v1"
                and q["ready"] is True, "actual reference and cold request is ready")
    for key in ("legacy_reference", "added_reference"):
        row = q[key]
        strict.need(isinstance(row, dict) and set(row) == {"directory", "report"}, "complete reference endpoint")
        p = Path(row["directory"])
        strict.need(p.is_absolute() and p.resolve(strict=True) == p and p.is_dir(), "physical reference directory")
        strict.need(row["report"]["path"] == str(p / "report.json"), "exact reference report locator")
        strict.read(row["report"]["path"], row["report"])
    manifest_row = q["source_manifest"]
    strict.need(manifest_row["path"] == str(HERE / "COMPLETE_SOURCE_INPUTS.json"),
                "fixed complete comparison-source manifest")
    manifest = json.loads(strict.read(manifest_row["path"], manifest_row))
    strict.need(manifest["schema"] == "heptatorch.r54.smallint-classify.comparison-source-inputs.v1"
                and manifest["qualification"] is None, "prepared source identities do not grant qualification")
    return manifest["files"], strict.source_inputs(ROOT, manifest["files"])


def run_original(scopes, binder, q, reference_reader):
    original = scopes.original_run
    namespace = dict(original.main.__globals__)
    namespace["binder"] = binder
    namespace["read_reference"] = reference_reader
    entry = FunctionType(original.main.__code__, namespace, original.main.__name__,
                         original.main.__defaults__, original.main.__closure__)
    scopes.support.need(entry.__code__ is original.main.__code__
                        and reference_reader.__code__ is original.read_reference.__code__
                        and all(namespace[k] is v for k, v in original.main.__globals__.items() if k not in ("binder", "read_reference")),
                        "whole original 731 main code and reader code; all other globals retained")
    arguments = [str(HERE / "native_compare.py"), "--binary", q["cold"]["native"]["path"],
        "--build-report", q["cold"]["build_report"]["path"], "--parent-source",
        str(Path(q["cold"]["candidate"]) / "source82/tools/current_runtime/source/runtime.hepta"),
        "--expected-source-sha256", binder.SOURCE_SHA256,
        "--reference", q["legacy_reference"]["directory"], "--output", str(Path(q["output"]) / "original731")]
    previous = sys.argv
    try:
        sys.argv = arguments
        entry()
    finally:
        sys.argv = previous
    return {"main_code_object_identical": True, "reader_code_object_identical": True, "explicit_binding_globals": ["binder", "read_reference"], "all_other_globals_identical": True,
            "actual_argv": arguments,
            "report_path": str(Path(q["output"]) / "original731/report.json")}


def execute_added(scopes, cases, read_reference, controls, binder, q, output):
    s, native, observer = scopes.support, scopes.native, scopes.observer
    samples, refs, reference_report = read_reference(Path(q["added_reference"]["directory"]))
    s.need(samples == cases.added and len(samples) == 1068
           and reference_report["calls"] == 3204, "entire fixed additive reference population")
    resource_snapshot = scopes.original_run.resource_snapshot
    complete_output = Path(q["output"])
    initial_resources = resource_snapshot(complete_output, initial=True)
    output.mkdir(parents=True, exist_ok=False)
    wire = s.load("tests/differentiable_view_native_review/protocol.py", "smallint_full_native_wire")
    storage = s.load("tests/rankn_views/owner_cas.py", "smallint_full_native_cas")
    cas = storage.Writer(output / "owner-cas")
    binary = Path(q["cold"]["native"]["path"]).resolve(strict=True)
    active, sessions, records, protocol_rows, recoveries = None, [], [], [], []
    started = time.monotonic()
    try:
        for index, sample in enumerate(samples):
            if active is None:
                active = s.Run(binary, output / f"batch-{len(sessions):04d}", cas, wire, observer)
                active.call([], label="initialize")
            row = native.execute(active, sample, refs[sample["id"]], index)
            row["session"] = active.path.name
            records.append(row)
            if len(records) % 16 == 0:
                sessions.append(dict(active.finish(), name=active.path.name)); active = None
                print(json.dumps({"stage": "smallint-native", "cases": len(records),
                                  "resources": resource_snapshot(complete_output)}, sort_keys=True), flush=True)
        if active is not None:
            sessions.append(dict(active.finish(), name=active.path.name)); active = None
        (output / "cases.jsonl").write_text("".join(json.dumps(row, sort_keys=True) + "\n" for row in records))
        controlled, control_refs = {}, {}
        for dtype in (9, 10, 11, 12):
            sample = next(row for row in samples if row["id"] == f"small-d{dtype}-scalar0-word0")
            reference = refs[sample["id"]]
            controlled[dtype], control_refs[dtype] = sample, reference
            active = s.Run(binary, output / f"protocol-d{dtype}", cas, wire, observer)
            active.call([], label="initialize")
            result = controls["controls"](active, sample, reference)
            s.need(result["protocol_refusals"] == 36 and result["request_local_successes"] == 1
                   and result["inherited_gradient_domain_refusals"] == 0
                   and result["inherited_60018_and_60022_executed"] is False,
                   "complete additive integer protocol, inherited F32 controls remain separate")
            protocol_rows.append({"dtype": dtype, **result})
            recoveries.append(native.execute(active, sample, reference, -1))
            sessions.append(dict(active.finish(), name=active.path.name)); active = None
        resource_session, allocation = controls["resources"](
            binary, output / "resources", cas, wire, observer, controlled, control_refs)
        sessions.append(resource_session)
        s.need(len(records) == 1068 and sum(row["calls"] for row in records) == 3204
               and sum(row["success_calls"] for row in records) == 3204
               and sum(row["error_calls"] for row in records) == 0,
               "every additive case and all three actual classifier calls")
        s.need(len(allocation["failures"]) == 12 and len(allocation["recoveries"]) == 4
               and allocation["smaller_recovery_calls"] == 12
               and [row["id"] for row in allocation["recoveries"]] == [controlled[d]["id"] for d in (9, 10, 11, 12)],
               "all four integer allocation refusals and same-dtype smaller recoveries")
        final_resources = resource_snapshot(complete_output)
        report = {"schema": "heptatorch.r54.smallint-classify.additive-native.v1",
            "status": "PASS_COMPLETE_ADDITIVE_NATIVE_ACTUAL_TORCH_COMPARISON",
            "cases": len(records), "calls": sum(row["calls"] for row in records),
            "success_calls": sum(row["success_calls"] for row in records), "error_calls": 0,
            "cases_sha256": cases.plan["added_sha256"], "protocol": protocol_rows,
            "protocol_refusals": sum(row["protocol_refusals"] for row in protocol_rows),
            "protocol_recoveries": recoveries, "allocation": allocation,
            "frames": sum(row["frames"] for row in sessions),
            "owner_observations": sum(row["owner_observations"] for row in sessions),
            "sessions": sessions, "owner_cas": cas.report(),
            "initial_resources": initial_resources, "final_resources": final_resources,
            "elapsed_seconds": time.monotonic() - started,
            "reference_report_sha256": q["added_reference"]["report"]["sha256"],
            "native_executed": True, "actual_torch_comparison": True,
            "full_pytorch_rewrite_complete": False}
        s.save(output / "report.json", report)
        return report
    except BaseException:
        if active is not None:
            active.failure()
        s.save(output / "failure.json", {"cases_completed": len(records),
            "traceback": traceback.format_exc(), "owner_cas": cas.report()})
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--request", type=Path, required=True)
    args = parser.parse_args()
    runtime = module(HERE / "runtime_support.py", "smallint_complete_runtime_support")
    repository, strict, cases, scopes, original_manifest = runtime.load()
    qraw = strict.read(args.request)
    q = json.loads(qraw)
    manifest, initial_sources = input_rows(strict, q)
    strict.need(enc(cases.plan) == strict.read(HERE / "FIXED_PLAN.json"), "entire original and additive plan bytes")
    original_inputs = strict.source_inputs(repository, original_manifest)
    cold_module = module(HERE / "current_build.py", "smallint_complete_current_cold")
    binder = cold_module.prepare(repository, HERE, q["cold"], strict)
    cold_arguments = (Path(q["cold"]["build_report"]["path"]), Path(q["cold"]["native"]["path"]),
                      binder.SOURCE_SHA256, Path(q["cold"]["candidate"]) / "source82/tools/current_runtime/source/runtime.hepta")
    initial_cold = binder.bind(*cold_arguments)
    added_reader = module(HERE / "reference_readback.py", "smallint_complete_additive_readback")
    provenance_module = module(HERE / "REFERENCE_PROVENANCE.py", "smallint_actual_producer_provenance")
    reference_readers, provenance_proof = provenance_module.bind(strict, ROOT, q, scopes.original_run, added_reader)
    # Complete real reference validation precedes output creation/native start.
    legacy_samples, legacy_refs, legacy_reference = reference_readers["original731"](Path(q["legacy_reference"]["directory"]))
    added_samples, added_refs, added_reference = reference_readers["additional1068"](Path(q["added_reference"]["directory"]))
    strict.need(legacy_samples == cases.legacy and added_samples == cases.added,
                "both full actual references equal their independent fixed populations")
    controls, control_proof = derived_controls(scopes.original_controls, scopes, cases, strict)
    output = Path(q["output"])
    strict.need(output.is_absolute() and output.parent.resolve(strict=True) == output.parent and not output.exists(),
                "fresh physical complete comparison output")
    scopes.original_run.resource_snapshot(output, initial=True)
    output.mkdir(exist_ok=False)
    (output / "REQUEST.original.json").write_bytes(qraw)
    try:
        legacy_invocation = run_original(scopes, binder, q, reference_readers["original731"])
        legacy_raw = strict.read(legacy_invocation["report_path"])
        legacy = json.loads(legacy_raw)
        strict.need(legacy["status"] == "PASS_NATIVE_ACTUAL_TORCH_TYPED_CLASSIFY"
                    and legacy["cases"] == 731 and legacy["calls"] == legacy["success_calls"] == 2193
                    and legacy["error_calls"] == 0 and legacy["gradient_input_cases"] == 93
                    and legacy["inline_gradient_leaves"] == 36 and legacy["output_first_unary_calls"] == 9
                    and legacy["protocol_refusals"] == 36
                    and legacy["inherited_gradient_domain_refusals"] == 30
                    and legacy["allocation_refusals"] == 21,
                    "complete original numerical, graph, protocol and allocation populations")
        added = execute_added(scopes, cases, reference_readers["additional1068"], controls, binder, q, output / "additional1068")
        strict.need(reference_readers["original731"](Path(q["legacy_reference"]["directory"]))
                    == (legacy_samples, legacy_refs, legacy_reference), "whole original actual reference unchanged")
        strict.need(reference_readers["additional1068"](Path(q["added_reference"]["directory"]))
                    == (added_samples, added_refs, added_reference), "whole additive actual reference unchanged")
        strict.need(binder.bind(*cold_arguments) == initial_cold, "complete actual cold/source/binary unchanged")
        strict.need(strict.source_inputs(repository, manifest) == initial_sources
                    and strict.read(args.request) == qraw, "all complete comparison producers and request unchanged")
        strict.read(q["source_manifest"]["path"], q["source_manifest"])
        runtime.final_read(repository, strict, original_manifest, original_inputs)
        provenance_module.final_read(strict, provenance_proof)
        report = {"schema": "heptatorch.r54.smallint-classify.complete-native.v1",
            "status": "PASS_ORIGINAL731_AND_ADDITIONAL1068_NATIVE_ACTUAL_TORCH",
            "cases": legacy["cases"] + added["cases"], "calls": legacy["calls"] + added["calls"],
            "legacy": {"path": legacy_invocation["report_path"], **strict.pin(legacy_raw)},
            "additional": {"path": str(output / "additional1068/report.json"),
                           **strict.pin(strict.read(output / "additional1068/report.json"))},
            "plan": cases.plan, "original_invocation": legacy_invocation,
            "complete_additive_control_relations": control_proof,
            "original_source_inputs": original_inputs, "complete_source_inputs": initial_sources, "complete_reference_provenance": provenance_proof,
            "cold": initial_cold, "reference_endpoints": {k: q[k] for k in ("legacy_reference", "added_reference")},
            "actual_torch_comparison": True, "native_executed": True,
            "source_changed_during_run": False, "full_pytorch_rewrite_complete": False}
        strict.need(report["cases"] == 1799 and report["calls"] == 5397, "complete combined population")
        (output / "REPORT.json").write_bytes(enc(report))
        print(json.dumps({k: report[k] for k in ("status", "cases", "calls")}, sort_keys=True), flush=True)
    except BaseException:
        (output / "FAILURE.json").write_bytes(enc({"status": "FAIL_ACTUAL_SMALLINT_CLASSIFICATION",
            "traceback": traceback.format_exc(), "native_and_reference_qualification": None}))
        raise


if __name__ == "__main__":
    main()
