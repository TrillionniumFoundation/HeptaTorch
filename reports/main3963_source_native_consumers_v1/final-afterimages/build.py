#!/usr/bin/env python3
"""Two fresh original cold builds and a separate unchanged Owner/probe preparation."""
import argparse
import collections
import json
import os
import struct
import subprocess
import sys
import time
import traceback
import hashlib
from pathlib import Path
import types
HERE = Path(__file__).resolve().parent
_common = (HERE / "common.py").read_bytes()
if hashlib.sha256(_common).hexdigest() != "9184fa09a739373c8ab06fa8ca6b6896914a6c3a47fe0942aaf6672e2db8db7b":
    raise ValueError("complete state-copy common source")
C = types.ModuleType("state_copy_common")
C.__file__ = str(HERE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)


def source_admission(spec, source, inputs):
    C.need(spec["native_execution_enabled"] is True, "native execution explicitly disabled")
    q = spec["actual_source_qualification"]
    C.need(type(q) is dict and q.get("schema") == "heptatorch.unified3963.actual-source-qualification.v1"
           and q.get("status") == "PASS_COMPLETE_ACTUAL_SOURCE_REPORTS_ONLY"
           and type(q.get("publication")) is str and len(q["publication"]) == 40
           and type(q.get("source_publication")) is str and len(q["source_publication"]) == 40
           and q.get("candidate_source") == spec["candidate_source"]
           and q.get("native_qualification_granted") is False,
           "complete new3963 actual source qualification; no inherited image")
    source_contract = C.decode(inputs.bind(
        C.relative(C.ROOT,spec["source_contract"]["path"]),spec["source_contract"]))
    source_checker = inputs.module(C.relative(C.ROOT,spec["source_checker"]["path"]),
        spec["source_checker"],"unified3963_complete_two_layer_source_reader")
    source_checker.validate_contract(source_contract)
    prior = C.decode(inputs.bind(C.relative(C.ROOT, q["complete_source_report"]["path"]),
                                 q["complete_source_report"]))
    current_raw = inputs.bind(source / "source-check/source-report.json")
    current = C.decode(current_raw)
    control_names = ["old-source","old-population","native-enabled","old-image",
                     "relaxed-call-limit","missing-unit","duplicate-unit","changed-reconstruction"]
    for value in (prior, current):
        source_checker.validate_two_layer_source_report(value,source_contract)
        C.need(value["schema"] == "heptatorch.unified3963.actual-python-source.v1"
               and value["status"] == "PASS_COMPLETE3963_SOURCE_ONLY"
               and value["source"] == spec["candidate_source"]
               and value["actual_CPython_SOURCE"] is True
               and value["actual_compiler"] is False and value["actual_linker"] is False
               and value["actual_native"] is False and value["actual_Torch"] is False
               and value["native_image"] is None and value["actual_qualification_inherited"] is False
               and value["all_calls"] == 44529 and value["external_calls"] == 31933
               and value["native_definitions"] == 3991 and value["original_functions_bound"] == 35
               and value["whole_original_Owner_bound"] is True
               and value["new_packing_strategy"] == spec["packing_strategy"]
               and len(value["complete_new_unit_inverses"]) == 64
               and all(row["whole_inverse"] is True for row in value["complete_new_unit_inverses"])
               and len(value["complete_ordered_provider_ABIs"]) == 3974
               and len(value["complete_unit_metrics"]) == 64
               and value["complete_inputs_after"] == value["complete_inputs"],
               "whole actual own3963 source report and all failure/qualification predicates")
        C.need(value["complete_contract_controls"] == [
            dict(name=name,rejected=True,classification="SOURCE_DESCRIPTOR_CONTROL")
            for name in control_names], "all8 current SOURCE refusals; original ancestor controls remain separately bound")
    for field in ("complete_original_source_summary", "complete_unit_metrics", "original_builder",
                  "all_calls", "external_calls", "imports", "native_definitions",
                  "new_packing_strategy", "complete_new_unit_inverses",
                  "complete_ordered_provider_ABIs", "complete_probe_source_graph",
                  "complete_probe_source_inverse"):
        C.need(prior[field] == current[field], "entire prior/current source association: " + field)
    for field in ("complete_immediate_component_inverse","source_interface","complete_current_source_reconstruction",
                  "complete_structure_and_SSA","complete_typed_calls","complete_original_DFS",
                  "changed_original_functions","new_native_functions","complete_contract_controls"):
        C.need(prior[field] == current[field],"complete current3963 SOURCE association: " + field)
    a, b = prior["complete_parent3960_source"], current["complete_parent3960_source"]
    C.need(set(a) == set(b), "same complete ancestor wrapper fields")
    for field in a:
        if field not in ("complete_report","complete_report_identity"):
            C.need(a[field] == b[field],"complete original ancestor association: " + field)
    a, b = a["complete_report"], b["complete_report"]
    C.need(set(a) == set(b), "same complete original3960 report fields")
    for field in a:
        if field not in ("complete_inputs","complete_inputs_after"):
            C.need(a[field] == b[field],"entire original3960 source predicate: " + field)
    for field in ("complete_inputs","complete_inputs_after"):
        C.need({k:v["identity"] for k,v in a[field].items()} ==
               {k:v["identity"] for k,v in b[field].items()},
               "every whole ancestor input matches across independent SOURCE executions")
    prepared = C.decode(inputs.bind(source / "source.json"))
    C.need(prepared["schema"] == "heptatorch.unified3963.native-source-preparation.v1"
           and prepared["status"] == "PASS_COMPLETE3963_NATIVE_SOURCE_PREPARATION_ONLY"
           and prepared["source"] == spec["candidate_source"]
           and prepared["original_source_check"] == C.identity(current_raw)
           and prepared["packing_strategy"] == spec["packing_strategy"]
           and prepared["original_compiler_bounds_preserved"] is True
           and prepared["actual_native"] is False and prepared["native_image"] is None
           and prepared["old_image_qualification_transferred"] is False
           and prepared["complete_inputs_after"] == prepared["complete_inputs"],
           "complete current materialization and separate Owner/probe source")
    C.need(prepared["complete_immediate_component_inverse"] ==
           current["complete_immediate_component_inverse"]
           and prepared["complete_parent3960_source_report"] ==
               current["complete_parent3960_source"]["complete_report_identity"]
           and prepared["both_source_inverse_layers_completed"] is True,
           "current prepared materialization binds both complete inverse layers")
    C.need(prepared["complete_current_source_reconstruction"] ==
           current["complete_current_source_reconstruction"],
           "materialized whole source retains the exact current64-unit reconstruction")
    facts = C.decode(inputs.bind(source / "complete-source-facts.json", prepared["complete_source_facts"]))
    joint = C.decode(inputs.bind(source / "qualification/complete-source-facts.json",
                                 prepared["complete_qualification_facts"]))
    inputs.bind(source / "qualification/composition.json", prepared["complete_Owner_probe_inverse"])
    for rows, total, external in ((facts,44529,31933),(joint,44537,31940)):
        C.need(rows["source_call_prediction"] == dict(all_calls=total,external_calls=external,
                    strict_limit=32768,actual_ELF_rows_received=False)
               and len(rows["complete_unit_roster"]) == 64
               and rows["actual_objects_created"] == 0 and rows["actual_image"] is None,
               "complete actual source/provider/body facts, not an object qualification")
    return q


def inspect_build(B, inspector, elf, spec, source, directory, inputs):
    manifest_raw = inputs.bind(source / "manifest.json", spec["candidate_manifest"])
    manifest = C.decode(manifest_raw)
    unused, units, source_facts = B.check_sources(manifest, source, inputs.bind)
    raw = inputs.bind(directory / "build.json")
    report = C.decode(raw)
    C.need(report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["all_inputs_unchanged"] is True
           and report["functions"] == 3963 and report["units_planned"] == 64
           and report["source_sha256"] == spec["candidate_source"]["sha256"]
           and report["compiler_sha256"] == spec["tools"]["compiler"]["sha256"]
           and report["linker_sha256"] == spec["tools"]["session_linker"]["sha256"]
           and report["limits"] == B.LIMITS and len(report["processes"]) == 65,
           "complete original cold build report and unchanged process gate")
    objects, views, rows = [], [], []
    for ordinal, ((entry, unit_raw, parsed), built) in enumerate(zip(units, report["units"])):
        C.need(built["name"] == entry["name"] and built["source_sha256"] == C.identity(unit_raw)["sha256"],
               "ordered whole actual source/object association")
        obj = inputs.bind(directory / (entry["name"] + ".o"),
                          {"bytes": built["object_bytes"], "sha256": built["object_sha256"]})
        expected = collections.Counter(name.decode("ascii")
            for body in parsed["definitions"].values() for name in B.CALL.findall(body)
            if name.decode("ascii") in parsed["imports"])
        parsed_elf = elf.audit_object(obj, parsed, expected)
        view = inspector.inspect(unit_raw, obj)
        objects.append(obj); views.append(view)
        rows.append({"ordinal": ordinal, "name": entry["name"], "source": C.identity(unit_raw),
                     "object": C.identity(obj), "ELF": parsed_elf, "stack": view})
    C.need(len(rows) == 64 and sum(row["ELF"]["actual_relocation_count"] for row in rows) == 31933 < 32768,
           "all64 actual ELF populations and unchanged strict relocation limit")
    stack = inspector.longest(views)
    C.need(stack["maximum_path_bytes"] <= 8384512
           and stack["required_stack_bytes"] <= 8388608
           and stack["reserved_helper_and_startup_bytes"] == 4096,
           "original complete machine-stack budget")
    image = inputs.bind(directory / "heptatorch",
                         {"bytes": report["native_bytes"], "sha256": report["native_sha256"]})
    C.need(image[:6] == b"\x7fELF\x02\x01" and len(image) <= 16777216,
           "whole actual image16 ELF")
    return {"build": C.identity(raw), "source_facts": source_facts, "image": C.identity(image),
            "complete_objects": rows, "complete_stack": stack}, objects, units


def native(label, tool, raw, output, limit, inputs):
    directory = output / "probe-preparation" / label
    directory.mkdir(parents=True, exist_ok=False)
    tool_before = inputs.bind(tool)
    C.need(len(raw) <= 33554432, "complete bounded preparation request")
    C.write_bytes(directory / "request.bin", raw)
    row = {"name": label, "tool": C.identity(tool_before), "input": C.identity(raw),
           "argv": [str(tool)], "environment": {"PATH": ""}, "deadline_seconds": 120,
           "started": False, "stdout_EOF": False, "stderr_EOF": False, "exit_code": None}
    C.write(directory / "request.json", row)
    stdout = stderr = b""
    started = time.monotonic()
    try:
        process = subprocess.run([str(tool)], input=raw, capture_output=True,
                                 env={"PATH": ""}, cwd=output, timeout=120, check=False)
        stdout, stderr = process.stdout, process.stderr
        row.update(started=True, exit_code=process.returncode, stdout_EOF=True, stderr_EOF=True)
        C.need(process.returncode == 0 and stderr == b"" and len(stdout) <= limit
               and stdout[:6] == b"\x7fELF\x02\x01", "complete original native tool returned ELF")
        C.need(inputs.bind(tool) == tool_before, "native preparation tool unchanged")
        return stdout, row
    except subprocess.TimeoutExpired as error:
        stdout, stderr = error.stdout or b"", error.stderr or b""
        row.update(started=True, timed_out=True, error=traceback.format_exc())
        raise
    except BaseException:
        row["error"] = traceback.format_exc()
        raise
    finally:
        C.write_bytes(directory / "stdout.bin", stdout)
        C.write_bytes(directory / "stderr.bin", stderr)
        row.update(stdout=C.identity(stdout), stderr=C.identity(stderr),
                   elapsed_seconds=time.monotonic() - started)
        C.write(directory / "terminal.json", row)


def main():
    p = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("contract-sha256",):
        p.add_argument("--" + name, required=True)
    for name in ("source", "compiler", "session-linker", "runtime-linker", "runtime-tool-report", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    a = p.parse_args()
    inputs = C.Inputs()
    spec = C.contract(a.contract_sha256, inputs)
    source = a.source.resolve(strict=True)
    admission = source_admission(spec, source, inputs)
    output = a.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "fresh independent native build")
    output.mkdir(parents=True)
    report = {"schema": "heptatorch.unified3963.actual-build.v1", "status": "FAIL_NATIVE_BUILD",
              "source_qualification": admission, "candidate_source": spec["candidate_source"],
              "native_application_executed": False, "historical_native_qualification_transferred": False,
              "source_directory": str(source),
              "private_probe_preparation_processes": [], "error": None}
    try:
        B = inputs.module(HERE / "portable.py", spec["local_inputs"]["portable.py"], "state_copy_portable")
        inspector_pin = spec["dependencies"]["stack_inspector"]
        inspector = inputs.module(C.relative(C.ROOT, inspector_pin["path"]), inspector_pin,
                                  "state_copy_original_stack_inspector")
        elf = inputs.module(HERE / "elf.py", spec["local_inputs"]["elf.py"], "state_copy_original_ELF")
        compiler = a.compiler.resolve(strict=True)
        session_linker = a.session_linker.resolve(strict=True)
        runtime_linker = a.runtime_linker.resolve(strict=True)
        for tool, role in ((compiler, "compiler"), (session_linker, "session_linker"),
                           (runtime_linker, "runtime_linker")):
            inputs.bind(tool, spec["tools"][role])
        runtime_report_raw = inputs.bind(a.runtime_tool_report.resolve(strict=True))
        runtime_report = C.decode(runtime_report_raw)
        C.need(runtime_report["status"] == "PASS_LOCKED_NATIVE_RUNTIME_IMAGE16_BUILD"
               and runtime_report["native_identity_locked"] is True
               and runtime_report["native"] == spec["tools"]["runtime_linker"]
               and runtime_report["original_runtime_reproduced"] is True
               and runtime_report["complete_inputs_unchanged"] is True
               and len(runtime_report["processes"]) == 6,
               "original independent HIASTKR1 image16 tool lineage, not HIACGS01")
        audits, object_sets = [], []
        for side in ("a", "b"):
            directory = output / "cold" / side
            result = B.main(["--manifest", str(source / "manifest.json"),
                "--source-root", str(source), "--compiler", str(compiler),
                "--linker", str(session_linker), "--output", str(directory)])
            C.need(result == 0, "original cold build succeeded")
            audit, objects, units = inspect_build(B, inspector, elf, spec, source, directory, inputs)
            C.write(directory / "complete-ELF-stack.json", audit)
            audits.append(audit); object_sets.append(objects)
        C.need(audits[0]["image"] == audits[1]["image"]
               and object_sets[0] == object_sets[1], "two independent complete cold outputs match")
        joint = inputs.bind(source / "qualification/owners_probe.hepta", spec["owners_probe"])
        parsed = B.parse_source(joint, unit=True)
        joint_object, compile_row = native("01-compile-original-owner-probe", compiler,
                                           joint, output, 1048576, inputs)
        expected = collections.Counter(name.decode("ascii")
            for body in parsed["definitions"].values() for name in B.CALL.findall(body)
            if name.decode("ascii") in parsed["imports"])
        joint_ELF = elf.audit_object(joint_object, parsed, expected)
        joint_stack = inspector.inspect(joint, joint_object)
        views = [row["stack"] for row in audits[0]["complete_objects"][:-1]] + [joint_stack]
        budget = inspector.longest(views)
        relocations = sum(row["ELF"]["actual_relocation_count"]
                          for row in audits[0]["complete_objects"][:-1]) + joint_ELF["actual_relocation_count"]
        C.need(relocations == 31940 < 32768 and budget["maximum_path_bytes"] <= 8384512
               and budget["required_stack_bytes"] <= 8388608
               and budget["reserved_helper_and_startup_bytes"] == 4096,
               "qualification64 actual ELF and stack remain under original limits")
        objects = object_sets[0][:-1] + [joint_object]
        C.need(len(objects) == 64, "63 unchanged cold objects plus one joint qualification object")
        request = b"HIASTKR1" + struct.pack("<3Q", 64, 5, 0) + b"probe"
        request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
        probe, link_row = native("02-link-original-owner-probe", runtime_linker,
                                  request, output, 16777216, inputs)
        C.need(struct.unpack_from("<H", probe, 16)[0] == 2, "actual owned-entry executable ELF")
        C.write_bytes(output / "entry-probe", probe, 0o500)
        C.write_bytes(output / "owners_probe.o", joint_object)
        report.update(status="PASS_UNIFIED3963_TWO_COLD_AND_OWNED_ENTRY_PREPARATION",
                      cold=audits, actual_cold_processes=130, image=audits[0]["image"],
                      private_probe_preparation_processes=[compile_row, link_row],
                      private_probe={"source": C.identity(joint), "object": C.identity(joint_object),
                                     "image": C.identity(probe), "actual_relocations": relocations,
                                     "ELF": joint_ELF, "stack": budget},
                      runtime_tool_report=C.identity(runtime_report_raw),
                      original_production_owners_unchanged=True,
                      complete_inputs_after=inputs.recheck())
    except BaseException:
        report["error"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        C.write(output / "result.json", report)
    print(json.dumps({"status": report["status"], "image": report["image"],
                      "native_application_executed": False}, sort_keys=True))


if __name__ == "__main__":
    main()
