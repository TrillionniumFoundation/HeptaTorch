#!/usr/bin/env python3
"""Require all four complete-session groups and every unchanged auxiliary gate; join all original3104 results."""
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

FIX_HERE = Path(__file__).resolve().parent
HERE = FIX_HERE.parent / "typed_triangle_scoped_complete2487_v1"
ROOT = HERE.parents[1]
_path = FIX_HERE / "native.py"
_raw = _path.read_bytes()
if hashlib.sha256(_raw).hexdigest() != "d39999b9082974f1f940419ed44bf2aef8f23f5a38648f627f011ea18b608807":
    raise ValueError("whole current typed3104 native producer")
_spec = importlib.util.spec_from_file_location("typed3104_complete_auxiliary_native", _path)
core_native = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), core_native.__dict__)
if _path.read_bytes() != _raw:
    raise ValueError("complete typed3104 native producer changed during import")
program = core_native.program
admission, need = core_native.admission, program.need
identity, canonical = core_native.identity, core_native.canonical
s, native, storage = program.s, program.original, program.original_replay.cas
groups = admission.load(FIX_HERE / "groups.py", "typed3104_whole_actual_session_group_join",
    "d8635ee9194e61987b6a4c49504dc18c885434cf8c70af16c494f1b6849db093")
binding, restored_custody = groups.binding, groups.custody

STATUSES = {
    "native": "PASS_COMPLETE_TYPED2877_NATIVE_SESSION_GROUP",
    "replay": "PASS_COMPLETE_TYPED2877_SESSION_GROUP_PHYSICAL_READBACK",
    "negative-native": "PASS_NATIVE_TYPED2877_NONCONTIGUOUS8_VALUES_AND_REFUSALS",
    "negative-replay": "PASS_COMPLETE_TYPED2877_NONCONTIGUOUS8_PHYSICAL_READBACK",
    "resources-native": "PASS_NATIVE_TYPED2877_RESOURCE12_COMPLETE_LIFETIMES",
    "resources-replay": "PASS_COMPLETE_TYPED2877_RESOURCE12_PHYSICAL_READBACK",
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
    with path.open("rb") as stream:
        for index, (row, observed) in enumerate(zip(recipes, actual_rows, strict=True)):
            raw = stream.readline()
            need(raw and raw.endswith(b"\n"), "one complete retained original native result per actual reference")
            value = json.loads(raw)
            need(raw == (canonical(value) + "\n").encode()
                 and value["id"] == row["id"] and value["index"] == index
                 and value["session"] == "batch-" + format(index // 16, "04d")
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
            total.update(value["counts"])
        need(stream.read() == b"", "no omitted or extra original native result")
    need(identity(path) == before and dict(sorted(total.items())) == report["counts"],
         "entire result bytes and all original count denominators match")
    return before


def supervise(suite, launch, reports, inputs, launcher, binary, candidate, reference, domain_reference):
    planned = launcher.stages(binary, candidate, reference, suite, domain_reference, "auxiliary")
    need(len(planned) == len(launch["stages"]) == launch["planned_stages"] == 4,
         "all four original actual auxiliary numerical/physical processes")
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
    for name in ("binary", "candidate", "reference", "domain-reference", "suite", "reference-custody",
                 "domain-custody", "reference-budget", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--group-suite", type=Path, action="append", required=True)
    parser.add_argument("--group-restoration", type=Path, action="append", required=True)
    parser.add_argument("--auxiliary-restoration", type=Path, required=True)
    parser.add_argument("--joined", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode
         and not sys.flags.optimize, "unoptimized host Python -I -S -B")
    binary, candidate, reference, suite = [getattr(args, name).resolve(strict=True)
                                          for name in ("binary", "candidate", "reference", "suite")]
    domain_reference = args.domain_reference.resolve(strict=True)
    inputs = admission.reference.Inputs()
    build = admission.bind(binary, candidate)
    census = program.predicate_census(program)
    entry = program.predicates.assert_actual_module(sys.modules[__name__])
    launch = inputs.json(suite / "report.json")
    auxiliary_outer = groups.outer_receipt(args.auxiliary_restoration,"join-auxiliary",inputs)
    groups.archive_file(suite / "report.json",auxiliary_outer,inputs)
    binding.require_local(launch["build"],launch["post_execution_build"])
    content = binding.require_same_content(launch["build"],build)
    need(launch["status"] == "PASS_SUPERVISED_COMPLETE_TYPED2877_ORIGINAL_AUXILIARIES"
         and launch["mode"] == "auxiliary" and launch["group"] is None
         and launch["complete_session_partition"] is None
         and launch["complete_build_content"] == content
         and launch["build_content_projection_scope"] == binding.scope()
         and launch["all_inputs_unchanged"] is True
         and launch["current_domain_actual_reference"] == str(domain_reference)
         and launch["original_supported_forward_requests_required"] == 8
         and launch["original_direct_refusals_required"] == 16
         and launch["companion_forward_requests_required"] == 8
         and launch["companion_refusals_required"] == 16
         and launch["historical24_refusal_qualification_transferred"] is False
         and launch["production_functions"] == 2877 and launch["production_source"] == admission.SOURCE
         and launch["schema"] == "heptatorch.scoped-main-typed-triangle.groups-supervised.v1"
         and launch["historical2492_prestate_identity_claimed"] is False
         and launch["frozen_first16_native_qualification_transferred"] is False
         and launch["frozen_auxiliary_native_qualification_transferred"] is False
         and launch["activation_record"] == list(groups.plan.ACTIVATION)
         and launch["main_session_activation_frames"] == launch["noncontiguous_v2_activation_frames"] == 0
         and launch["separate_resource_activation_frames"] == 12
         and launch["activation_frames_in_original_numerical_counters"] is False,
         "entire successful source-bound original auxiliary execution on its actual restored filesystem")
    for path, fact in launch["complete_inputs"].items():
        bind_stream(path, fact, inputs)
    reports = {name:inputs.json(suite / name / "report.json") for name in STATUSES
               if name not in ("native","replay")}
    for name, value in reports.items():
        binding.require_same_content(value["build"],build)
        need(value["status"] == STATUSES[name] and value["build"] == launch["build"],
             "each complete successful gate names the identical actual source, cold products and ELF")
    launcher = admission.load(FIX_HERE / "launch.py", "typed3104_entire_corrected_actual_launch_plan", "47ad393be70bced3eb37c673d1c1fe39541fc8c388158001ac4541aa24f9c80b")
    source_fix = launcher.fix_source.bind(inputs)
    actual_launcher = program.predicates.assert_actual_module(launcher)
    actual_source_guard = program.predicates.assert_actual_module(launcher.fix_source)
    need(launch["launcher_source_fix"] == source_fix
         and launch["actual_launcher_entry"] == actual_launcher
         and launch["actual_launcher_source_guard"] == actual_source_guard
         and launch["original_failed_run"] == 49723453428
         and launch["original_failure_reclassified"] is False,
         "whole actual corrected launcher, live CodeTypes and complete original source inverses")
    page_fix = launcher.page_source.check(inputs)
    actual_page_guard = program.predicates.assert_actual_module(launcher.page_source)
    need(launch["initial_page_source_fix"] == page_fix["complete_original_initial_page_source"]
         and launch["actual_initial_page_source_guard"] == page_fix["complete_original_initial_page_guard_CodeTypes"]
         and launch["canonical_leaf_source_fix"] == page_fix["complete_original_canonical_source"]
         and launch["actual_canonical_leaf_source_guard"] == page_fix["complete_original_canonical_guard_CodeTypes"]
         and launch["scoped_positive64_source_fix"] == page_fix["complete_original_scoped_source"]
         and launch["actual_scoped_positive64_source_guard"] ==
             page_fix["complete_original_scoped_guard_CodeTypes"]
         and launch["scoped_complete2487_source_fix"] == page_fix
         and launch["actual_scoped_complete2487_source_guard"] == actual_page_guard
         and launch["latest_original_positive64_failed_run"] == 49957146730
         and launch["latest_original_positive64_failure_reclassified"] is False
         and launch["scoped_positive64_failed_run"] == 49912204253
         and launch["scoped_positive64_failure_reclassified"] is False
         and launch["separate_parent88_and_boundary_controls_required"] is True
         and launch["canonical_leaf_failed_run"] == 49804650246
         and launch["canonical_leaf_diagnostic_run"] == 49854344872
         and launch["canonical_leaf_failure_reclassified"] is False
         and launch["initial_page_failed_run"] == 49744537836
         and launch["initial_page_failure_reclassified"] is False
         and launch["native_HIA_changed"] is True,
         "whole unused-first-page source correction and actual code graph are bound to this new execution")
    own_ledger = inputs.json(FIX_HERE / "source-edits.json")
    own_source = admission.load(FIX_HERE / "check.py", "typed2877_complete_final_session_receiving_guard",
        own_ledger["current_files"]["check.py"]["sha256"])
    own_proof = own_source.source_check(own_source)
    need(own_proof["native_execution_activation"]["enabled"] is True,
         "a source-only held package cannot promote manually supplied numerical receipts")
    own_code = program.predicates.assert_actual_module(own_source)
    need(launch["complete_receiving_source"] == own_proof
         and launch["actual_receiving_guard_CodeTypes"] == own_code,
         "whole current receiving source and actual guard predicates match every producer")
    current_manifest = args.output.parent / "joined-current-private-manifest.json"
    restored_custody.prepare_manifest(Path(launch["private_prefix"]),
        Path(launch["evidence_root"]) / "private-copy-manifest.json",current_manifest)
    private_before = restored_custody.bind(Path(launch["private_prefix"]),Path(launch["evidence_root"]),
        args.auxiliary_restoration,"join-auxiliary",current_manifest)
    stage_receipts = supervise(suite, launch, reports, inputs, launcher, binary, candidate, reference, domain_reference)
    recipes = program.fixtures.cases()
    actual_rows, provenance = program.reader.read(reference, recipes)
    need(len(recipes) == len(actual_rows) == 3104, "entire actual raw16 reference population")
    aggregate = groups.bind(args.group_suite,args.group_restoration,launch,auxiliary_outer,
        binary,candidate,reference,domain_reference,build,provenance,inputs,args.joined)
    native,replay = aggregate["native"],aggregate["replay"]
    need(native["cases"] == replay["cases"] == 3104
         and native["planned_sessions"] == replay["native_sessions"] == len(native["sessions"]) == 194
         and native["explicit_activation_frames"] == replay["explicit_activation_frames"] ==
             aggregate["main_session_activation_frames"] == 194
         and aggregate["activation_record"] == list(groups.plan.ACTIVATION)
         and aggregate["activation_frames_in_original_numerical_counters"] is False
         and native["reference"] == replay["reference"] == provenance
         and aggregate["all_original_group_physical_builds_bound"] is True
         and aggregate["schema"] == "heptatorch.scoped-main-typed-triangle.groups-join.v1"
         and aggregate["production_functions"] == 2877
         and aggregate["production_source"] == admission.SOURCE
         and aggregate["historical2492_prestate_identity_claimed"] is False
         and aggregate["old_native_qualification_transferred"] is False
         and native["actual_predicates_before"] == native["actual_predicates_after"] ==
             replay["actual_predicates"] == census
         and native["actual_entry_predicates_before"] == native["actual_entry_predicates_after"] ==
             replay["original_native_entry_predicates"] == program.predicates.assert_actual_module(core_native)
         and native["population_sha256"] == replay["population_sha256"] == program.fixtures.digest(recipes)
         and native["coverage"] == replay["coverage"] == program.fixtures.coverage(recipes)
         and native["counts"] == replay["counts"],
         "every complete numerical, actual-source, actual-CodeType and original population predicate")
    need(native["native_executed"] is True and native["actual_Torch_compared"] is True
         and replay["all_complete_original_frames_and_Owners_consumed"] is True
         and replay["all_raw16_values_layouts_Versions_lifetimes_and_controls_replayed"] is True
         and replay["native_executed_by_reader"] is False
         and replay["actual_Torch_executed_by_reader"] is False
         and replay["original_evidence_modified"] is False,
         "actual native execution and complete pure physical replay retain their separate provenance")
    counts = native["counts"]
    need(counts["backwards"] == 24832 and counts["new_typed_backwards"] == 18624
         and counts["original221_backwards"] == 6208 and counts["lifetime_phases"] == 49664
         and counts["clears"] == 3104 and counts["gradients_published"] == 6208
         and counts["old_domain_refusals"] == 6208 and counts["original217_format_refusals"] == 3104
         and counts["format_and_output_view_refusals"] == 2910
         and counts["actual_owner_byte_corruptions"] == 102 and counts["observer_corruption_phases"] == 2,
         "all original complete mathematical, physical and refusal denominators")
    cases = final_case_stream(args.joined, recipes, actual_rows, native)
    need(cases == aggregate["joined_actual_case_stream"],
         "entire reassembled stream consists of all3104 unmodified actual native result lines")
    native_inventory = aggregate["complete_native_inventories"]


    auxiliary = {}
    for family, count, expected_status in (
            ("negative", 8, "current_noncontiguous_domain"),
            ("resources", 12, "resource_allocation_failures")):
        old, readback = reports[family + "-native"], reports[family + "-replay"]
        need(old["cases"] == readback["cases"] == count
             and old["native_executed"] is True and readback["native_executed"] is False
             and readback["native_executed_by_reader"] is False
             and old["build"] == old["post_execution_build"] ==
                 readback["build"] == readback["post_execution_build"] == launch["build"]
             and old["population"] == readback["population"]
             and old["outcomes"] == readback["outcomes"]
             and old["sessions"] == readback["sessions"]
             and old["actual_predicates_before"] == old["actual_predicates_after"] ==
                 readback["actual_predicates_before"] == readback["actual_predicates_after"],
             "every complete auxiliary numerical/physical result, exact real child and actual predicate")
        filename = family + ".py"
        expected_sha = "f99c2030ae6488de17761fb198c6ba37cec8604388ac0780e059d6aaa9327bda" if family == "negative" else "508c35a749307008c963e553ec1f7b4827ecd90b21eef4b037523878bc5b4a88"
        module = admission.load(FIX_HERE / filename, "typed3104_complete_final_" + family, expected_sha)
        current_census = (module.entry_census(module) if family == "negative" else
            dict(program=module.program.predicate_census(module.program),
                 core_native=module.program.predicates.assert_actual_module(module.core_native),
                 **{family:module.program.predicates.assert_actual_module(module)}))
        need(current_census == old["actual_predicates_before"],
             "all19 fields of every original actual auxiliary callable still equal complete source")
        if family == "negative":
            need(old["schema"] == readback["schema"] == "heptatorch.scoped-main-typed-triangle.groups-auxiliary-domain.v1"
                 and old["explicit_activation_frames"] == readback["explicit_activation_frames"] == 0
                 and old["unchanged_v2_domain_sessions_unactivated"] is
                     readback["unchanged_v2_domain_sessions_unactivated"] is True,
                 "all eight original noncontiguous v2 sessions run without the explicit legacy activation")
            domain_module = module
            domain_recipes = module.domain_fixtures.cases()
            domain_rows, domain_provenance = module.domain_reader.read(domain_reference,domain_recipes)
            need(old["population"] == domain_recipes and len(domain_rows) == 8
                 and [row["original"] for row in domain_recipes[:4]] == module.population()
                 and old["reference"] == readback["reference"] == domain_provenance
                 and old["coverage"] == readback["coverage"] == module.domain_fixtures.coverage(domain_recipes)
                 and old["counts"] == readback["counts"]
                 and old["complete_current_domain_observer"] ==
                     readback["complete_current_domain_observer"] == module.domain_memory()[1],
                 "all original inputs, nonuniform companions, complete independent observations and current physical decoder")
            required = dict(original_inputs=4,nonuniform_companion_inputs=4,
                original_supported_forward_requests=8,original_unsupported_domain_refusals=16,
                companion_supported_forward_requests=8,companion_unsupported_domain_refusals=16,
                supported_forward_requests=16,unsupported_domain_refusals=32,late_rollbacks=128,
                stale_permission_refusals=48,rollback_frames=208,
                original_late_failures_preserved=12,original_stale_permissions_preserved=8)
            need(all(old[key] == readback[key] == value for key,value in required.items())
                 and old["actual_Torch_compared"] is readback["actual_Torch_compared"] is True
                 and old["historical24_refusal_qualification_transferred"] is
                     readback["historical24_refusal_qualification_transferred"] is False
                 and old["old_image_qualification_transferred"] is readback["old_image_qualification_transferred"] is False,
                 "the current8/16 original partition and separate companions are qualified without a historical24 claim")
            for report in (old,readback):
                need(all(report[key] is True for key in (
                    "current_supported_domain_is_explicit","all_original_request_inputs_retained",
                    "all_owned_rows_and_complete_descriptors_reclaimed",
                    "all_actual_raw16_values_strides_and_gradient_Versions_compared",
                    "all_actual_response_bytes_retained_without_projection",
                    "complete_original_3104_main_population_unmodified")),
                    "every complete current-domain physical, numerical and source obligation")
            domain_total = collections.Counter()
            for recipe,observed,outcome in zip(domain_recipes,domain_rows,old["outcomes"],strict=True):
                requests = outcome["complete_original_command_inputs"]
                need(len(requests) == 6 and all(len(value) == 8 for value in requests)
                     and requests == [list(value) for value in
                         module.domain_fixtures.commands(requests[0][3],requests[2][4])]
                     and outcome["id"] == observed["id"] == recipe["id"]
                     and outcome["index"] == recipe["index"] and outcome["recipe"] == recipe
                     and outcome["category"] == recipe["category"] and outcome["status"] == "PASS"
                     and outcome["actual_reference_row_sha256"] == module.domain_program.digest(observed)
                     and [value["label"] for value in outcome["phases"]] ==
                         module.domain_fixtures.phase_names(recipe)
                     and outcome["supported_forward_requests"] == 2
                     and outcome["unsupported_domain_refusals"] == len(outcome["controls"]) == 4
                     and all(value["status"] == 7 and value["full_pointer_and_all_physical_bytes_unchanged"] is True
                             for value in outcome["controls"]),
                     "each entire original command, actual value record, physical phase and strict remaining refusal")
                need(all(outcome[key] is True for key in (
                    "all_raw16_forward_VJP_physical_bytes_strides_and_Versions_compared",
                    "all84_words_and_eight_tables_checked","all_public_and_private_owners_reclaimed",
                    "original_input_allocation_and_release_late_controls_preserved",
                    "original_root202_and_seed147_stale_permissions_preserved",
                    "original24_refusal_expectation_reserved_for_the_unchanged_historical2440_route",
                    "complete_physical_replay_required")),
                    "the complete auxiliary values, permutations, Owner, lifetimes and raw replay remain explicit")
                domain_total.update(outcome["counts"])
            need(dict(sorted(domain_total.items())) == old["counts"]
                 and domain_total["backwards"] == 48 and domain_total["lifetime_phases"] == 128
                 and domain_total["new_typed_backwards"] == 48 and domain_total["original221_backwards"] == 0
                 and domain_total["gradients_published"] == 16 and domain_total["clears"] == 8
                 and domain_total["triangles_created"] == domain_total["private_identity_bridges_created"] == 16
                 and domain_total["tensors_retired"] == 64
                 and domain_total["actual_owner_byte_corruptions"] == 102
                 and domain_total["observer_corruption_phases"] == 2,
                 "complete auxiliary totals are derived from every entire original and companion result")

        else:
            need(old["explicit_activation_frames"] == readback["explicit_activation_frames"] == 12
                 and old["activation_record"] == readback["activation_record"] == list(groups.plan.ACTIVATION)
                 and old["activation_frames_in_original_resource_counters"] is
                     readback["activation_frames_in_original_resource_counters"] is False
                 and all(row["explicit_activation_frames"] == 1 for row in old["sessions"]),
                 "all twelve resource activations were retained and fully replayed before unchanged original cases")
            need(old["schema"] == readback["schema"] == "heptatorch.scoped-main-typed-triangle.groups-resource.v1"
                 and old["production_functions"] == readback["production_functions"] == 2877
                 and old["production_source"] == readback["production_source"] == admission.SOURCE
                 and old["historical2492_native_qualification_transferred"] is
                     readback["historical2492_native_qualification_transferred"] is False
                 and old["population"] == module.resource_population()
                 and old["reference"] == readback["reference"] == provenance
                 and old["allocation_failure_frames"] == readback["allocation_failure_frames"] == 96
                 and old["same_process_original_backward_recoveries"] ==
                     readback["same_process_original_backward_recoveries"] == 96
                 and old["complete_lifetime_phases"] == readback["complete_lifetime_phases"] == 192
                 and old["complete_execute_derivation"] ==
                     readback["complete_execute_derivation"] == module.execution_derivation()[1]
                 and old["all_original_limits_retained"] is True
                 and old["failed_frame_mmap_program_counter_claimed"] is False,
                 "all twelve actual20/128MiB sessions and96 complete VJP allocation rollback/recovery pairs")
        for field in ("frames", "owner_observations", "rollback_frames"):
            need(old[field] == readback[field], "complete original auxiliary frame and Owner populations")
        auxiliary[family] = dict(cases=count,
            complete_original_evidence=bind_inventory(suite / (family + "-native"), readback["original_files"], inputs),
            native_report=identity(suite / (family + "-native") / "report.json"),
            replay_report=identity(suite / (family + "-replay") / "report.json"),
            frames=old["frames"], owner_observations=old["owner_observations"],
            rollback_frames=old["rollback_frames"])

    custody = inputs.json(args.reference_custody.resolve(strict=True))
    need(custody["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_TYPED_TRIANGLE_LIFECYCLE3104_REFERENCE"
         and custody["cases"] == 3104 and custody["population_sha256"] == native["population_sha256"]
         and custody["counts"] == dict(success=3104, error=0, backward_success=24832, backward_error=0)
         and custody["reference"] == provenance
         and custody["actual_torch_collected_by_bound_producer"] is True
         and custody["all_complete_inputs_unchanged"] is True
         and custody["actual_torch_executed_by_reader"] is False
         and custody["native_executed_by_reader"] is False,
         "complete fresh actual reference, immutable official members, private process and full installation custody")
    for path, fact in custody["inputs"].items():
        bind_stream(path, fact, inputs)
    domain_custody_path = args.domain_custody.resolve(strict=True)
    domain_custody = inputs.json(domain_custody_path)
    need(domain_custody["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_TYPED_NONCONTIGUOUS8_REFERENCE"
         and domain_custody["cases"] == 8
         and domain_custody["counts"] == dict(success=8,error=0,backward_success=48,backward_error=0)
         and domain_custody["reference"] == domain_provenance
         and domain_custody["population_sha256"] == domain_module.domain_fixtures.digest(domain_recipes)
         and domain_custody["lifecycle"] == domain_module.domain_fixtures.coverage(domain_recipes)
         and domain_custody["private_reference"] == custody["private_reference"]
         and domain_custody["process"]["executable"] == custody["process"]["executable"]
         and domain_custody["process"]["prefix"] == custody["process"]["prefix"]
         and domain_custody["process"]["argv"][3] == str(HERE / "domain_reference.py")
         and domain_custody["actual_torch_collected_by_bound_producer"] is True
         and domain_custody["all_complete_inputs_unchanged"] is True
         and domain_custody["actual_torch_executed_by_reader"] is False
         and domain_custody["native_executed_by_reader"] is False
         and domain_custody["native_lifecycle_qualified"] is False,
         "a separate actual process observes every auxiliary input in the same completely verified private installation")
    for path,fact in domain_custody["inputs"].items():
        bind_stream(path,fact,inputs)
    domain_custody_module = admission.load(HERE / "domain_custody.py",
        "typed_current_domain_complete_final_private_custody",
        "446adeed3c11848f289c301f463eea846faa7375634b785d34c4b16c3bfee16f")
    domain_custody_code = program.predicates.assert_actual_module(domain_custody_module)
    budget_path = args.reference_budget.resolve(strict=True)
    budget = inputs.json(budget_path)
    budget_reader = admission.load(
        ROOT / "tests/typed_triangle_reference_budget_v1/verify.py",
        "typed3104_complete_actual_reference_budget_reader",
        "100fb45487d92ad00f149a5f6de48a7d447a07d3a3dd37fda44c1dfefd2ba881")
    budget_code = program.predicates.assert_actual_module(budget_reader)
    actual_budget = budget_reader.bind(reference.parent, args.reference_custody.resolve(strict=True))
    need(actual_budget == budget
         and budget["status"] == "PASS_COMPLETE_TYPED3104_REFERENCE_HOST_BUDGET7200_READBACK"
         and budget["actual_timeout_seconds"] == 7200 and budget["cases"] == 3104
         and budget["reference"] == provenance
         and budget["all_inputs_unchanged"] is True
         and budget["original_reference_files_modified"] is budget["original_failed_run_reclassified"] is False,
         "complete actual7200 reference receipt, unchanged full public graph producer and original private custody")
    for path, fact in budget["complete_inputs"].items():
        bind_stream(path, fact, inputs)
    post_build = admission.bind(binary, candidate)
    need(post_build == build
         and program.predicate_census(program) == census
         and program.predicates.assert_actual_module(sys.modules[__name__]) == entry
         and program.reader.read(reference, recipes)[1] == provenance
         and program.predicates.assert_actual_module(budget_reader) == budget_code
         and domain_module.entry_census(domain_module) == reports["negative-native"]["actual_predicates_before"]
         and domain_module.domain_reader.read(domain_reference,domain_recipes)[1] == domain_provenance
         and program.predicates.assert_actual_module(domain_custody_module) == domain_custody_code,
         "all complete native/cold/source, real final CodeTypes and actual reference inputs unchanged")
    need(launcher.fix_source.bind(inputs) == source_fix
         and program.predicates.assert_actual_module(launcher) == actual_launcher
         and program.predicates.assert_actual_module(launcher.fix_source) == actual_source_guard,
         "every corrected launcher source and actual CodeType remains unchanged")
    need(launcher.page_source.check(inputs) == page_fix
         and program.predicates.assert_actual_module(launcher.page_source) == actual_page_guard,
         "whole corrected page source, original method controls and all current callable fields unchanged")
    private_after = restored_custody.bind(Path(launch["private_prefix"]),Path(launch["evidence_root"]),
        args.auxiliary_restoration,"join-auxiliary",current_manifest)
    need(own_source.source_check(own_source) == own_proof
         and program.predicates.assert_actual_module(own_source) == own_code
         and private_after == private_before,
         "whole receiving guard and every actual restored private file unchanged after the complete join")
    complete = inputs.recheck()
    result = dict(schema="heptatorch.scoped-main-typed-triangle.groups-complete-native-qualification.v1",
        status="PASS_COMPLETE_TYPED2877_TYPED3104_FOUR_SESSION_GROUPS_PHYSICAL_AND_RESOURCE_SCOPE",
        complete_session_partition=groups.plan.partition(recipes),
        complete_actual_group_join=aggregate, complete_auxiliary_launch=launch,
        complete_auxiliary_outer_restoration=auxiliary_outer,
        complete_current_private_custody_before=private_before,
        complete_current_private_custody_after=private_after,
        complete_receiving_source=own_proof, actual_receiving_guard_CodeTypes=own_code,
        complete_build_content=content, build_content_projection_scope=binding.scope(),
        actual_supervised_main_processes=8, actual_supervised_auxiliary_processes=4,
        actual_supervised_numerical_and_pure_processes=12,
        original_main_native_children=194, resource_native_children=12,
        main_session_activation_frames=194,separate_resource_activation_frames=12,
        total_separate_activation_frames=206,noncontiguous_v2_activation_frames=0,
        activation_record=list(groups.plan.ACTIVATION),activation_frames_in_original_numerical_counters=False,
        production_functions=2877,production_source=admission.SOURCE,companion_ELF_used=False,
        historical2492_prestate_identity_claimed=False,
        frozen_first16_or_auxiliary_qualification_transferred=False,
        source_model_resource_qualification_transferred=False,
        original_current2487_failed_run=49995519702,original_current2487_failure_reclassified=False,
        current_domain_native_children=8, total_actual_native_children=214,
        no_complete_session_split=True, original16_case_order_preserved=True,
        original7200_main_native_and_pure_limits_unchanged=True,
        full3104_qualification_requires_all_four_actual_group_artifacts=True,
        build=build, post_readback_build=post_build, cases=3104, native_sessions=194, counts=counts,
        actual_reference=provenance, complete_private_custody=identity(args.reference_custody),
        actual_current_domain_reference=domain_provenance,
        complete_current_domain_private_custody=identity(domain_custody_path),
        actual_current_domain_custody_CodeTypes=domain_custody_code,
        current_domain_counts=reports["negative-native"]["counts"],
        complete_actual_reference_budget=identity(budget_path), actual_reference_budget_predicates=budget_code,
        source_population_sha256=native["population_sha256"], coverage=native["coverage"],
        full_native_case_stream=cases, complete_native_inventory=native_inventory,
        complete_physical_Owner_bytes_read=replay["complete_owner_bytes_read"],
        native_frames=native["frames"], native_owner_observations=native["owner_observations"],
        native_rollback_frames=native["rollback_frames"],
        supervised_auxiliary_processes=stage_receipts,
        supervised_group_processes=aggregate["complete_group_processes"], auxiliary=auxiliary,
        launcher_source_fix=source_fix, actual_launcher_entry=actual_launcher,
        actual_launcher_source_guard=actual_source_guard,
        initial_page_source_fix=page_fix["complete_original_initial_page_source"],
        actual_initial_page_source_guard=page_fix["complete_original_initial_page_guard_CodeTypes"],
        canonical_leaf_source_fix=page_fix["complete_original_canonical_source"],
        actual_canonical_leaf_source_guard=page_fix["complete_original_canonical_guard_CodeTypes"],
        scoped_positive64_source_fix=page_fix["complete_original_scoped_source"],
        actual_scoped_positive64_source_guard=page_fix["complete_original_scoped_guard_CodeTypes"],
        scoped_complete2487_source_fix=page_fix, actual_scoped_complete2487_source_guard=actual_page_guard,
        latest_original_positive64_failed_run=49957146730, latest_original_positive64_failure_reclassified=False,
        scoped_positive64_failed_run=49912204253, scoped_positive64_failure_reclassified=False,
        separate_parent88_and_boundary_controls_required=True,
        separate_parent88_or_successor_boundary_qualification_claimed_here=False,
        initial_page_failed_run=49744537836, initial_page_failure_reclassified=False,
        native_HIA_changed=True,
        canonical_leaf_failed_run=49804650246, canonical_leaf_diagnostic_run=49854344872,
        canonical_leaf_failure_reclassified=False, public_qualification="HOLD",
        original_failed_run=49723453428, original_failure_reclassified=False,
        resource_sessions=12, resource_limits=[20 << 20, 128 << 20],
        resource_allocation_failures=96, resource_backward_recoveries=96,
        current_noncontiguous_domain_sessions=8,original_noncontiguous_inputs=4,nonuniform_companion_inputs=4,
        original_supported_forward_requests=8,original_direct_refusals=16,
        companion_supported_forward_requests=8,companion_direct_refusals=16,
        current_domain_backwards=48,current_domain_lifetime_phases=128,
        original_late_failures_preserved=12,original_stale_permissions_preserved=8,
        historical24_refusal_qualification_transferred=False,
        actual_predicates=census, actual_final_entry_predicates=entry,
        complete_inputs=complete, all_inputs_unchanged=True,
        native_executed_by_reader=False, Torch_executed_by_reader=False,
        actual_native_and_fresh_Torch_and_full_physical_replay_bound=True,
        original_resource_and_other_native_populations_replaced=False,
        old_image_qualification_transferred=False, whole_pytorch_contract_qualified=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    core_native.dump(args.output, result)
    print(canonical({key:result[key] for key in
        ("status", "cases", "native_sessions", "counts", "native_frames", "native_owner_observations",
         "native_rollback_frames", "resource_sessions", "resource_allocation_failures",
         "current_noncontiguous_domain_sessions", "full_pytorch_rewrite_complete")}))


if __name__ == "__main__":
    main()
