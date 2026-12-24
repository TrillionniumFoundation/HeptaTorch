#!/usr/bin/env python3
"""Two fresh combined53-module builds after the exact experimental71-file producer."""
import argparse
import contextlib
import hashlib
import json
import os
from pathlib import Path
import struct
import sys
import traceback
import types

PREFIX = "continuation/current_operator_inputs_union_v1/empty-page-reclaim-cold-workflow-v1/"
CORE_INPUT = {"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/input.json","blob_sha":"f3cf0ab802a5118393ce709b29a5aca54dc428b8","bytes":93170,"sha256":"bdcd53cba4fe0b385c93253ae487888f384ca72019704d6d027e0f7f61bd34e0"}
CORE_APPLY = {"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/apply_composition.py","blob_sha":"a1a464aaa2e2fa5659f19322154ff4c657f185fd","bytes":54180,"sha256":"07841833b073147e000528c4d04b6f269e82c523a17c0e901c4dccae516cb552"}
SOURCE_READER = {"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/source-workflow-v1/run_source.py","blob_sha":"574e03ec0acaff30710edb9d85c84b9a7a623ac1","bytes":55254,"sha256":"c3a7ef396093ab28acee5b2e75c06e5b21e4759f3b4888c9d4290fb33230e592"}
SOURCE_DRIVER = {"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/source-workflow-v1/phase_source.py","blob_sha":"267fa0d7f137dce51788d1b605e853ef7afe9abb","bytes":16226,"sha256":"2e4c8f144cd83efce83a1313aaf45eccfbe5bfe7dbb9cba281eb6e6ceefb04d5"}
SOURCE_WORKFLOW_INPUT = {"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/source-workflow-v1/workflow-input.json","blob_sha":"b5b8b2b1157c6b696a12dae5cb0b5343e6098f05","bytes":126501,"sha256":"32f81b1dd9a016456b974b09abcfc5430a8a8b5f14267d95d598a1e98cc2f9d8"}
ORIGINAL_CONTRACT = {"blob_sha":"8adae94bd83449453d4b1a5d626de087443f9568","bytes":70548,"path":"continuation/f64_normalization_saved24_output_alias_v1/original/CONTRACT.current4211.json","sha256":"fcae320c187f46bb260243b25645386998a0bd5f6fe144924f8033b075898c30"}
PRODUCTION_APPLY = {"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-source-v1/apply_repair.py","blob_sha":"86436db258a3a0a7a86503168a3e22ece181ea72","bytes":49094,"sha256":"deef727011aa15ee0d4d9e2fe46c0960c7069a944975f834aaf6590660f13534"}
PRODUCTION_INPUT = {"path":"continuation/current_operator_inputs_union_v1/empty-page-reclaim-source-v1/input.json","blob_sha":"fcdbf6d5bd4dad3694564ea100aa87b8bf425ea2","bytes":143555,"sha256":"3351e1e04f87a2b86e024e97808574de9dc5181e9e00d5b89a029363f7134333"}
PREDECESSOR_INPUT = {"path":"continuation/current_operator_inputs_union_v1/reachable-blocks-v1/cold-workflow-v1/cold-input.json","blob_sha":"fcb88b0cca1014e8d296236cfa968ba293716295","bytes":93177,"sha256":"7a277335d8b29dcc4aa0266b52a12a111ef4dcd3cab0076caaa9d1d96a32a6e0"}
STAGES = ("cold-a", "cold-b")
CURRENT_UNITS = ("scan3920v1_01", "scan3920v1_08", "scan3920v1_13",
                 "scan3920v1_14", "scan3920v1_22", "scan3920v1_28",
                 "public_backward_inputs_v1", "owners")


def bootstrap(args):
    root, path = Path(args.repository).absolute(), Path(args.input).absolute()
    raw = path.read_bytes()
    if hashlib.sha256(raw).hexdigest() != args.input_sha256:
        raise ValueError("whole caller-bound combined empty-page cold contract")
    J = json.loads(raw)
    program = root / CORE_APPLY["path"]
    body = program.read_bytes()
    actual = dict(blob_sha=hashlib.sha1(b"blob " + str(len(body)).encode() + b"\0" + body).hexdigest(),
                  bytes=len(body), sha256=hashlib.sha256(body).hexdigest())
    if actual != {key: CORE_APPLY[key] for key in actual}:
        raise ValueError("whole unchanged reachable4230 SOURCE producer")
    A = types.ModuleType("combined_empty_page_original_source_utilities")
    A.__file__ = str(program)
    exec(compile(body, str(program), "exec", dont_inherit=True, optimize=0), A.__dict__)
    custody = A.Custody()
    _, I, compiled = A.bind_input(root, root / CORE_INPUT["path"], CORE_INPUT["sha256"], custody)
    A.need(path == root / PREFIX / "cold-input.json" and Path.cwd() == root
           and J["schema"] == "heptatorch.operator-inputs-empty-page-reclaim.cold-input.v1"
           and A.same(A.decode(custody.read(path, limit=2 << 20)), J)
           and A.same(J["source_input"], CORE_INPUT)
           and A.same(J["programs"]["apply"], CORE_APPLY)
           and A.same(J["programs"]["source_reader"], SOURCE_READER)
           and A.same(J["programs"]["stage"], SOURCE_DRIVER)
           and A.same(J["source_workflow_input"], SOURCE_WORKFLOW_INPUT)
           and A.same(J["original_contract"], ORIGINAL_CONTRACT)
           and A.same(J["production_input"], PRODUCTION_INPUT)
           and A.same(J["programs"]["production"], PRODUCTION_APPLY)
           and A.same(J["predecessor_cold_input"], PREDECESSOR_INPUT),
           "exact frozen parent, explicit new71-file producer and new cold contract")
    files, python = {}, []
    for pin in J["files"]:
        A.need(type(pin) is dict and set(pin) == {"path", "blob_sha", "bytes", "sha256"}
               and type(pin["bytes"]) is int and pin["bytes"] >= 0 and pin["path"] not in files,
               "one complete typed cold dependency")
        data = custody.read(A.relative(root, pin["path"]), pin, 1 << 20)
        files[pin["path"]] = pin
        if pin["path"].endswith(".py"):
            compile(data, str(root / pin["path"]), "exec", dont_inherit=True, optimize=0)
            python.append(pin["path"])
    previous = A.decode(custody.read(root / PREDECESSOR_INPUT["path"], PREDECESSOR_INPUT, 1 << 20))
    PI = A.decode(custody.read(root / PRODUCTION_INPUT["path"], PRODUCTION_INPUT, 1 << 20))
    A.need(previous["file_count"] == 326 and previous["python_count"] == 169
           and previous["full_file_bytes"] == 19411067
           and A.same(previous["source_input"], CORE_INPUT)
           and PI["file_count"] == 334 and PI["python_count"] == 169
           and PI["full_file_bytes"] == 20739198
           and A.same(PI["programs"]["apply"], PRODUCTION_APPLY)
           and A.same(PI["fixed"]["parent_input"], CORE_INPUT)
           and A.same(PI["fixed"]["parent_program"], CORE_APPLY)
           and A.same(PI["fixed"]["parent_source_workflow_input"], SOURCE_WORKFLOW_INPUT),
           "complete frozen326 cold and334 experimental SOURCE input domains")
    expected = {}
    for pin in [*previous["files"], PREDECESSOR_INPUT, *PI["files"], PRODUCTION_INPUT,
                *J["programs"].values()]:
        A.need(pin["path"] not in expected or A.same(expected[pin["path"]], pin),
               "no complete original/new dependency identity conflict")
        expected[pin["path"]] = pin
    A.need(list(files) == sorted(files) and len(files) == J["file_count"]
           and len(python) == J["python_count"]
           and sum(pin["bytes"] for pin in files.values()) == J["full_file_bytes"]
           and A.same(files, expected)
           and all(A.same(files.get(pin["path"]), pin) for pin in I["files"]),
           "every complete fixed original and new Python body compiled")
    own = J["programs"]["cold"]
    A.need(root / own["path"] == Path(__file__).absolute(), "exact executing combined cold program")
    custody.read(Path(__file__).absolute(), own, 1 << 20)
    A.need(J["cold_count"] == 2 and J["units_each"] == 53
           and J["processes_each"] == 54 and J["products_each"] == 57
           and J["builder_seconds"] == 330 and J["tool_seconds"] == 120
           and J["production_run_seconds"] == J["production_read_seconds"] == 600
           and J["cold_outer_seconds"] == 2040
           and J["maximum_nested_child_seconds"] == 2 * 600 + 2 * 330 == 1860
           and J["complete_report_bytes"] == 64 << 20 and J["process_receipt_bytes"] == 4 << 20
           and J["output_tree_bytes"] == 1 << 30 and J["numeric_qualification"] is False
           and J["external_source_call_sites"] == PI["external_source_call_sites"]["after"] == 22463
           and J["unchanged_object_count"] == len(PI["future_unchanged_original_objects"]) == 45
           and J["changed_owner_units"] == list(CURRENT_UNITS)
           and A.same(J["candidate_runtime"], PI["after_runtime"])
           and A.same(J["runtime_counts"], PI["after_counts"])
           and J["known_GC_release_blocker_pending"] is True
           and J["experimental_GC_candidate"] is True
           and J["new_protocol_or_memory_tests_added"] is False
           and A.same(J["experimental_behavior_changes"], PI["experimental_behavior_changes"]),
           "unchanged outer2040 and tools; new SOURCE600+600 then two330 builds without numerical authority")
    custody.stable()
    return A, custody, root, J, I

def production_locations(A, root, repair):
    repair = Path(repair).absolute()
    scope = repair.parent
    A.need(repair == scope / "repair", "exact original506 production root")
    output = scope.parent / (scope.name + "-empty-page-source")
    A.need(output.parent == scope.parent and output != scope
           and not output.is_relative_to(scope) and not scope.is_relative_to(output)
           and not output.is_relative_to(root), "separate run-bound new86 output domain")
    return scope, output


def production_modules(A, custody, root, J):
    pin = J["programs"]["production"]
    P = A.load_module(custody.read(root / pin["path"], pin, 1 << 20),
                      root / pin["path"], "combined_empty_page_fixed_source71_producer")
    pcustody = P.Custody()
    proot, PI, ip = P.bind_input(root, root / PRODUCTION_INPUT["path"],
                                PRODUCTION_INPUT["sha256"], pcustody, P.__file__)
    A.need(proot == root and P.same(PI["programs"]["apply"], PRODUCTION_APPLY)
           and P.same(PI["fixed"]["parent_program"], CORE_APPLY)
           and P.same(PI["fixed"]["parent_input"], CORE_INPUT)
           and P.same(PI["after_runtime"], J["candidate_runtime"])
           and P.same(PI["after_counts"], J["runtime_counts"]),
           "new producer has its own exact input and complete334-file custody")
    return P, pcustody, PI, ip


def production_argv(root, parent_scope, output, mode):
    return [str(Path(sys.executable).resolve(strict=True)), "-I", "-S", "-B",
            str(root / PRODUCTION_APPLY["path"]), mode,
            "--repository", str(root), "--input", str(root / PRODUCTION_INPUT["path"]),
            "--input-sha256", PRODUCTION_INPUT["sha256"],
            "--parent-scope", str(parent_scope), "--output", str(output)]


def run_production(A, custody, root, J, repair, cold_output, report):
    parent_scope, output = production_locations(A, root, repair)
    A.need(cold_output == parent_scope / "cold" and not output.exists(),
           "fresh exact experimental SOURCE sibling and bounded cold output")
    modules = {}
    for key in ("phase_reader", "outer"):
        pin = J["programs"][key]
        modules[key] = A.load_module(custody.read(root / pin["path"], pin, 1 << 20),
                                    root / pin["path"], "new_source_original_" + key)
    R, S = modules["phase_reader"], modules["outer"]
    report["production_output"] = str(output)
    for mode in ("run", "read"):
        argv = production_argv(root, parent_scope, output, mode)
        directory = cold_output / ("production-" + mode)
        report["source_production_attempts"].append(
            dict(mode=mode, argv=argv, seconds=600, directory=str(directory)))
        A.need(not directory.exists(), "fresh independent new SOURCE supervisor directory")
        returned = S.supervise_parent(argv, directory, 600, cwd=str(root))
        frozen = A.decode(A.encode(returned))
        phase = R.stopped(A, custody, S, directory, argv, 600, frozen, {0}, True)
        report["source_production_phases"][mode] = phase


def source_state(A, custody, repository, I, repair, J):
    root = Path(repository)
    parent_scope, output = production_locations(A, root, repair)
    P, pcustody, PI, input_pin = production_modules(A, custody, root, J)
    complete = P.read_source_report(root, PI, input_pin, parent_scope, output, pcustody)
    complete = P.decode(P.encode(complete))
    value, source_pin = complete["value"], complete["report"]
    A.need(complete["status"] == P.READ_STATUS
           and value["schema"] == P.SOURCE_SCHEMA and value["status"] == P.SOURCE_STATUS
           and P.same(value["authority"], P.AUTHORITY)
           and complete["all86_output_files_whole_read"] is True
           and complete["original506_parent_outputs_whole_read"] is True
           and value["source_build_capacity_checks_complete"] is True
           and value["original506_parent_producer_and_frozen_suites_unchanged"] is True
           and value["protocol_inputs_or_stale_handle_tests_added"] is False
           and value["all_selected_bytes_and_nine_fields_unchanged"] is True,
           "whole new86 SOURCE plus independent original506 admission; no transferred native qualification")
    for path, fact in pcustody.files.items():
        custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        A.need(A.same(custody.files[path], fact), "entire new producer readback bytes and nine fields")
    raw = custody.read(output / "REPORT.json", source_pin, 64 << 20)
    A.need(raw == P.encode(value), "whole canonical new SOURCE report")
    modules = {}
    for key in ("phase_reader", "outer"):
        pin = J["programs"][key]
        modules[key] = A.load_module(custody.read(root / pin["path"], pin, 1 << 20),
                                    root / pin["path"], "combined_source_stopped_" + key)
    R, S = modules["phase_reader"], modules["outer"]
    phases = {}
    expected_stdout = dict(schema=complete["schema"], status=complete["status"],
        report=source_pin, source_files=71, client_files=14,
        summary=value["summary"], authority=P.AUTHORITY)
    for mode in ("run", "read"):
        argv = production_argv(root, parent_scope, output, mode)
        directory = parent_scope / "cold" / ("production-" + mode)
        saved = A.decode(custody.read(directory / "runner.json", limit=4 << 20))
        phases[mode] = R.stopped(A, custody, S, directory, argv, 600, saved, {0}, True)
        A.need(A.same(A.decode(custody.read(directory / "runner.stdout", limit=64 << 20)),
                      expected_stdout), "complete new SOURCE run/read stdout binds its exact full report")
    A.need(custody.read(parent_scope / "cold/production-run/runner.stdout", limit=64 << 20)
           == custody.read(parent_scope / "cold/production-read/runner.stdout", limit=64 << 20),
           "fresh SOURCE run and independent read stdout exactly equal")
    C = A.decode(custody.read(root / ORIGINAL_CONTRACT["path"], ORIGINAL_CONTRACT, 1 << 20))
    candidate, client = output / "candidate", output / "client14"
    proof = value["complete_structural_comparison"]
    parent_admission = value["scope"]["original506_source_admission"]
    context = parent_admission["actual_parent_context"]
    observed = S.source_parent_environment()
    A.need(context["original_parent_context"]["GITHUB_JOB"] == "operator-inputs-union-cold"
           and context["exact_existing_layout"]["architecture"] == "x86_64"
           and A.same(context["independently_observed_current_public_context"],
                      {key: observed[key] for key in context["original_parent_context"]})
           and set(observed) == {"PATH", "LANG", "LC_ALL"} | set(context["original_parent_context"])
           and os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
           "actual same x86 job and unchanged original parent layout; no context substitution")
    A.need(value["parent_scope"] == str(parent_scope)
           and value["parent_source"] == str(parent_scope / "repair/candidate")
           and value["candidate_source"] == str(candidate)
           and value["candidate_client14"] == str(client)
           and A.same(value["summary"]["source_sha256"], J["candidate_runtime"]["sha256"])
           and A.same({key: value["summary"][key] for key in J["runtime_counts"]}, J["runtime_counts"])
           and A.same(value["all14_limits"], C["limits"]) and len(C["limits"]) == 14
           and A.same(value["complete_unchanged_client14"], PI["candidate_client14"])
           and A.same(PI["candidate_client14"], I["final_client14"])
           and proof["changed_functions"] == ["ua2019_entry"]
           and proof["unchanged_functions"] == 4229 and proof["unchanged_unit_count"] == 52
           and proof["source_external_calls_before"] == 22398
           and proof["source_external_calls_after"] == 22463
           and proof["source_external_calls_delta"] == 65
           and A.same(proof["complete_original45_object_expectations"],
                      PI["future_unchanged_original_objects"])
           and all(A.same(pin, C["products"][name])
                   for name, pin in PI["future_unchanged_original_objects"].items()),
           "exact775 source, complete4230/53 proof, unchanged final14,45 originals and14 limits")
    actual = A.whole_tree(custody, candidate, value["after_source71"])
    A.whole_tree(custody, client, PI["candidate_client14"])
    manifest = A.decode(actual[A.MANIFEST])
    A.need(len(actual) == 71 and A.same(A.identity(actual[A.RUNTIME]), J["candidate_runtime"])
           and len(manifest["units"]) == 53
           and [row["name"] for row in manifest["units"]][-2:] == [I["new_unit"], "owners"],
           "complete final71 physical source and original53-unit order")
    changed = [row["name"] for row in manifest["units"]
               if row["name"] + ".o" not in PI["future_unchanged_original_objects"]]
    A.need(changed == list(CURRENT_UNITS) and len(changed) == 8,
           "exact eight changed/new sources leave45 original objects")
    source_files = {name: dict(path=str(output / name),
        **A.identity(custody.read(output / name, limit=64 << 20))) for name in A.inventory(output)}
    A.need(len(source_files) == 86, "complete new86 output closure remains isolated from old506")
    source_report = dict(
        after_source71=value["after_source71"], external_call_sites=22463,
        summary=value["summary"], runtime_counts=J["runtime_counts"],
        changed_owner_units=list(CURRENT_UNITS), unchanged_object_source_units=45,
        production_program=PRODUCTION_APPLY, production_input=PRODUCTION_INPUT,
        complete_production_report=source_pin,
        complete_production_readback_identity=P.identity(P.encode(complete)),
        complete86_source_output_pins=source_files,
        complete_new_source_phases=phases,
        complete_original506_parent_admission_identity=P.identity(P.encode(parent_admission)),
        original_parent_report=parent_admission["original_report"],
        original_parent_reader_identity=parent_admission["complete_reader_return_identity"],
        complete_original_source_phases=parent_admission["complete_stopped_parent_phases"],
        actual_context=context, original_contract=ORIGINAL_CONTRACT,
        original_parent_scope=str(parent_scope), new_source_output=str(output),
        public_client14=str(client), complete_final_public_client14=PI["candidate_client14"],
        same_job_fresh_run_and_read=True, complete506_source_outputs_verified=True,
        complete86_experimental_source_outputs_verified=True,
        all_old52_and53_cold_readers_unmodified=True,
        original64MiB_reports_and4MiB_receipts_unchanged=True,
        new_source600_each_within_original2040_cold_envelope=True,
        experimental_GC_candidate=True,
        experimental_behavior_changes=PI["experimental_behavior_changes"],
        known_GC_release_blocker_pending=True, compatibility_qualification=False,
        native_numeric_qualification=False, numeric_qualification=False,
        new_protocol_or_memory_tests_added=False)
    custody.stable()
    return C, candidate, client, source_report, source_pin

def run_process(A, custody, supervisor, argv, directory, seconds, cwd, allowed_exits, empty_stderr):
    directory.mkdir(mode=0o700)
    with (directory / "supervisor-mirror.stdout").open("x", encoding="utf-8") as mirror:
        with contextlib.redirect_stdout(mirror):
            returned = supervisor.execute(argv, directory, seconds, cwd=cwd, mirror_stderr=False)
    raw = custody.read(directory / "runner.json", limit=4 << 20)
    value = A.decode(raw)
    A.need(A.same(value, returned), "entire original supervisor return and saved receipt")
    A.need(value["argv"] == [str(x) for x in argv] and type(value["timeout_seconds"]) is int
           and value["timeout_seconds"] == seconds and value["started"] is True,
           "exact supervised command and original timeout")
    A.need(value["stdout_EOF"] is True and value["stderr_EOF"] is True
           and value["forced_cleanup"] is False and value["stderr_mirrored"] is False
           and not value.get("timed_out") and not value.get("execution_error")
           and not value["cleanup_errors"] and not value["terminated_process_groups"]
           and not value["running_descendants_after_cleanup"], "stopped complete child and exact cleanup")
    A.need(type(value["exit_code"]) is int and value["exit_code"] in allowed_exits,
           "original child exit rule")
    A.need(type(value["pid"]) is int and value["pid"] > 0
           and any(row["pid"] == value["pid"] and type(row["start_ticks"]) is int
                   for row in value["tracked_processes"]), "actual original runner incarnation")
    streams = {}
    for role in ("stdout", "stderr"):
        data = custody.read(directory / ("runner." + role),
            dict(bytes=value[role + "_bytes"], sha256=value[role + "_sha256"]), 64 << 20)
        streams[role] = dict(path=str(directory / ("runner." + role)), **A.identity(data))
    mirror_raw = custody.read(directory / "supervisor-mirror.stdout", limit=64 << 20)
    A.need(mirror_raw == custody.read(directory / "runner.stdout"), "complete original mirrored stdout")
    if empty_stderr:
        A.need(value["stderr_bytes"] == 0, "original empty stderr requirement")
    return dict(receipt=dict(path=str(directory / "runner.json"), **A.identity(raw)),
                value=value, complete_streams=streams)

def elf_header(A, raw, expected_kind):
    A.need(len(raw) >= 64 and raw[:6] == b"\x7fELF\x02\x01"
           and struct.unpack_from("<H", raw, 18)[0] == 62
           and struct.unpack_from("<H", raw, 16)[0] == expected_kind, "complete x86-64 ELF header")

def verify_cold(A, custody, C, candidate, directory, source_report, *, changed_units):
    B = A.decode(custody.read(directory / "build.json", limit=4 << 20))
    A.need(B["schema"] == "heptatorch.complete-runtime-build.v1"
           and B["status"] == "PASS_NATIVE_BUILD_ONLY" and B["objects_reused"] is False
           and B["all_inputs_unchanged"] is True and B["link_exit"] == 0,
           "actual fresh complete native build")
    for key in ("source_sha256", "functions", "blocks", "instructions", "units_planned",
                "complete_core_bodies_matched", "global_exports", "module_dependencies"):
        A.need(A.same(B[key], source_report["summary"][key]),
               "entire current SOURCE summary matches the actual builder report")
    A.need(C["build_counts"] == dict(complete_core_bodies_matched=4211, functions=4211, units_planned=52)
           and B["functions"] == B["complete_core_bodies_matched"] == 4230
           and B["units_planned"] == 53, "original4211/52 and new4230/53 scopes remain distinct")
    A.need(A.same(B["limits"], C["limits"]) and len(B["limits"]) == 14, "all14 unchanged limits")
    A.need(B["compiler_sha256"] == C["compiler"]["sha256"]
           and B["linker_sha256"] == C["linker"]["sha256"], "unchanged original toolchain")
    A.need(B["source_sha256"] == source_report["after_source71"][A.RUNTIME]["sha256"]
           and B["manifest_sha256"] == source_report["after_source71"][A.MANIFEST]["sha256"],
           "exact transformed aggregate and manifest")
    manifest_raw = custody.read(candidate / A.MANIFEST, source_report["after_source71"][A.MANIFEST])
    manifest = A.decode(manifest_raw)
    units = {u["name"]: u for u in B["units"]}
    A.need(len(units) == len(B["units"]) == 53
           and [u["name"] for u in B["units"]] == [u["name"] for u in manifest["units"]],
           "all53 units in the exact final manifest order")
    A.need(len(B["processes"]) == 54
           and [p["name"] for p in B["processes"]] == [u["name"] for u in manifest["units"]] + ["link"],
           "all54 complete original compiler and linker process records")
    for path, pin in B["inputs"].items():
        custody.read(Path(path), pin)
    products, objects, relocations = {}, {}, 0
    for p in B["processes"]:
        name = p["name"]
        A.need(p["started"] is True and p["exit_code"] == 0
               and p["stdout_EOF"] is True and p["stderr_EOF"] is True
               and not p.get("timed_out"), "all54 complete successful tool processes")
        ip = directory / ("link.request.bin" if name == "link" else name + ".hepta")
        op = directory / ("heptatorch" if name == "link" else name + ".o")
        data = custody.read(ip, dict(bytes=p["input_bytes"], sha256=p["input_sha256"]))
        image = custody.read(op, dict(bytes=p["stdout_bytes"], sha256=p["stdout_sha256"]))
        err = custody.read(directory / (name + ".stderr"),
                           dict(bytes=p["stderr_bytes"], sha256=p["stderr_sha256"]))
        A.need(not err, "all original tool stderr remains empty")
        elf_header(A, image, 2 if name == "link" else 1)
        products[op.name] = dict(path=str(op), **A.identity(image))
        if name == "link":
            A.need(len(image) <= C["limits"]["image_bytes"]
                   and B["native_bytes"] == len(image) and B["native_sha256"] == A.identity(image)["sha256"],
                   "whole observed native image and unchanged image cap")
            continue
        u = units[name]
        A.need(u["compiler_exit"] == 0 and u["compiler_stderr_bytes"] == 0
               and u["source_sha256"] == p["input_sha256"]
               and u["object_bytes"] == len(image) and u["object_sha256"] == A.identity(image)["sha256"],
               "complete unit process/object/source correspondence")
        expected_source = candidate / A.SOURCE_ROOT / "units" / (name + ".hepta")
        A.need(data == custody.read(expected_source), "exact whole compiler source input")
        A.need(len(image) <= C["limits"]["object_bytes"], "original object cap")
        if name not in changed_units:
            original = C["products"][name + ".o"]
            A.need(A.identity(image)["bytes"] == original["bytes"]
                   and A.identity(image)["sha256"] == original["sha256"], "all unchanged original object bytes")
        objects[name] = image
        offset = struct.unpack_from("<Q", image, 40)[0]
        entry_size, count = struct.unpack_from("<HH", image, 58)
        A.need(entry_size == 64 and 0 < count and offset + entry_size * count <= len(image),
               "complete ELF section table")
        for index in range(count):
            h = struct.unpack_from("<IIQQQQIIQQ", image, offset + index * entry_size)
            if h[1] == 4:
                A.need(h[9] == 24 and h[5] % 24 == 0 and h[4] + h[5] <= len(image),
                       "complete exact relocation table")
                relocations += h[5] // 24
    A.need(C["counts"]["external_calls"] == 22154
           and type(source_report["external_call_sites"]) is int
           and 0 < relocations == source_report["external_call_sites"] < 32768,
           "all current source external relocations equal actual physical ELF tables; original22154 retained separately")
    packet = b"HIACGS01" + struct.pack("<3Q", 53, 4, 0) + b"step"
    packet += b"".join(struct.pack("<Q", len(objects[u["name"]])) + objects[u["name"]]
                       for u in manifest["units"])
    A.need(len(packet) <= C["limits"]["link_bytes"]
           and custody.read(directory / "link.request.bin") == packet, "entire exact ordered link packet")
    A.need(custody.read(directory / "runtime.hepta") == custody.read(candidate / A.RUNTIME)
           and custody.read(directory / "manifest.json") == manifest_raw, "whole compiler aggregate and manifest")
    for name in ("link.request.bin", "runtime.hepta", "manifest.json"):
        raw = custody.read(directory / name)
        products[name] = dict(path=str(directory / name), **A.identity(raw))
    A.need(len(products) == 57, "all57 whole build products")
    for role, name in (("compiler", "stack-module-compiler"), ("linker", "stack-linker-session")):
        custody.read(directory / "toolchain" / name, C[role])
    A.need(B["stack"]["maximum_path_bytes"] <= C["limits"]["stack_path_bytes"],
           "original complete native stack bound")
    custody.stable()
    return dict(report=dict(path=str(directory / "build.json"), **A.identity(custody.read(directory / "build.json"))),
                products=products, original_counts=C["counts"],
                current_counts=dict(C["counts"], functions=4230, source_files=71, units=53,
                                    cold_processes=54, external_calls=source_report["external_call_sites"]),
                limits=C["limits"], stack=B["stack"],
                all54_started_exit_zero_full_streams=True, all_unchanged_objects_exact=True,
                unchanged_object_count=53 - len(changed_units),
                all_current_source_external_relocations_exact=True, all57_whole_products_read=True,
                native_qualification=False)

def all_output_files(A, custody, root):
    names = A.inventory(root)
    result, total = {}, 0
    for name in names:
        data = custody.read(root / name, limit=64 << 20)
        total += len(data)
        A.need(total <= 1 << 30, "new controller whole retained output budget")
        result[name] = dict(path=str(root / name), **A.identity(data))
    A.need(A.inventory(root) == names, "stable complete original output roster")
    return dict(files=result, file_count=len(result), bytes=total,
                controller_budget_bytes=1 << 30, controller_file_budget_bytes=64 << 20,
                original_worker_limits_unchanged=True)

def build_specs(A, C, source_report):
    A.need(C["counts"]["external_calls"] == 22154
           and source_report["external_call_sites"] == 22463
           and A.same(source_report["runtime_counts"], dict(functions=4230, blocks=43453, instructions=199759))
           and source_report["changed_owner_units"] == list(CURRENT_UNITS)
           and source_report["unchanged_object_source_units"] == 45
           and source_report["same_job_fresh_run_and_read"] is True
           and source_report["numeric_qualification"] is False,
           "exact combined experimental source71 compile-only scope")
    value = dict(after_source71=source_report["after_source71"], external_call_sites=22463,
                 summary=source_report["summary"])
    return {label: value for label in STAGES}


def compare_builds(A, custody, C, builds):
    A.need(len(builds) == 2 and [row["label"] for row in builds] == list(STAGES),
           "both fresh independent current union cold groups")
    left, right = [row["complete_build"] for row in builds]
    A.need(left["unchanged_object_count"] == right["unchanged_object_count"] == 45
           and set(left["products"]) == set(right["products"])
           and len(left["products"]) == 57
           and len([name for name in left["products"] if name.endswith(".o")]) == 53,
           "all45 unchanged original objects and both complete57-product rosters")
    for name in left["products"]:
        a, b = left["products"][name], right["products"][name]
        A.need(custody.read(Path(a["path"]), a) == custody.read(Path(b["path"]), b),
               "all57 entire products identical across independent backward inputs cold builds")
    A.need(A.same(left["stack"], right["stack"])
           and left["current_counts"]["external_calls"] == right["current_counts"]["external_calls"] == 22463
           and A.same(left["limits"], C["limits"]) and A.same(right["limits"], C["limits"]),
           "same complete stack analyses, exact physical22463 relocations and all original limits")
    return {row["label"]: row["complete_build"]["products"]["heptatorch"] for row in builds}


def read_complete(A, custody, root, J, I, output, stopped_module, outer):
    """Pure full two-cold read after all108 original tool processes stop."""
    output = Path(output).absolute()
    raw = custody.read(output / "REPORT.json", limit=64 << 20)
    report = A.decode(raw)
    A.need(report["schema"] == "heptatorch.operator-inputs-empty-page-reclaim.two-cold.v1"
           and report["status"] == "PASS_ACTUAL_EXPERIMENTAL_OPERATOR_INPUTS_EMPTY_PAGE_TWO_COLD_ONLY"
           and "error" not in report and "retention_error" not in report
           and "production_retention_error" not in report
           and report["actual_HIA_compilation"] is True
           and report["actual_native_application_executed"] is False
           and report["numeric_qualification"] is False
           and report["actual_Torch"] is False and report["full_PyTorch_qualification"] is False
           and report["known_GC_release_blocker_pending"] is True
           and report["experimental_GC_candidate"] is True
           and report["compatibility_qualification"] is False
           and report["new_protocol_or_memory_tests_added"] is False,
           "complete stopped two-cold success and compile-only authority")
    C, candidate, client, source_report, source_pin = source_state(
        A, custody, root, I, Path(report["repair"]), J)
    admission = A.encode(source_report)
    A.need(custody.read(output / "source-admission.json", report["source_admission"], 64 << 20) == admission
           and A.same(report["source_report"], source_pin)
           and A.same(report["source_summary"], source_report["summary"])
           and A.same(report["runtime_counts"], J["runtime_counts"]),
           "whole original506 plus new86 SOURCE run/read admission unchanged")
    A.need(A.same(report["source_production_phases"], source_report["complete_new_source_phases"])
           and A.same(report["source_production_attempts"], [dict(mode=mode,
                argv=production_argv(Path(root), Path(report["repair"]).parent,
                                     Path(source_report["new_source_output"]), mode),
                seconds=600, directory=str(output / ("production-" + mode)))
                for mode in ("run", "read")]),
           "both original600s new SOURCE phases are complete and independently stopped")
    specs = build_specs(A, C, source_report)
    executable = Path(sys.executable).resolve(strict=True)
    A.need(report["actual_interpreter"]["path"] == str(executable),
           "same exact original isolated interpreter")
    custody.read(executable, report["actual_interpreter"], 32 << 20)
    compiler, linker = Path(report["compiler"]), Path(report["linker"])
    custody.read(compiler, C["compiler"], 1 << 20)
    custody.read(linker, C["linker"], 1 << 20)
    builds = []
    A.need(type(report["cold_builds"]) is list and len(report["cold_builds"]) == 2,
           "both original complete build records")
    for saved, label in zip(report["cold_builds"], STAGES):
        directory = output / label
        value = verify_cold(A, custody, C, candidate, directory / "native",
                            specs[label], changed_units=CURRENT_UNITS)
        A.need(saved["label"] == label and saved["source"] == str(candidate)
               and A.same(saved["build_spec"], specs[label])
               and A.same(saved["complete_build"], value),
               "each full build rederived from every original current input and product")
        argv = [str(executable), "-I", "-B", "-S", str(candidate / A.BUILDER),
                "--manifest", str(candidate / A.MANIFEST), "--source-root", str(candidate / A.SOURCE_ROOT),
                "--compiler", str(compiler), "--linker", str(linker), "--output", str(directory / "native")]
        terminal = saved["outer_original_supervisor"]
        stored = A.decode(custody.read(directory / "supervisor/runner.json", limit=4 << 20))
        A.need(A.same(stored, terminal["value"]), "whole saved original builder receipt")
        checked = stopped_module.stopped(A, custody, outer, directory / "supervisor",
                                         argv, 330, stored, {0}, True)
        A.need(A.same(checked["receipt"], terminal["receipt"])
               and A.same(checked["complete_streams"], terminal["complete_streams"])
               and custody.read(directory / "supervisor/supervisor-mirror.stdout", limit=64 << 20)
                   == custody.read(directory / "supervisor/runner.stdout", limit=64 << 20),
               "all original builder streams, EOFs and exact stopped incarnations")
        builds.append(dict(label=label, source=str(candidate), build_spec=specs[label],
                           complete_build=value, outer_original_supervisor=terminal))
    images = compare_builds(A, custody, C, builds)
    A.need(A.same(images, report["observed_images"])
           and report["all108_processes_executed"] is True
           and report["all114_product_instances_read"] is True
           and report["all57_products_equal"] is True
           and report["all45_original_objects_exact_each"] is True
           and report["physical_relocations_each"] == 22463
           and report["all14_limits_unchanged"] is True
           and report["all_bound_bytes_and_nine_fields_unchanged"] is True,
           "complete current compilation, physical relocations and byte repeatability")
    tree = report["complete_output_tree_before_terminal_report"]
    A.need(set(A.inventory(output)) == set(tree["files"]) | {"REPORT.json"},
           "complete original cold output roster")
    total = 0
    for name, pin in tree["files"].items():
        A.need(pin["path"] == str(A.relative(output, name)), "literal full output path")
        total += len(custody.read(Path(pin["path"]), pin, 64 << 20))
    A.need(type(tree["file_count"]) is int and tree["file_count"] == len(tree["files"])
           and type(tree["bytes"]) is int and total == tree["bytes"] <= 1 << 30
           and tree["controller_budget_bytes"] == 1 << 30
           and tree["controller_file_budget_bytes"] == 64 << 20,
           "all complete original output bytes within unchanged budgets")
    for path, fact in report["complete_input_custody"].items():
        A.need(path == fact["path"], "original literal full custody path")
        custody.read(Path(path), fact["identity"], max(32 << 20, fact["identity"]["bytes"]))
        A.need(A.same(custody.files[path], fact), "all original bytes and nine physical fields unchanged")
    custody.stable()
    return dict(schema="heptatorch.operator-inputs-empty-page-reclaim.two-cold-readback.v1",
                status="PASS_COMPLETE_STOPPED_EXPERIMENTAL_OPERATOR_INPUTS_EMPTY_PAGE_TWO_COLD_ONLY",
                report=dict(path=str(output / "REPORT.json"), **A.identity(raw), value=report),
                complete_cold_builds=builds, observed_images=images, complete_output_tree=tree,
                complete_source_admission=report["source_admission"],
                whole_source_admission_recomputed_and_equal=True,
                all108_processes_stopped=True, all114_product_instances_read=True,
                all45_original_objects_exact_each=True, physical_relocations_each=22463,
                runtime=J["candidate_runtime"], runtime_counts=J["runtime_counts"],
                actual_HIA_compilation=True, actual_native_application_executed=False,
                actual_Torch=False, numeric_qualification=False, full_PyTorch_qualification=False,
                known_GC_release_blocker_pending=True, experimental_GC_candidate=True,
                compatibility_qualification=False, new_protocol_or_memory_tests_added=False,
                complete86_source_outputs_whole_read=True, complete506_parent_outputs_whole_read=True,
                experimental_behavior_changes=J["experimental_behavior_changes"])


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    for name in ("repository", "input", "input-sha256", "repair", "compiler", "linker", "output"):
        parser.add_argument("--" + name, required=True)
    args = parser.parse_args()
    A, custody, root, J, I = bootstrap(args)
    A.need(os.uname().sysname == "Linux" and os.uname().machine == "x86_64",
           "actual original x86-64 native toolchain host")
    output, repair = Path(args.output).absolute(), Path(args.repair).absolute()
    A.need(output == repair.parent / "cold", "exact cold output within original same-job scope")
    A.no_links(output.parent)
    A.need(not output.exists() and not output.is_symlink(), "fresh current union two-cold output")
    for path in (root, repair):
        A.need(output != path and output not in path.parents and path not in output.parents,
               "separate exact cold build outputs")
    output.mkdir(mode=0o700, parents=True)
    report = dict(schema="heptatorch.operator-inputs-empty-page-reclaim.two-cold.v1", status="RUNNING",
        repair=str(repair), cold_builds=[], builder_attempts=[],
        source_production_attempts=[], source_production_phases={},
        actual_HIA_compilation=False, actual_native_application_executed=False, actual_Torch=False,
        numeric_qualification=False, full_PyTorch_qualification=False,
        original_single_stage_deadlines_unchanged=True, historical_image_qualification_transferred=False,
        known_GC_release_blocker_pending=True, experimental_GC_candidate=True,
        experimental_behavior_changes=J["experimental_behavior_changes"],
        compatibility_qualification=False, new_protocol_or_memory_tests_added=False)
    exit_code = 1
    try:
        run_production(A, custody, root, J, repair, output, report)
        C, candidate, client, source_report, source_pin = source_state(A, custody, root, I, repair, J)
        specs = build_specs(A, C, source_report)
        compiler, linker = Path(args.compiler).absolute(), Path(args.linker).absolute()
        custody.read(compiler, C["compiler"], 1 << 20)
        custody.read(linker, C["linker"], 1 << 20)
        source_admission = A.put_complete_report(output / "source-admission.json", A.encode(source_report))
        report.update(compiler=str(compiler), linker=str(linker), source_report=source_pin,
                      source_summary=source_report["summary"], source_admission=source_admission,
                      runtime_counts=J["runtime_counts"],
                      candidate_runtime=J["candidate_runtime"])
        executable = Path(sys.executable).resolve(strict=True)
        report["actual_interpreter"] = dict(path=str(executable),
                                           **A.identity(custody.read(executable, limit=32 << 20)))
        pin = J["programs"]["supervisor"]
        supervisor = A.load_module(custody.read(root / pin["path"], pin, 1 << 20),
                                   root / pin["path"], "union_original_330s_supervisor")
        for label in STAGES:
            directory = output / label
            directory.mkdir(mode=0o700)
            argv = [str(executable), "-I", "-B", "-S", str(candidate / A.BUILDER),
                    "--manifest", str(candidate / A.MANIFEST), "--source-root", str(candidate / A.SOURCE_ROOT),
                    "--compiler", str(compiler), "--linker", str(linker), "--output", str(directory / "native")]
            report["builder_attempts"].append(dict(label=label, argv=argv, seconds=330))
            if report["actual_HIA_compilation"] is False:
                report["actual_HIA_compilation"] = None
            terminal = run_process(A, custody, supervisor, argv, directory / "supervisor",
                                   330, output, {0}, True)
            value = verify_cold(A, custody, C, candidate, directory / "native",
                                specs[label], changed_units=CURRENT_UNITS)
            report["actual_HIA_compilation"] = True
            report["cold_builds"].append(dict(label=label, source=str(candidate), build_spec=specs[label],
                                              complete_build=value, outer_original_supervisor=terminal))
        images = compare_builds(A, custody, C, report["cold_builds"])
        final = source_state(A, custody, root, I, repair, J)
        A.need(A.same(final[0], C) and final[1] == candidate and final[2] == client
               and A.same(final[3], source_report) and A.same(final[4], source_pin)
               and custody.read(output / "source-admission.json", source_admission, 64 << 20)
                   == A.encode(final[3]),
               "entire same-job original SOURCE and physical inputs unchanged after both cold builds")
        report.update(observed_images=images, all108_processes_executed=True,
                      all114_product_instances_read=True, all57_products_equal=True,
                      all45_original_objects_exact_each=True, physical_relocations_each=22463,
                      all14_limits_unchanged=True)
        report["complete_output_tree_before_terminal_report"] = all_output_files(A, custody, output)
        custody.stable()
        report["status"] = "PASS_ACTUAL_EXPERIMENTAL_OPERATOR_INPUTS_EMPTY_PAGE_TWO_COLD_ONLY"
        exit_code = 0
    except BaseException as error:
        report.update(status="FAIL_ACTUAL_EXPERIMENTAL_OPERATOR_INPUTS_EMPTY_PAGE_COLD_PRESERVED",
                      error=dict(type=type(error).__name__, message=str(error), traceback=traceback.format_exc()))
    finally:
        try:
            _, production_output = production_locations(A, root, repair)
            for name in ("REPORT.json", "FAILURE.json"):
                path = production_output / name
                if path.is_file():
                    raw = custody.read(path, limit=64 << 20)
                    report.setdefault("complete_production_originals", {})[name] = dict(
                        path=str(path), **A.identity(raw))
                    if name == "FAILURE.json":
                        failure = A.decode(raw)
                        report["original_production_failure"] = dict(
                            error_type=failure.get("error_type"), error=failure.get("error"),
                            traceback=failure.get("traceback"))
        except BaseException as error:
            report["production_retention_error"] = dict(
                type=type(error).__name__, message=str(error), traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_EXPERIMENTAL_OPERATOR_INPUTS_EMPTY_PAGE_COLD_PRODUCTION_RETENTION"
            exit_code = 1
        try:
            custody.stable()
            report["complete_input_custody"] = custody.files
            report["all_bound_bytes_and_nine_fields_unchanged"] = True
        except BaseException as error:
            report["retention_error"] = dict(type=type(error).__name__, message=str(error),
                                             traceback=traceback.format_exc())
            report["status"] = "FAIL_ACTUAL_EXPERIMENTAL_OPERATOR_INPUTS_EMPTY_PAGE_COLD_CUSTODY_PRESERVED"
            exit_code = 1
        pin = A.put_complete_report(output / "REPORT.json", A.encode(report))
        print(json.dumps(dict(status=report["status"], report=pin,
                              actual_HIA_compilation=report["actual_HIA_compilation"],
                              actual_native_application_executed=False, actual_Torch=False,
                              numeric_qualification=False, full_PyTorch_qualification=False),
                         sort_keys=True), flush=True)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
