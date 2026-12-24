#!/usr/bin/env python3
"""Two cold builds and the unchanged Owner probe for the isolated F64 noAD mean candidate."""

BUILD_AUTHORIZATION = None

import argparse
import collections
import struct
import subprocess
import time
import hashlib
import json
import os
from pathlib import Path
import sys
import traceback
import types

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
NATIVE = ROOT / "tools/current_runtime/main3908_unified_f64_mse_scalar_view44_native_v1"
_common = (NATIVE / "common.py").read_bytes()
if len(_common) != 5155 or hashlib.sha256(_common).hexdigest() != "3f5c43d2c271a51059d29fd159d96da68ab0730be966a6c5efd3e0b68b560605":
    raise ValueError("complete original native custody module")
C = types.ModuleType("nested_fixture_custody")
C.__file__ = str(NATIVE / "common.py")
exec(compile(_common, C.__file__, "exec", dont_inherit=True, optimize=0), C.__dict__)



def whole(raw):
    return dict(blob_sha=hashlib.sha1(b"blob " + str(len(raw)).encode() + b"\0" + raw).hexdigest(),
                bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def bind_current_build_authorization(I, fixture_raw, inputs, *, supervised_context=None):
    """Perform the whole current SOURCE gate for main or a later native consumer."""
    global BUILD_AUTHORIZATION
    C.need(type(I) is dict and type(fixture_raw) is bytes and C.decode(fixture_raw) == I,
           "one whole current common fixture for SOURCE authorization")
    activation_pin = I["dependencies"]["current_build_source_gate"]
    C.need(whole(inputs.bind(C.relative(ROOT, activation_pin["path"]), activation_pin)) ==
           {k:activation_pin[k] for k in ("blob_sha","bytes","sha256")},
           "whole current common build SOURCE gate")
    activation = inputs.module(C.relative(ROOT, activation_pin["path"]), activation_pin,
                               "current_common_build_source_admission")
    current = activation.require_current_source(ROOT, I, fixture_raw, supervised_context=supervised_context)
    C.need(BUILD_AUTHORIZATION is None or BUILD_AUTHORIZATION == current,
           "the complete current common build authorization cannot change")
    BUILD_AUTHORIZATION = current
    return current


def require_build_authorization():
    C.need(type(BUILD_AUTHORIZATION) is dict
           and BUILD_AUTHORIZATION.get("status") == "PASS_CURRENT_COMMON_BUILD_SOURCE_ADMISSION_ONLY"
           and BUILD_AUTHORIZATION.get("same_job_SOURCE_rechecked") is True
           and BUILD_AUTHORIZATION.get("build_tools_permission_only") is True
           and BUILD_AUTHORIZATION.get("native_application_executed") is False
           and BUILD_AUTHORIZATION.get("native_qualification_granted") is False
           and BUILD_AUTHORIZATION.get("numeric_qualification") is False
           and BUILD_AUTHORIZATION.get("full_PyTorch_qualification") is False,
           "current complete same-job SOURCE authorization required before build entry")


def admit_candidate(I, fixture_raw, source, base, native, inputs):
    require_build_authorization()
    def bind(pin):
        raw = inputs.bind(C.relative(ROOT, pin["path"]), pin)
        C.need(whole(raw) == {k:pin[k] for k in ("blob_sha","bytes","sha256")}, "fixed complete source identity")
        return raw
    def module(pin, name):
        bind(pin)
        return inputs.module(C.relative(ROOT, pin["path"]), pin, name)
    original = module(I["dependencies"]["original_native_build"], "nested_build_original_admission")
    baseline = original.source_admission(native, base, inputs)
    expected = C.decode(bind(I["source_construction"]))
    S = C.decode(bind(I["base_source"]))
    raw = inputs.bind(source / "report.json")
    prepared = C.decode(raw)
    C.need(prepared["schema"] == "heptatorch.public-logical-reductions.tracked-common.actual-source-preparation.v1"
           and prepared["status"] == "PASS_ACTUAL_LOGICAL_TRACKED_COMMON_OWNER_SOURCE_ONLY"
           and prepared["actual_CPython"] is True
           and prepared["actual_compiler"] is False and prepared["actual_native"] is False
           and prepared["actual_Torch"] is False and prepared["inherited_image_qualification"] is False
           and prepared["baseline_SOURCE"] == I["base_source"]
           and prepared["complete_baseline_admission"] == baseline
           and prepared["fixture_input"] == C.identity(fixture_raw)
           and prepared["current_build_source_authorization"] == BUILD_AUTHORIZATION
           and prepared["candidate_source"] == expected["candidate_source"]
           and prepared["source_population"] == expected["main"]
           and prepared["probe_population"] == expected["probe"]
           and prepared["component"] == I["candidate_component"]
           and prepared["whole_baseline_source_admission_preserved"] is True
           and prepared["original_Owner_unchanged"] is False
           and prepared["exact_owner_successor_verified"] is True
           and prepared["owner_component"] == I["owner_component"]
           and prepared["all63_predecessor_non_owner_units_unchanged"] is True
           and prepared["all_actual_call_counts_validated"] is True
           and prepared["actual_ELF_rows_received"] is False
           and prepared["complete_inputs_after"] == prepared["complete_inputs"]
           and "complete_failure" not in prepared,
           "whole actual isolated candidate SOURCE report; baseline grants no candidate image qualification")
    outputs = {}
    for role, pin in prepared["complete_saved_outputs"].items():
        data = inputs.bind(C.relative(source, pin["path"]), pin)
        C.need(whole(data) == {k:pin[k] for k in ("blob_sha","bytes","sha256")},
               "every complete candidate source output physically re-read")
        outputs[role] = data

    union_checker = module(I["dependencies"]["union_source_admission"], "union_actual_parent_readmission")
    union_routes = union_checker.verify_union(ROOT, I["union_source_inputs"], bind)
    C.need(union_routes == C.decode(outputs["union_parent_routes"])
           and union_routes["candidate_component"] == I["candidate_component"]
           and len(union_routes["whole_parent_routes"]) == 256
           and union_routes["candidate_owner_component"] == I["owner_component"]
           and union_routes["source_construction"] == I["source_construction"]
           and union_routes["exact_owner_successor_verified"] is True
           and union_routes["original_Owner_unchanged"] is False
           and union_routes["all63_non_owner_units_unchanged"] is True
           and union_routes["exact_c7_predecessor_verified"] is True
           and union_routes["exact_F64_metadata_domain_successor_verified"] is True
           and len(union_routes["complete_c7_to_metadata_unit_routes"]) == 64
           and union_routes["exact_F64_predecessor_verified"] is True
           and union_routes["exact_tracked_metadata_successor_verified"] is True
           and len(union_routes["complete_F64_to_tracked_unit_routes"]) == 64
           and union_routes["logical_source_fixture"] == I["logical_SOURCE_fixture"]
           and union_routes["logical_source_profile"] == I["logical_SOURCE_profile"]
           and union_routes["logical_report_boundary_source"] == I["logical_SOURCE_program"]
           and union_routes["complete_tracked_owner_probe_source"] == I["complete_owner_probe_file"],
           "whole four-parent core, c7 and F64 metadata Owner routes independently readmitted")
    B = module(I["dependencies"]["portable"], "nested_original_image16_portable")
    manifest = C.decode(outputs["manifest"])
    runtime, units, facts = B.check_sources(manifest, source, inputs.bind)
    C.need(whole(runtime) == expected["candidate_source"] and facts["functions"] == 4019
           and facts["units_planned"] == 64 and facts["global_exports"] == 4030,
           "whole independent candidate builder/source/body/ABI check")
    Q = module(I["dependencies"]["candidate_probe_composer"], "owner_successor_exact_probe_composer")
    adapter = types.SimpleNamespace(need=C.need, identity=C.identity)
    packing = dict(functions=256, blocks=2560, instructions=8192)
    records = [dict(name=e["name"], path=e["path"], raw=r, parsed=p) for e,r,p in units]
    graph = Q.check_global(B, records, adapter, packing, 32768)
    C.need(graph == C.decode(outputs["main_graph"])
           and graph["source_call_prediction"] == dict(all_calls=45478, external_calls=31889,
                strict_limit=32768, actual_ELF_rows_received=False),
           "entire freshly recomputed candidate source graph equals its actual SOURCE report")
    joint, parsed, inverse = Q.compose_sources(B, records[-1]["raw"], bind(S["probe"]), adapter)
    Q.check_inverse(joint, inverse, adapter)
    C.need(joint == outputs["owners_probe"] and inverse == C.decode(outputs["owner_probe_inverse"]),
           "whole original Owner/probe and complete inverse")
    variant = records[:-1] + [dict(name="owners_probe", path="qualification/owners_probe.hepta",
                                  raw=joint, parsed=parsed)]
    probe_graph = Q.check_global(B, variant, adapter, packing, 32768)
    C.need(probe_graph == C.decode(outputs["probe_graph"])
           and probe_graph["source_call_prediction"] == dict(all_calls=45486, external_calls=31896,
                strict_limit=32768, actual_ELF_rows_received=False),
           "entire fresh qualification graph and unchanged strict limit")
    spec = dict(candidate_source=expected["candidate_source"], candidate_manifest=C.identity(outputs["manifest"]),
                tools=I["native_tools"], owners_probe=C.identity(joint))
    admission = dict(schema="heptatorch.public-logical-reductions.tracked-common.actual-source-admission.v1",
                     status="PASS_CANDIDATE_SOURCE_ONLY", complete_report=whole(raw),
                     baseline=baseline, candidate_source=expected["candidate_source"],
                     native_qualification_granted=False,
                     union_component=I["candidate_component"],
                     union_source_inputs=I["union_source_inputs"],
                     owner_component=I["owner_component"], owner_source_input=I["owner_source_input"],
                     complete_unit_inputs=I["complete_unit_inputs"], exact_owner_successor_verified=True,
                     original_Owner_unchanged=False,
                     complete_union_parent_SOURCE=whole(C.encode(union_routes)))
    return spec, B, admission


def inspect_build(B, inspector, elf, spec, source, directory, inputs):
    manifest_raw = inputs.bind(source / "manifest.json", spec["candidate_manifest"])
    manifest = C.decode(manifest_raw)
    unused, units, source_facts = B.check_sources(manifest, source, inputs.bind)
    raw = inputs.bind(directory / "build.json")
    report = C.decode(raw)
    C.need(report["status"] == "PASS_NATIVE_BUILD_ONLY" and report["all_inputs_unchanged"] is True
           and report["functions"] == 4019 and report["units_planned"] == 64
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
    C.need(len(rows) == 64 and sum(row["ELF"]["actual_relocation_count"] for row in rows) == 31889 < 32768,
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
    require_build_authorization()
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
    global BUILD_AUTHORIZATION
    C.need(BUILD_AUTHORIZATION is None, "current complete build entry is used once")
    ap = argparse.ArgumentParser(allow_abbrev=False)
    ap.add_argument("--fixture-sha256", required=True)
    ap.add_argument("--active-native-sha256", required=True)
    for name in ("base-source", "source", "compiler", "session-linker", "runtime-linker",
                 "runtime-tool-report", "output"):
        ap.add_argument("--" + name, type=Path, required=True)
    ap.add_argument("--parent-context-record", type=Path, required=True)
    ap.add_argument("--parent-context-record-sha256", required=True)
    ap.add_argument("--parent-context-request", type=Path, required=True)
    ap.add_argument("--parent-context-request-sha256", required=True)
    a = ap.parse_args()
    inputs = C.Inputs()
    fixture_raw = inputs.bind(HERE / "fixture-input.json", a.fixture_sha256)
    I = C.decode(fixture_raw)
    C.need(I["schema"] == "heptatorch.public-logical-reductions.tracked-common.native-fixture-input.v1"
           and I["status"] == "PENDING_ACTUAL_SOURCE_AND_NATIVE", "fixed isolated native fixture")
    own = I["programs"]["build"]
    C.need(whole(inputs.bind(Path(__file__).resolve(), own))
           == {k:own[k] for k in ("blob_sha","bytes","sha256")}, "complete actual candidate build source")
    request_pin = I["dependencies"]["current_context_request"]
    request_raw = inputs.bind(C.relative(ROOT, request_pin["path"]), request_pin)
    C.need(whole(request_raw) == {k:request_pin[k] for k in ("blob_sha","bytes","sha256")},
           "entire fixed readonly current context request adapter")
    context_request = inputs.module(C.relative(ROOT, request_pin["path"]), request_pin,
                                    "common_build_actual_parent_request")
    supervised_pin, child_verification = context_request.request_from_arguments(
        a.parent_context_request, a.parent_context_request_sha256,
        a.parent_context_record, a.parent_context_record_sha256)
    C.need(child_verification["role"] == "common-build", "actual original supervised build child role")
    bind_current_build_authorization(I, fixture_raw, inputs, supervised_context=supervised_pin)
    require_build_authorization()
    baseline_native = C.contract(a.active_native_sha256, inputs)
    C.need(baseline_native["source_contract"] == I["base_source"] and baseline_native["tools"] == I["native_tools"],
           "baseline activation only authorizes its unchanged pinned tools")
    source, base = a.source.resolve(strict=True), a.base_source.resolve(strict=True)
    spec, B, admission = admit_candidate(I, fixture_raw, source, base, baseline_native, inputs)
    output = a.output.absolute()
    C.need(output.resolve() == output and not output.exists(), "fresh isolated two-cold build")
    output.mkdir(parents=True)
    report = dict(schema="heptatorch.public-logical-reductions.tracked-common.actual-build.v1", status="FAIL_NATIVE_BUILD",
                  fixture_input=C.identity(fixture_raw), source_qualification=admission,
                  candidate_source=spec["candidate_source"], native_application_executed=False,
                  historical_native_qualification_transferred=False, source_directory=str(source),
                  private_probe_preparation_processes=[], error=None,
                  current_build_source_authorization=BUILD_AUTHORIZATION,
                  current_supervised_context=dict(record=child_verification["shared"]["record"]["pin"],
                      request=supervised_pin, complete_child_verification=child_verification))
    primary = None
    try:
        def module(pin, name):
            raw = inputs.bind(C.relative(ROOT, pin["path"]), pin)
            C.need(whole(raw) == {k:pin[k] for k in ("blob_sha","bytes","sha256")}, "whole fixed build dependency")
            return inputs.module(C.relative(ROOT, pin["path"]), pin, name)
        inspector = module(I["dependencies"]["stack_inspector"], "nested_original_stack_inspector")
        elf = module(I["dependencies"]["elf"], "nested_original_ELF")
        compiler, session_linker = a.compiler.resolve(strict=True), a.session_linker.resolve(strict=True)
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
               "original independent HIASTKR1 image16 tool lineage")
        audits, object_sets = [], []
        for side in ("a", "b"):
            directory = output / "cold" / side
            result = B.main(["--manifest", str(source / "manifest.json"),
                "--source-root", str(source), "--compiler", str(compiler),
                "--linker", str(session_linker), "--output", str(directory)])
            C.need(result == 0, "complete new candidate cold build succeeded")
            audit, objects, units = inspect_build(B, inspector, elf, spec, source, directory, inputs)
            C.write(directory / "complete-ELF-stack.json", audit)
            audits.append(audit)
            object_sets.append(objects)
        C.need(audits[0]["image"] == audits[1]["image"] and object_sets[0] == object_sets[1],
               "two independent complete candidate cold outputs match")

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
        C.need(relocations == 31896 < 32768 and budget["maximum_path_bytes"] <= 8384512
               and budget["required_stack_bytes"] <= 8388608
               and budget["reserved_helper_and_startup_bytes"] == 4096,
               "candidate qualification64 actual ELF and unchanged original stack limits")
        objects = object_sets[0][:-1] + [joint_object]
        C.need(len(objects) == 64, "63 candidate cold objects plus the unchanged original joint Owner probe")
        request = b"HIASTKR1" + struct.pack("<3Q", 64, 5, 0) + b"probe"
        request += b"".join(struct.pack("<Q", len(obj)) + obj for obj in objects)
        probe, link_row = native("02-link-original-owner-probe", runtime_linker,
                                  request, output, 16777216, inputs)
        C.need(struct.unpack_from("<H", probe, 16)[0] == 2, "actual original owned-entry executable ELF")
        C.write_bytes(output / "entry-probe", probe, 0o500)
        C.write_bytes(output / "owners_probe.o", joint_object)

        child_after = context_request.verify_request(supervised_pin,
            record_path=str(a.parent_context_record), record_sha256=a.parent_context_record_sha256)
        C.need(context_request.load_bridge(ROOT, {name: row["pin"] for name, row in
            child_verification["shared"]["sources"].items()}).same_value(child_after, child_verification),
            "entire actual child and parent context unchanged after both64-unit cold builds")
        report["current_supervised_context"]["complete_child_verification_after"] = child_after
        C.need(bind_current_build_authorization(I, fixture_raw, inputs,
                                               supervised_context=supervised_pin) == BUILD_AUTHORIZATION,
               "whole current common SOURCE authorization unchanged after both cold builds")
        report.update(status="PASS_LOGICAL_TRACKED_COMMON_OWNER_TWO_COLD_AND_ORIGINAL_PROBE_PREPARATION",
                      cold=audits, actual_cold_processes=130, image=audits[0]["image"],
                      private_probe_preparation_processes=[compile_row, link_row],
                      private_probe=dict(source=C.identity(joint), object=C.identity(joint_object),
                                         image=C.identity(probe), actual_relocations=relocations,
                                         ELF=joint_ELF, stack=budget),
                      runtime_tool_report=C.identity(runtime_report_raw),
                      original_production_owners_unchanged=False,
                      exact_owner_successor_verified=True, owner_component=I["owner_component"],
                      all63_predecessor_non_owner_units_unchanged=True,
                      complete_inputs_after=inputs.recheck())
    except BaseException as error:
        primary = error
        report["error"] = traceback.format_exc()
        raise
    finally:
        report["complete_inputs"] = inputs.rows
        try:
            C.write(output / "result.json", report)
        except BaseException as error:
            if primary is not None:
                primary.add_note("complete native build terminal persistence also failed: " + repr(error))
            else:
                raise
    print(json.dumps(dict(status=report["status"], image=report["image"],
                          native_application_executed=False, actual_Torch=False), sort_keys=True))


if __name__ == "__main__":
    main()
