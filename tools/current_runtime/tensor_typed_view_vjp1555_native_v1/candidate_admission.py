#!/usr/bin/env python3
"""Exact actual174c5/17cc3 source and cold admission, without executing the image."""
from pathlib import Path
import hashlib

import admission_io as io
import authority

need = io.need
SOURCE_SHA = "44145f8cca9d538aaa0c6772f94e184d564df6d45a0370a8ba3dbcd2b69b2a82"
BINARY_SHA = "960ba5c7a8083d3eed248a746c091e9f4c4823575b073cbd3e82fffe87b5f991"

def local(root, contract, name, inputs):
    return inputs.add(dict(path=str(root/name), **contract["files"][name]), body=True)

def inventory_set(planned, inventory, fixed):
    need(len(planned["rows"]) == planned["planned_preflight_input_count"] == 274
         and planned["planned_final_controller_input_count"] == 276, "original 274 to276 denominator")
    expected = {}
    for row in planned["rows"]:
        path = row["path"]
        need(path not in expected, "one complete fixed original input path")
        expected[path] = {key: row[key] for key in ("bytes", "sha256", "mode")}
    for row in (fixed["cold_files"]["build"], fixed["ELF"]):
        need(row["path"] not in expected, "only build and ELF are new cold inputs")
        expected[row["path"]] = {key: row[key] for key in ("bytes", "sha256", "mode")}
    need(type(inventory) is dict and inventory == expected and len(inventory) == 276,
         "exact complete 276-path identity set, not a minimum count")
    for path, row in inventory.items():
        io.pin(dict(path=path, **row))
    return expected

def build_semantics(build, own, admission, configuration, source_build, partition, fixed):
    need(fixed["schema"] == "heptatorch.typed-vjp1555.actual-candidate-binding.v1"
         and fixed["candidate"] == configuration["candidate"] == source_build["candidate"]
         and fixed["candidate"]["bytes"] == 5095294 and fixed["candidate"]["sha256"] == SOURCE_SHA,
         "same complete own1555 candidate throughout")
    need(configuration["functions"] == fixed["functions"] == 1555
         and source_build["functions"] == 1555 and configuration["output_directory"] == fixed["cold_directory"]
         and configuration["source_directory"] == fixed["source_directory"],
         "fixed own1555 paths and function count")
    need(partition == source_build["expected_manifest"], "whole original partition manifest")
    need(build["status"] == "PASS_NATIVE_BUILD_ONLY" and build["source_sha256"] == SOURCE_SHA
         and build["functions"] == build["complete_core_bodies_matched"] == 1555
         and build["units_planned"] == source_build["own_fresh_object_count"] == 30
         and len(build["units"]) == 30 and len(build["processes"]) == source_build["own_tool_processes"] == 31,
         "all own30 fresh objects and31 actual tool processes")
    for key in ("objects_reused", "result_executable_executed", "runtime_qualified",
                "torch_executed", "historical_runtime_executed", "full_pytorch_rewrite_complete"):
        need(build[key] is False, ("cold has no transferred numerical result", key))
    need(build["all_inputs_unchanged"] is True, "whole original build inputs survived")
    need(own["status"] == "PASS_OWN_TYPED_VJP1555_COLD_BUILD_ONLY"
         and own["source_sha256"] == SOURCE_SHA and own["source_bytes"] == 5095294
         and own["functions"] == 1555 and own["units"] == 30 and own["tool_processes"] == 31,
         "whole actual own-cold report")
    for key in ("objects_reused", "Tensor_executed", "Torch_executed", "full_upstream_contract_qualified"):
        need(own[key] is False, ("original own-cold scope", key))
    need(build["limits"] == source_build["limits"], "unchanged original builder limits")
    names = [row["name"] for row in partition["units"]]
    need(len(names) == len(set(names)) == 30 and all(name.isidentifier() for name in names)
         and [row["name"] for row in build["units"]] == names
         and [row["name"] for row in build["processes"][:30]] == names
         and set(build["module_dependencies"]) == set(names), "whole unit/process/dependency bijection")
    limits = build["limits"]
    for unit, process, original in zip(build["units"], build["processes"], partition["units"]):
        need(unit["source_sha256"] == process["input_sha256"] == original["sha256"]
             and type(unit["compiler_exit"]) is int and unit["compiler_exit"] == 0
             and unit["compiler_stderr_bytes"] == 0
             and unit["object_bytes"] == process["stdout_bytes"]
             and unit["object_sha256"] == process["stdout_sha256"], "complete original compiler source/output")
        need(0 < unit["object_bytes"] <= limits["object_bytes"]
             and unit["functions"] <= limits["functions"] and unit["blocks"] <= limits["blocks"]
             and unit["instructions"] <= limits["instructions"], "original per-object limits")
    for process in build["processes"]:
        need(process["started"] is True and type(process["exit_code"]) is int and process["exit_code"] == 0
             and process["stdout_EOF"] is True and process["stderr_EOF"] is True
             and process["stderr_bytes"] == 0
             and process["stderr_sha256"] == hashlib.sha256(b"").hexdigest(),
             "every complete original tool stream and exit")
    link = build["processes"][-1]
    need(link["name"] == "link" and build["link_exit"] == 0
         and link["stdout_sha256"] == build["native_sha256"] == own["native_sha256"] == BINARY_SHA
         and link["stdout_bytes"] == build["native_bytes"] == own["native_bytes"] == 6479872,
         "one actual linked own1555 image")
    need(build["native_bytes"] <= limits["link_bytes"]
         and build["manifest_sha256"] == configuration["actual_SOURCE"]["files"]["partition/manifest.json"]["sha256"]
         and build["blocks"] == partition["runtime"]["blocks"]
         and build["instructions"] == partition["runtime"]["instructions"], "whole source and link limits")
    stack = build["stack"]
    need(stack["maximum_path_bytes"] + stack["reserved_helper_and_startup_bytes"] == stack["required_stack_bytes"]
         and stack["reserved_helper_and_startup_bytes"] == 4096
         and stack["maximum_path_bytes"] <= limits["stack_path_bytes"]
         and stack["required_stack_bytes"] <= limits["stack_bytes"], "complete original stack accounting")
    need(admission["source_job"] == fixed["source_job"]
         and admission["source_sha256"] == SOURCE_SHA
         and admission["actual_SOURCE_units"] == 30 and admission["actual_expected_tool_processes"] == 31
         and admission["minimum_free_bytes"] == 16 * (1 << 30)
         and admission["free_bytes"] >= admission["minimum_free_bytes"]
         and admission["no_Tensor_execution"] is True and admission["no_native_qualification_transferred"] is True,
         "complete actual original admission and unchanged free-memory bound")
    source = fixed["source_directory"]
    expected_argv = ["--manifest", source+"/partition/manifest.json", "--source-root", source+"/partition",
        "--compiler", "/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler",
        "--linker", "/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker",
        "--output", fixed["cold_directory"]]
    need(admission["argv"] == expected_argv, "whole unchanged actual builder argv")
    return names

def admit(root, contract, inputs):
    root = Path(root)
    fixed = io.parse(local(root, contract, "candidate-binding.json", inputs))
    frozen = {}
    for name, expected in fixed["frozen_files"].items():
        raw = local(root, contract, name, inputs)
        need(io.identity(raw) == expected, ("complete original frozen candidate evidence", name))
        frozen[name] = raw
    def original(name):
        return frozen["evidence/candidate-"+name+".json"]
    planned = io.parse(original("cold-planned-inputs"))
    inventory = io.parse(original("cold-inventory"))
    expected = inventory_set(planned, inventory, fixed)
    for path, row in expected.items():
        inputs.add(dict(path=path, **row))
    local_roles = dict(build="evidence/candidate-cold-build.json", report="evidence/candidate-own-report.json",
        controller="evidence/candidate-cold-controller.py", configuration="evidence/candidate-cold-config.json",
        admission="evidence/candidate-cold-admission.json", inventory="evidence/candidate-cold-inventory.json")
    current_raw = {}
    for role, row in fixed["cold_files"].items():
        raw = inputs.add(row, body=True)
        need(raw == frozen[local_roles[role]], ("whole current cold body equals original", role))
        current_raw[role] = raw
    configuration = io.parse(current_raw["configuration"])
    need(configuration["actual_SOURCE"]["files"] == fixed["source_inputs"],
         "every original SOURCE physical binding unchanged")
    source_bodies = {}
    for role, row in fixed["source_inputs"].items():
        need(row["path"] in expected and expected[row["path"]] ==
             {key: row[key] for key in ("bytes", "sha256", "mode")}, "all SOURCE artifacts in exact276 inputs")
        if role in ("contract", "report", "authority", "source_intent", "source-build-contract.json",
                    "partition/manifest.json"):
            source_bodies[role] = inputs.add(row, body=True)
    need(source_bodies["authority"] == original("source-H"), "original SOURCE authority physical bytes")
    source_intent = io.parse(source_bodies["source_intent"])
    source_request = source_intent["request"]
    need(hashlib.sha256(io.canonical(source_request)).hexdigest() == fixed["source_request_canonical_sha256"],
         "the complete frozen actual SOURCE request")
    stdout, source_H = authority.admit(original("source-H"), source_request, fixed["source_job"])
    source_report = io.parse(source_bodies["report"])
    need(io.parse(stdout) == source_report, "whole original SOURCE stdout and physical report")
    need(source_report["schema"] == "heptatorch.typed-view-vjp1555.source-admission-result.v1"
         and source_report["status"] == "PASS_TYPED_VJP1555_COMPLETE_PARENT_INVERSE_FIXED_PARSER_PARTITION_AND14_SOURCE_IDENTITIES_ONLY"
         and source_report["functions"] == 1555 and source_report["partition_units"] == 30
         and source_report["source_files"] == 216 and source_report["source_local_inputs"] == 215
         and source_report["source_variants"] == source_report["typed_SSA_bodies"] == 14
         and source_report["source_identity_refusals"] == 28
         and source_report["captured_identity_positive_checks"] == 2
         and source_report["all_inputs_unchanged"] is True, "all actual1555 SOURCE denominators")
    need(set(source_report["outputs"]) == set(fixed["source_inputs"]) -
         {"contract", "report", "source_intent", "authority"}
         and all(source_report["outputs"][name] == fixed["source_inputs"][name]
                 for name in source_report["outputs"]), "all14 complete original SOURCE outputs")
    for key in ("native_executed", "Torch_executed", "reference_executed", "compiler_executed",
                "old_qualification_transferred"):
        need(source_report[key] is False, ("SOURCE-only actual boundary", key))
    hia_contract = io.parse(source_bodies["contract"])
    need(hia_contract["source_sha256"] == SOURCE_SHA and hia_contract["functions"] == 1555
         and len(hia_contract["local_inputs"]) == len(hia_contract["local_modes"]) == 215
         and set(hia_contract["local_inputs"]) == set(hia_contract["local_modes"]),
         "all215 original HIA package members")
    source_package = Path(fixed["source_package"])
    package_paths = {str(source_package/name) for name in hia_contract["local_inputs"]}
    package_paths.add(str(source_package/"source-contract.json"))
    need({path for path in expected if path.startswith(str(source_package)+"/")} == package_paths,
         "the same complete216 original HIA source population")
    for name, digest in hia_contract["local_inputs"].items():
        row = expected[str(source_package/name)]
        need(row["sha256"] == digest and row["mode"] == hia_contract["local_modes"][name],
             "all frozen local source SHA and modes")
    build = io.parse(current_raw["build"]); own = io.parse(current_raw["report"])
    admission = io.parse(current_raw["admission"])
    source_build = io.parse(original("source-build-contract"))
    need(source_bodies["source-build-contract.json"] == original("source-build-contract"),
         "whole actual source-build contract and original frozen body")
    partition = io.parse(source_bodies["partition/manifest.json"])
    names = build_semantics(build, own, admission, configuration, source_build, partition, fixed)
    need(own["build_sha256"] == io.identity(current_raw["build"])["sha256"]
         and own["configuration_sha256"] == io.identity(current_raw["configuration"])["sha256"]
         and admission["configuration_sha256"] == own["configuration_sha256"]
         and admission["controller_sha256"] == io.identity(current_raw["controller"])["sha256"],
         "complete physical cold cross-bindings")
    cold_intent = io.parse(original("cold-intent"))
    need(hashlib.sha256(io.canonical(cold_intent["request"])).hexdigest() == fixed["cold_request_canonical_sha256"],
         "the exact original cold request")
    cold_stdout, cold_H = authority.admit(original("cold-H"), cold_intent["request"], fixed["cold_job"])
    lines = cold_stdout.splitlines(keepends=True)
    need(len(lines) == 2 and all(line.endswith(b"\n") for line in lines)
         and io.parse(lines[1]) == own, "both complete original cold stdout records")
    builder_line = io.parse(lines[0])
    need(set(builder_line) == {"status", "source_sha256", "functions", "units_planned",
                              "native_sha256", "runtime_qualified"}
         and all(builder_line[key] == build[key] for key in builder_line),
         "all fields of the original builder stdout")
    need(len(build["inputs"]) == 36, "complete original36 builder inputs")
    toolkit = fixed["source_directory"]+"/portable/HeptaTorch"
    builder_paths = {fixed["source_directory"]+"/partition/manifest.json",
        fixed["source_directory"]+"/partition/runtime.hepta",
        toolkit+"/tools/current_runtime/tensor_rankn_unified1396_v2/build_portable.py",
        toolkit+"/tools/stack_budget/inspect_stack.py",
        "/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/stack-module-compiler",
        "/home/qq/heptatorch-cbbf7222-20261208/fixed858/inputs/generator-session-linker"}
    builder_paths.update(fixed["source_directory"]+"/partition/"+row["path"] for row in partition["units"])
    need(set(build["inputs"]) == builder_paths and all(
         row == {key: inventory[path][key] for key in ("bytes", "sha256")}
         for path, row in build["inputs"].items()), "same complete compiler/linker/source input set")
    objects = []
    for unit in build["units"]:
        row = dict(path=str(Path(fixed["cold_directory"])/(unit["name"]+".o")),
            bytes=unit["object_bytes"], sha256=unit["object_sha256"], mode=None)
        objects.append(inputs.add(row, observed_mode=True))
    need(len({row["path"] for row in objects}) == 30, "all30 whole actual object binaries read")
    binary = inputs.add(fixed["ELF"])
    need(binary["sha256"] == BINARY_SHA and binary["bytes"] == 6479872 and binary["mode"] == 0o500,
         "independent whole current linked image")
    source = inputs.records[fixed["source_inputs"]["aggregate.hepta"]["path"]]
    return dict(source=source, objects=objects, binary=binary,
        candidate_SOURCE=dict(original_H=source_H, report=fixed["source_inputs"]["report"],
            whole_source_inputs=216, current_full_SOURCE_files=18,
            root_closure=io.identity(original("source-root"))),
        candidate_cold=dict(original_H=cold_H, physical=fixed["cold_files"],
            complete_cold_inputs=276, builder_inputs=36, whole_objects=30, tool_processes=31,
            object_modes_observed_here_not_claimed_predeclared=True,
            root_closure=io.identity(original("cold-root"))),
        old_native_credit_transferred=False)
