#!/usr/bin/env python3
"""Final complete typed3104 numerical, raw Owner, process, original-limit and private-reference readback."""
import argparse
import ast
import collections
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import sys
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_path = HERE / "native.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "a97ca46549e41131469339cffa7735a8cfde5f7b9d40afc52c954e99cc32fb77":
    raise ValueError("whole current typed3104 native producer")
_spec = importlib.util.spec_from_file_location("typed3104_complete_auxiliary_native", _path)
core_native = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), core_native.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("complete typed3104 native producer changed during import")
program = core_native.program
admission, need = program.admission, program.need
identity, canonical = core_native.identity, core_native.canonical
s, native, storage = program.s, program.original, program.original_replay.cas

STATUSES = {
    "native": "PASS_NATIVE_DIRECT_IEEE2462_TRIANGLE104_COMPLETE_LIFETIMES",
    "replay": "PASS_COMPLETE_DIRECT_IEEE2462_TRIANGLE104_PHYSICAL_READBACK",
}


def inventory(root):
    result = {}
    for path in sorted(root.rglob("*")):
        need(not path.is_symlink(), "no redirected numerical or physical evidence path")
        if path.is_file():
            result[path.relative_to(root).as_posix()] = identity(path)
    return result


def bind_stream(path, expected, inputs):
    path = Path(path).resolve(strict=True)
    actual = identity(path)
    need(actual == expected and (str(path) not in inputs.rows or inputs.rows[str(path)] == actual),
         "all streamed file bytes and every repeated original identity match")
    inputs.rows[str(path)] = actual
    return actual


def bind_inventory(root, expected, inputs):
    actual = inventory(root)
    need(actual == expected, "every original replayed file and full input census still match")
    for name, fact in expected.items():
        path = (root / name).resolve(strict=True)
        need(path.is_relative_to(root), "bounded entire evidence path")
        bind_stream(path, fact, inputs)
    return dict(files=len(actual), bytes=sum(row["bytes"] for row in actual.values()),
                complete_inventory_sha256=admission.sha(canonical(actual).encode()))


def final_case_stream(directory, recipes, actual_rows, report):
    path = directory / "cases.jsonl"
    before = identity(path)
    total = collections.Counter()
    batches = {index:"batch-"+format(batch,"04d")
               for batch,indices in enumerate(program.fixtures.session_plan()) for index in indices}
    with path.open("rb") as stream:
        for index, (row, observed) in enumerate(zip(recipes, actual_rows, strict=True)):
            raw = stream.readline()
            need(raw and raw.endswith(b"\n"), "one complete retained original native result per actual reference")
            value = json.loads(raw)
            need(raw == (canonical(value) + "\n").encode()
                 and value["id"] == row["id"] and value["index"] == index
                 and value["session"] == batches[index]
                 and value["recipe_sha256"] == program.fixtures.digest(row)
                 and value["actual_reference_row_sha256"] == program.digest(observed)
                 and value["status"] == "PASS",
                 "full canonical native result and exact fresh actual reference row identity")
            need([phase["label"] for phase in value["phases"]] == program.fixtures.phase_names(row)
                 and len(value["phases"]) == 16
                 and value["all84_descriptor_words_and_all8_tables_checked"] is True
                 and value["all_public_and_private_tensor_owners_reclaimed"] is True
                 and value["all_actual_response_bytes_retained_without_projection"] is True,
                 "every original complete physical lifetime and actual public response obligation")
            need(value["real_user_public_views_created"] is False
                 and value["original192_probe_qualification_transferred"] is False
                 and len(value["actual_direct_requests"]) == 8,
                 "all eight actual direct-only native call records are retained without an inserted public view")
            for position,request in enumerate(value["actual_direct_requests"]):
                command = request["command"]
                call = observed["outcome"]["backward"][position]["actual_call"]
                need(request["index"] == position and request["target_role"] == program.fixtures.result_name(row)
                     and request["seed_role"] == "seed"+str(row["seed_indices"][position])
                     and command == [row["backward_opcodes"][position],3,1,
                         request["actual_target_token"],request["actual_seed_token"],1,0,0]
                     and request["complete_observed_actual_call_sha256"] == program.digest(call),
                     "entire real target/seed/request trajectory binds every recorded native backward")
            refusals = value["noncontiguous_public_view_requests"]
            routes = [] if row["layout"] in ("contiguous_exact","contiguous_offset") else [
                (221,1,7,7),(218,1,1,9),(2300,1,11,7),(2300,1,7,7),(217,3,7,7),(221,3,7,7)]
            need(len(refusals) == len(routes),"exact separate public-view refusal population")
            geometry = program.geometry(row,row["input"])
            for request,route in zip(refusals,routes,strict=True):
                opcode,version,action,status = route
                packet = program.wire.packet([(opcode,version,action,request["actual_source_token"],
                                               program.wire.Payload(geometry),len(geometry),0,0)])
                need((request["opcode"],request["version"],request["action"],request["status"]) == route
                     and request["complete_geometry"] == admission.reference.byte_identity(geometry)
                     and request["complete_wire_packet"] == admission.reference.byte_identity(packet),
                     "every original public entry, precise error status and entire real geometry packet remains bound")
            total.update(value["counts"])
        need(stream.read() == b"", "no omitted or extra original native result")
    need(identity(path) == before and dict(sorted(total.items())) == report["counts"],
         "entire result bytes and all original count denominators match")
    return before


def supervise(suite, launch, reports, inputs, launcher, binary, candidate, reference):
    planned = launcher.stages(binary, candidate, reference, suite)
    need(len(planned) == len(launch["stages"]) == launch["planned_stages"] == 2,
         "both actual direct104 numerical/physical processes")
    records = {}
    for item, stage in zip(planned, launch["stages"], strict=True):
        name, file, args, timeout = item
        directory = suite / "processes" / name
        receipt = inputs.json(directory / "runner.json")
        full = [sys.executable, "-I", "-S", "-B", str(HERE / file), *args]
        need(stage["name"] == name and stage["argv"] == receipt["argv"] == full
             and stage["timeout_seconds"] == timeout and stage["actual_pid"] == receipt["pid"]
             and stage["actual_status"] == STATUSES[name]
             and stage["result"] == identity(suite / name / "report.json")
             and reports[name]["status"] == STATUSES[name],
             "actual original supervised entry, complete arguments, PID, status and whole result")
        need(admission.reference.completed(receipt, directory, inputs) == stage["receipt"],
             "every original process receipt, both EOFs, empty stderr and no unfinished descendant")
        records[name] = stage
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("binary","candidate","reference","suite","reference-custody","probe-custody",
                 "evidence","regression-reference","regression-suite","regression-custody",
                 "regression-budget","regression-qualification","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize,"unoptimized host Python -I -S -B")
    binary,candidate,reference,suite = [getattr(args,name).resolve(strict=True)
                                      for name in ("binary","candidate","reference","suite")]
    inputs = admission.reference.Inputs()
    build = admission.bind(binary,candidate)
    census = program.predicate_census(program)
    entry = program.predicates.assert_actual_module(sys.modules[__name__])
    launch = inputs.json(suite/"report.json")
    need(launch["status"] == "PASS_SUPERVISED_COMPLETE_DIRECT_IEEE2462_TRIANGLE104_AND_AUXILIARIES"
         and launch["build"] == launch["post_execution_build"] == build
         and launch["all_inputs_unchanged"] is True,
         "entire current actual16-child direct execution and complete pure replay")
    for path,fact in launch["complete_inputs"].items():
        bind_stream(path,fact,inputs)
    reports = {name:inputs.json(suite/name/"report.json") for name in STATUSES}
    for name,value in reports.items():
        need(value["status"] == STATUSES[name] and value["build"] == build,
             "every current gate binds exactly the same entire source, cold products and native image")
    launcher = admission.load(HERE/"launch.py","direct104_complete_actual_launch",
        "699c3b84e89123f4b0578e9d4664eb7b5c715b1c75b20a70d6affeba18ff1382")
    stage_receipts = supervise(suite,launch,reports,inputs,launcher,binary,candidate,reference)
    recipes = program.fixtures.cases()
    actual_rows,provenance = program.reader.read(reference,recipes)
    need(len(recipes) == len(actual_rows) == 104,"all96 new direct-only and eight original-input migration graphs")
    native,replay = reports["native"],reports["replay"]
    need(native["cases"] == replay["cases"] == 104
         and native["planned_sessions"] == replay["native_sessions"] == len(native["sessions"]) == 16
         and native["reference"] == replay["reference"] == provenance
         and native["post_execution_build"] == build
         and native["actual_predicates_before"] == native["actual_predicates_after"] == replay["actual_predicates"] == census
         and native["actual_entry_predicates_before"] == native["actual_entry_predicates_after"] ==
             replay["original_native_entry_predicates"] == program.predicates.assert_actual_module(core_native)
         and native["population_sha256"] == replay["population_sha256"] == program.fixtures.digest(recipes)
         and native["coverage"] == replay["coverage"] == program.fixtures.coverage(recipes)
         and native["counts"] == replay["counts"],
         "every entire numerical, physical, actual-CodeType and population obligation agrees")
    need(native["native_executed"] is True and native["actual_Torch_compared"] is True
         and replay["all_complete_original_frames_and_Owners_consumed"] is True
         and replay["all_raw16_values_layouts_Versions_lifetimes_and_controls_replayed"] is True
         and replay["native_executed_by_reader"] is False and replay["actual_Torch_executed_by_reader"] is False
         and replay["original_evidence_modified"] is False,
         "actual new execution and complete read-only physical replay retain separate custody")
    counts = native["counts"]
    need(counts["backwards"] == counts["new_typed_backwards"] == 832
         and counts["original221_backwards"] == 0 and counts["lifetime_phases"] == 1664
         and counts["clears"] == 104 and counts["gradients_published"] == 208
         and counts["old_domain_refusals"] == 208 and counts["original217_format_refusals"] == 104
         and counts["format_and_output_view_refusals"] == 240
         and counts["noncontiguous_public_view_refusals"] == 480
         and counts["actual_owner_byte_corruptions"] == 102 and counts["observer_corruption_phases"] == 2
         and counts["views_created"] == 0 and counts["triangles_created"] == 104
         and counts["private_identity_bridges_created"] == 104
         and counts["late_rollbacks"] == 1872 and counts["released_permission_refusals"] == 728
         and native["direct_only_cases"] == 96 and native["migration_companion_cases"] == 8
         and native["direct_only_backwards"] == 768 and native["migration_companion_backwards"] == 64
         and native["user_public_view_success_claimed"] is False
         and native["complete_old3104_regression_required_on_same_image"] is True,
         "complete separate direct/migration populations, raw16 calls, phases and every unchanged-domain atomic refusal")
    cases = final_case_stream(suite/"native",recipes,actual_rows,native)
    original_inventory = bind_inventory(suite/"native",replay["original_inventory"],inputs)
    need(replay["original_report"] == identity(suite/"native/report.json")
         and replay["complete_original_files"] == original_inventory["files"]
         and replay["complete_original_bytes"] == original_inventory["bytes"],
         "all native104 file bytes, full physical census and original result consumed")
    custody_path = args.reference_custody.resolve(strict=True)
    custody = inputs.json(custody_path)
    need(custody["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_TYPED_DIRECT_IEEE104_LIFECYCLE_REFERENCE"
         and custody["cases"] == 104 and custody["population_sha256"] == native["population_sha256"]
         and custody["counts"] == dict(success=104,error=0,backward_success=832,backward_error=0)
         and custody["reference"] == provenance and custody["lifecycle"] == program.fixtures.coverage(recipes)
         and custody["actual_torch_collected_by_bound_producer"] is True
         and custody["all_complete_inputs_unchanged"] is True
         and custody["actual_torch_executed_by_reader"] is False and custody["native_executed_by_reader"] is False
         and provenance["status"] == "PASS_COMPLETE_ACTUAL_TORCH_TYPED_DIRECT_IEEE104_LIFECYCLE_REFERENCE_READBACK"
         and provenance["actual_frozen_producer_sources_preserved"] is True
         and provenance["complete_current_source_controls"]["complete_current_operand_model_controls"]["exact_edits"] == 6
         and provenance["complete_current_source_controls"]["complete_original104_source_controls"]["whole_source_edits"] == 75
         and provenance["complete_current_mathematical_consumer"]
         and provenance["actual_current_model_CodeTypes"],
         "full new actual reference,7200 process receipt and every private interpreter/dependency/wheel custody predicate")
    for path,fact in custody["inputs"].items():
        bind_stream(path,fact,inputs)
    probe_path = args.probe_custody.resolve(strict=True)
    probe = inputs.json(probe_path)
    probe_module = program.fixtures.probe
    probe_code = program.predicates.assert_actual_module(probe_module)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    repeated_probe_path = args.output.with_name(args.output.stem+"-complete192-readback.json")
    need(not repeated_probe_path.exists() and repeated_probe_path != probe_path,
         "new pure192 readback preserves the immutable earlier actual evidence")
    probe_module.qualify(argparse.Namespace(evidence=args.evidence.resolve(strict=True),output=repeated_probe_path))
    need(inputs.json(repeated_probe_path) == probe
         and probe["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_TYPED_TRIANGLE_LAYOUT_OBSERVATION192"
         and probe["cases"] == 192 and probe["backwards"] == 1536
         and probe["native_executed"] is False and probe["native_qualified"] is False
         and probe["actual_torch_executed_by_reader"] is False
         and probe["all_complete_inputs_unchanged"] is True
         and probe["actual_process"]["executable"] == custody["process"]["executable"]
         and probe["actual_process"]["prefix"] == custody["process"]["prefix"],
         "all192 original public graphs and1536 actual observations re-read fully; their public-view outcomes do not transfer native support")
    for path,fact in probe["inputs"].items():
        bind_stream(path,fact,inputs)
    regression_module = admission.load(
        HERE.parent/"typed_triangle_direct_ieee_regression_v1/qualify.py",
        "directieee2462_complete_old3104_final_reader",
        "c9bc2188a5be3e852ba0f195a994e954929299e856ee0ece8583525aa3fb66a0")
    regression_code = program.predicates.assert_actual_module(regression_module)
    regression_args = argparse.Namespace(binary=binary,candidate=candidate,
        reference=args.regression_reference.resolve(strict=True),suite=args.regression_suite.resolve(strict=True),
        reference_custody=args.regression_custody.resolve(strict=True),
        reference_budget=args.regression_budget.resolve(strict=True))
    regression = regression_module.bind(regression_args,regression_module)
    need(regression == inputs.json(args.regression_qualification.resolve(strict=True))
         and regression["status"] == "PASS_COMPLETE_DIRECT_IEEE2462_TYPED_TRIANGLE3104_NATIVE_PHYSICAL_AND_RESOURCE_SCOPE"
         and regression["build"] == build and regression["cases"] == 3104 and regression["native_sessions"] == 194
         and regression["counts"]["backwards"] == 24832 and regression["counts"]["lifetime_phases"] == 49664
         and regression["resource_sessions"] == 12 and regression["resource_limits"] == [20<<20,128<<20]
         and regression["resource_allocation_failures"] == regression["resource_backward_recoveries"] == 96
         and regression["unmigrated_original_refusal_sessions"] == 4
         and regression["complete_eight_forward_migration_and104_direct_gate_required"] is True
         and regression["all_inputs_unchanged"] is True,
         "entire original3104 numerical/physical/7200 reference/12 resources/16 remaining refusals independently requalified on this identical2461 image")
    for path,fact in regression["complete_inputs"].items():
        bind_stream(path,fact,inputs)
    migrations = recipes[96:]
    original_four = program.fixtures.legacy_population()
    need(len(migrations) == 8 and all(
        row["category"] == "legacy-four-migration"
        and row["original_probe_recipe"] == original_four[index//2]
        and row["input"] == original_four[index//2]["root"]
        and row["seeds"] == [original_four[index//2]["seed"]]*2
        and row["compat_seed"] == original_four[index//2]["seed"]
        and row["triangles"] == [dict(name="triangle0",action=1+index%2,diagonal="0")]
        and row["backward_targets"] == ["result"]*8 and row["backward_versions"] == [3]*8
        for index,row in enumerate(migrations)),
         "all eight newly legal forwards use the exact four frozen original inputs, both real actions and complete new backward lifetimes")
    negative = inputs.json(regression_args.suite/"negative-native/report.json")
    need(negative["unsupported_domain_refusals"] == 16
         and negative["original_valid_forward_migrations"] == 8
         and negative["all16_unmigrated_original_requests_retained"] is True
         and negative["build"] == build,
         "every old request is accounted for explicitly as16 unchanged refusals or eight separately executed valid forward successors")
    need(admission.bind(binary,candidate) == build
         and program.predicate_census(program) == census
         and program.predicates.assert_actual_module(sys.modules[__name__]) == entry
         and program.reader.read(reference,recipes)[1] == provenance
         and program.predicates.assert_actual_module(probe_module) == probe_code
         and program.predicates.assert_actual_module(regression_module) == regression_code,
         "all complete current source/cold/binary, actual final readers and references remain unchanged")
    complete = inputs.recheck()
    result = dict(schema="heptatorch.typed-triangle-direct-ieee.complete104-and-original3104.v1",
        status="PASS_COMPLETE_DIRECT_IEEE2462_104_AND_ORIGINAL3104_PHYSICAL_RESOURCE_AND_DOMAIN_MIGRATION",
        build=build,direct_cases=96,migration_cases=8,new_cases=104,new_native_sessions=16,
        new_backwards=832,new_lifetime_phases=1664,new_counts=counts,
        original_cases=3104,original_native_sessions=194,original_backwards=24832,
        original_lifetime_phases=49664,resource_native_sessions=12,resource_limits=[20<<20,128<<20],
        resource_allocation_failures=96,resource_backward_recoveries=96,
        remaining_refusal_sessions=4,remaining_original_refusals=16,original_forward_migrations=8,
        noncontiguous_public_view_refusals=480,total_actual_native_children=226,
        original_probe_graphs=192,original_probe_backwards=1536,
        actual_direct_reference=provenance,complete_direct_private_custody=identity(custody_path),
        complete_original192_custody=identity(probe_path),complete_repeated192_readback=identity(repeated_probe_path),
        complete_original3104_qualification=identity(args.regression_qualification),
        complete_original3104_requalified=regression,actual_original_qualification_predicates=regression_code,
        full_new_native_case_stream=cases,complete_new_native_inventory=original_inventory,
        complete_new_physical_Owner_bytes_read=replay["complete_owner_bytes_read"],
        new_native_frames=native["frames"],new_native_owner_observations=native["owner_observations"],
        new_native_rollback_frames=native["rollback_frames"],new_actual_processes=stage_receipts,
        actual_predicates=census,actual_final_entry_predicates=entry,
        complete_inputs=complete,all_inputs_unchanged=True,native_executed_by_reader=False,Torch_executed_by_reader=False,
        native_public_noncontiguous_views_qualified=False,old_native_qualification_transferred=False,
        original192_qualification_transferred_as_native=False,whole_pytorch_contract_qualified=False,
        full_pytorch_rewrite_complete=False)
    core_native.dump(args.output,result)
    print(canonical({key:result[key] for key in ("status","new_cases","new_native_sessions","new_backwards",
        "original_cases","original_native_sessions","original_backwards","resource_native_sessions",
        "remaining_original_refusals","original_forward_migrations","noncontiguous_public_view_refusals",
        "total_actual_native_children","full_pytorch_rewrite_complete")}))


if __name__ == "__main__":
    main()
