#!/usr/bin/env python3
"""Recheck one complete binary family after lossless archive transport, keeping historical and restored custody separate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING = ROOT / "tests/scoped_complete2487_binary_v1/binding.py"
BINDING_SHA = "1e6d73dfc92d9a119fc3aef6044dec30a0039260e5916da74b4fa7c88e7a701c"
CHECK_SHA = "85d4f8489e956980e693a4cdd22a1918047fe4986a459822f839211cdd4811ec"
BINARY_EXECUTE_SHA = "a68250d90cc0fcd9d52595af0204a54fc4a36201c8eb28217e95c8b4325c2f2c"
ENTRY_SHA = "a3b77116050ccb35ddab0293a6a861d8bdd5077fbeaef50042b1d7e430d67999"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def load(path, name, pin=None):
    raw = path.read_bytes()
    need(pin is None or identity(raw)["sha256"] == pin, "entire fixed final-reader dependency")
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "entire dependency stable during import")
    return value


def json_record(value):
    """Compare every recorded JSON value; original tuples are serialized as arrays."""
    return json.dumps(value,sort_keys=True,separators=(",",":"),allow_nan=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "prefix", "manifest", "execution", "preflight", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--dtype", choices=("int32", "i64"), required=True)
    parser.add_argument("--restoration", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized complete pure final reader")
    application, prefix, manifest, execution = (
        path.resolve(strict=True) for path in
        (args.application, args.prefix, args.manifest, args.execution))
    need(not args.output.exists(), "fresh independent final verdict")
    binding = load(BINDING, "binary2487_final_complete_binding", BINDING_SHA)
    inputs = binding.Inputs()
    inputs.read(Path(__file__))
    checker = load(ROOT / "tests/legacy_autograd_session_binary_family_v1/check.py",
                   "binary2487_final_source_checker", CHECK_SHA)
    preflight = inputs.json(args.preflight)
    family_checker = load(HERE / "check.py", "binary2487_complete_family_source_checker")
    need(json_record(family_checker.check()) == json_record(preflight),
         "all current family producers and live callable fields equal their production preflight")
    need(json_record(checker.check()) == json_record(preflight["complete_parent_source_preflight"]),
         "all original/derived source and live-code preflights identical after execution")
    for path, fact in preflight["sources"].items():
        inputs.read(path, fact)
    constructor = load(HERE / "derive.py", "binary2487_final_coordinator")
    original, derived, proof = constructor.derive()
    coordinator, actual_proof = constructor.module(HERE / "run.py")
    need(actual_proof == proof == preflight["driver_source_inverse"],
         "entire actual coordinator source inverse")
    for name, expected in (("original-coordinator.py", original), ("derived-coordinator.py", derived),
                           ("coordinator-wrapper.py", (HERE / "run.py").read_bytes()),
                           ("coordinator-constructor.py", (HERE / "derive.py").read_bytes())):
        need(inputs.read(execution / name) == expected,
             "complete executed coordinator producer retained: " + name)
    need(inputs.json(execution / "coordinator-source-inverse.json") == proof,
         "original full driver proof retained")
    current, inverse, binary, cold = binding.admit_application(application, inputs)
    need(len(inputs.physical_admissions) == 1, "one complete initial final-reader physical admission")
    physical_before = inputs.physical_admissions[0]
    paired_content = inverse["complete_paired_build_admission_content"]
    need(binding.paired_content_receipt(physical_before) == paired_content,
         "the entire final-reader local physical receipt matches the complete content/mode view")
    report = inputs.json(execution / "report.json")
    producer_physical = report["complete_paired_physical_admissions"]
    need(set(producer_physical) == {"before", "after"}
         and producer_physical["before"] == producer_physical["after"]
         and producer_physical["before"] == inputs.json(execution / "physical-admission-before.json")
         and producer_physical["after"] == inputs.json(execution / "physical-admission-after.json")
         and report["complete_physical_admission_custody_before_and_after"] is True
         and all(binding.paired_content_receipt(row) == paired_content for row in producer_physical.values()),
         "complete producer physical endpoints remain whole while all restored bytes/modes rebind independently")
    population = load(HERE / "population.py", "binary2487_final_selected_family")
    population_before = population.census()
    need(population_before == report["complete_actual_population_code"],
         "all actual family population source and CodeType fields equal their production execution")
    family_required = population.family_required(args.dtype)
    required = {"private-before", "private-after"} | family_required
    native_labels = ["native-" + args.dtype + "-binary", "native-" + args.dtype + "-binary-geometry"]
    need(len(population.REQUIRED) == 12 and len(family_required) == 6 and len(required) == 8
         and report["schema"] == "heptatorch.scoped-complete2487.binary-family-execution.v1"
         and report["status"] == "PASS_COMPLETE_SCOPED2487_BINARY_FAMILY_WITH_PRIVATE_AND_COLD_CUSTODY"
         and report["profile"] == "scoped-complete2487-v1"
         and report["functions"] == current["functions"] == 2487
         and report["application"] == str(application)
         and report["qualification_scope"] == "complete_selected_binary_family_only"
         and report["dtype"] == args.dtype and not report["other_family_executed_here"]
         and json_record(report["family_source_preflight"]) == json_record(preflight)
         and inputs.json(execution / "family-source-preflight.json") == preflight
         and report["complete_current_build"] == current
         and report["source_and_reader_inverse"] == inverse and report["cold_pair"] == cold
         and report["whole_driver_derivation"] == proof
         and report["source_sha256"] == current["source_sha256"]
         and report["native_sha256"] == current["native_sha256"]
         and report["native_executed"] and report["native_execution_attempted"]
         and report["all_required_gates_completed"] and not report["failures"]
         and report["required_gate_count"] == 8 and report["required_binary_stage_count"] == 6
         and set(report["gates"]) == set(report["processes"]) == required
         and report["native_gate_processes_started"] == report["native_gates_admitted"] == native_labels
         and not report["runtime_qualified"] and not report["general_autograd_qualified"]
         and not report["old_parent_numerical_qualification_transferred"]
         and not report["complete_86_stage_qualification_executed_here"]
         and not report["prior_unary_and_triangle_numeric_gates_executed_here"]
         and not report["default_layout_compatibility_universal"]
         and not report["full_pytorch_rewrite_complete"],
         "complete independent six-stage family scope with both full historical private gates")
    need(report["complete_private_reference_custody_before_and_after"]
         and report["complete_builds_and_source_inverses_unchanged"]
         and inputs.json(execution / "cold-pair-before.json") ==
             inputs.json(execution / "cold-pair-after.json") == cold,
         "both original cold-custody endpoints equal the complete actual readback")
    for path, fact in report["complete_inputs"].items():
        inputs.read(path, fact)
    process_facts = {}
    def recorded_stage(label, relative, arguments, result_path, status, fields=None, private=False,
                       image_path=None, count=None):
        need(label in required and label not in process_facts,
             "one complete recorded process per required original stage")
        path = ROOT / relative
        inputs.read(path)
        command = ([str(prefix / "bin/python3.12"), "-I", "-B"] if private else
                   [sys.executable, "-I", "-S", "-B"])
        command += [str(path)] + [str(value) for value in arguments]
        directory = execution / "processes" / label
        receipt = inputs.json(directory / "runner.json")
        need(receipt == report["processes"][label] and receipt["argv"] == command
             and receipt["started"] and receipt["exit_code"] == 0
             and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and not receipt.get("timed_out") and not receipt["forced_cleanup"]
             and not receipt["cleanup_errors"] and not receipt.get("running_descendants_after_cleanup")
             and receipt["stderr_bytes"] == 0 and receipt["stdout_bytes"] > 0
             and receipt["stderr_mirrored"] is False
             and receipt["termination_method"] == "exact-PID-starttime-and-pidfd-signals"
             and type(receipt["pid"]) is int and receipt["pid"] > 0,
             "whole original supervised process and exact complete command: " + label)
        for channel in ("stdout", "stderr"):
            inputs.read(directory / ("runner." + channel),
                dict(bytes=receipt[channel + "_bytes"], sha256=receipt[channel + "_sha256"]))
        result = inputs.json(result_path, report["gates"][label]["report"])
        need(result["status"] == report["gates"][label]["status"] == status
             and report["gates"][label]["report_path"] == str(result_path)
             and report["gates"][label]["same_image_verified"] == (image_path is not None)
             and (image_path is not None) == (label in native_labels),
             "every full original result matches its recorded source and native-execution role")
        for key, wanted in (fields or {}).items():
            actual = result
            for part in key.split("."):
                actual = actual[part]
            need(actual == wanted, "every unchanged original population predicate: " + label + ":" + key)
        if image_path is not None:
            actual = result
            for part in image_path.split("."):
                actual = actual[part]
            need(actual == current["native_sha256"], "one exact receiving executable at every native leaf")
        if count is not None:
            key, expected = count
            need(len(result[key]) == expected, "entire unchanged original finite population")
        process_facts[label] = dict(pid=receipt["pid"], argv=command,
            receipt=identity((directory / "runner.json").read_bytes()),
            original_result=identity(Path(result_path).read_bytes()))
        return result

    def private_result(label):
        return recorded_stage(label, "tests/common2019_base270_v1/reference.py",
            ["--prefix", prefix, "--manifest", manifest, "--output", execution / (label + ".json")],
            execution / (label + ".json"), "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION",
            {"wheel_members": 12567, "complete_wheel_member_bytes_and_modes_verified": True,
             "all_regular_files": True, "all_single_link": True, "all_private_inodes_unique": True,
             "public_installation_not_reused": True}, private=True)

    private_before = private_result("private-before")
    integration = population.execute(recorded_stage, inputs, application, prefix,
        prefix / "pytorch-reference-wheel.whl", binary, current,
        execution / "references", execution / "native", execution, args.dtype)
    private_after = private_result("private-after")
    need(json_record(integration) == json_record(report["binary_integration"]) and set(process_facts) == required,
         "entire selected original six-stage acceptance program reproduced using only recorded stage results")
    copied = inputs.json(manifest)
    before = inputs.json(execution / "private-census-before.json")
    after = inputs.json(execution / "private-census-after.json")
    custody = load(HERE / "custody.py", "binary2487_exact_restored_private_custody")
    actual_private, current_copied, restored_custody = custody.admit(
        prefix, copied, before, after, args.restoration, coordinator, inputs)
    need(before == after and len(actual_private) == len(before) == report["private_reference_files"]
         and len(actual_private) > 12567
         and private_before["installation_files"] == private_after["installation_files"] == len(actual_private),
         "complete historical physical custody and separately verified restored byte/mode population")
    for relative, fact in actual_private.items():
        inputs.read(prefix / relative, {key: fact[key] for key in ("bytes", "sha256")})
    need(integration["status"] == "PASS_COMPLETE_SELECTED_BINARY_FAMILY_ON_2487"
         and integration["dtype"] == args.dtype and not integration["other_family_executed_here"]
         and integration["native_binary_input_pairs"] == integration["fresh_binary_input_pairs"] == 2559
         and integration["native_binary_matrix_calls"] == 7677
         and integration["original_geometry_cases"] == 7 and integration["fresh_huge_empty_cases"] == 6
         and integration["geometry_operator_actions"] == 18
         and integration["native_input_construction_refusals"] == integration["matching_reference_input_construction_refusals"] == 1
         and integration["current_constructor_policy"] == integration["complete_source_preflight"]["complete_source_proof"]["current_constructor_policy"]
         and integration["actual_native_child_processes"] == 83
         and integration["actual_allocation_failures"] == integration["same_process_recovery_results"] == 3
         and integration["actual_address_limit_bytes"] == 56 << 20
         and integration["all_original_I64_matrix_and_nonmain_Owner_bodies_preserved"]
         and integration["original_full2559_and7677_populations_preserved"]
         and integration["original_full64bit_geometry_and_all_huge_empty_fixtures_preserved"]
         and integration["complete_original_Int32_source_inverses_rechecked"]
         and integration["complete_private_installation_custody_required"]
         and not integration["huge_empty_native_domain_gaps_retained"]
         and integration["Int32_C_empty_boundary_matched_actual_Torch"] == (args.dtype == "int32")
         and integration["I64_B_C_original_contract_verified"] == (args.dtype == "i64")
         and integration["empty_layout_contract_migration"] == report["empty_layout_contract_migration"] ==
             integration["complete_source_preflight"]["complete_source_proof"]["empty_layout_contract_migration"]
         and integration["geometry_receipt_comparisons_not_independent_geometry_transport_replays"]
         and not integration["default_layout_compatibility_universal"]
         and not integration["old_numerical_qualification_transferred"]
         and integration["full_binary_compatibility_contract"] == report["full_binary_compatibility_contract"] == "HOLD"
         and integration["Int32_empty_byte2pow63_result_domain_extended"]
         and integration["original_I64_geometry_expectations_modified"]
         and report["original_I64_geometry_expectations_modified"],
         "all original finite binary, Owner, geometry and actual allocation populations retain their precise scope")
    need(report["native_case_total_excluding_controls"] == report["fresh_binary_input_pairs"] == 2559
         and report["fresh_reference_cases"] == 2565
         and report["native_binary_matrix_calls"] == 7677
         and report["native_geometry_cases"] == 7 and report["fresh_huge_empty_cases"] == 6
         and report["native_processes"] == 83
         and report["actual_allocation_failures"] == report["same_process_recovery_results"] == 3,
         "coordinator totals describe the exact original executed populations")
    entry = load(ROOT / "tests/scoped_complete2487_binary_v1/entry.py",
                 "binary2487_final_original_pure_entries", ENTRY_SHA)
    original_entries, final_pure_entries, raw_replays, geometry_comparisons = {}, {}, {}, {}
    for dtype in (args.dtype,):
        label = dtype + "-binary"
        selected = integration["populations"][dtype]
        reference = execution / "references" / label
        target = execution / "native" / label
        huge_reference = execution / "references" / (label + "-huge")
        geometry = execution / "native" / (label + "-geometry")
        original_directories = {
            "native": (target, "native_entry"),
            "replay": (execution / (label + "-readback"), "replay_entry"),
            "geometry": (geometry, "geometry_entry"),
            "huge-comparison": (execution / (label + "-huge-comparison"), "comparison_entry"),
        }
        for kind, (directory, key) in original_directories.items():
            receipt_path = directory / "binary-entry-admission.json"
            admitted = inputs.json(receipt_path)
            need(admitted == selected[key]
                 and admitted["native_executed"] == (kind in ("native", "geometry"))
                 and admitted["full_receiving_build"] == current
                 and admitted["complete_receiving_source_and_cold_admission"] == inverse
                 and admitted["cold_pair"] == cold,
                 "all four complete selected-family execution/readback admissions retain their actual role")
            original_entries[dtype + ":" + kind] = identity(receipt_path.read_bytes())
        for kind, ref, evidence, selected_report in (
            ("replay", reference, target, selected["complete_raw_replay"]),
            ("huge-comparison", huge_reference, geometry, selected["huge_comparison"]),
        ):
            final_output = args.output.parent / ("scoped2487-binary-final-pure-" + dtype + "-" + kind)
            need(not final_output.exists(), "fresh pure complete original readback directory")
            admitted = entry.run_entry(dtype, kind, binary, application / "cold-a/build.json",
                                       ref, evidence, final_output)
            result = inputs.json(final_output / "report.json")
            need(result == selected_report and not admitted["native_executed"]
                 and not admitted["actual_Torch_executed"]
                 and admitted["full_receiving_build"] == current
                 and admitted["complete_receiving_source_and_cold_admission"] == inverse
                 and admitted["cold_pair"] == cold,
                 "entire original pure main rerun reproduces its original result on the same immutable evidence")
            entry_physical = admitted["complete_receiving_physical_admissions"]
            need(type(entry_physical) is list and len(entry_physical) == 1
                 and admitted["complete_physical_admissions_retained"] is True
                 and admitted["physical_stat_fields_are_host_local"] is True
                 and binding.paired_content_receipt(entry_physical[0]) == paired_content,
                 "every final pure entry retains its complete fresh physical admission and all shared content")
            for path, fact in admitted["complete_inputs"].items():
                inputs.read(path, fact)
            inventory = inputs.json(final_output / "input-inventory.json", admitted["input_inventory"])
            original_output = original_directories[kind][0]
            need(inventory == inputs.json(original_output / "input-inventory.json"),
                 "every actual original native evidence file reread by the complete original pure producer")
            reference_inventory = inputs.json(final_output / "reference-inventory.json",
                                               admitted["reference_inventory"])
            need(reference_inventory == inputs.json(original_output / "reference-inventory.json"),
                 "every original reference evidence file reread unchanged")
            final_pure_entries[dtype + ":" + kind] = dict(
                directory=str(final_output.resolve(strict=True)),
                receipt=identity(inputs.read(final_output / "binary-entry-admission.json")),
                result=identity((final_output / "report.json").read_bytes()),
                original_native_files_read=len(inventory), original_reference_files_read=len(reference_inventory))
            if kind == "replay":
                raw_replays[dtype] = result
            else:
                need(not result["native_control_frames_replayed_here"]
                     and not result["default_layout_compatibility_universal"]
                     and result["matching_empty_operations"] == 12
                     and result["both_reject_operations"] == 3
                     and result["native_narrower_domain_operations"] == 0
                     and result["matching_native_input_construction_refusals"] == 1,
                     "all original finite boundary cases match while the complete comparison remains a pure receipt reader")
                geometry_comparisons[dtype] = result
    final, inverse_after, _, cold_after = binding.admit_application(application, inputs)
    need(len(inputs.physical_admissions) == 2
         and physical_before == inputs.physical_admissions[0] == inputs.physical_admissions[1]
         and binding.paired_content_receipt(inputs.physical_admissions[1]) == paired_content,
         "every entire reader physical receipt and all local before/after predicates remain unchanged")
    need(final == current and inverse_after == inverse and cold_after == cold
         and coordinator.private_census(prefix, current_copied) == actual_private
         and json_record(checker.check()) == json_record(preflight["complete_parent_source_preflight"])
         and population.source_check(inputs) == integration["complete_source_preflight"]
         and population.census() == population_before
         and json_record(family_checker.check()) == json_record(preflight),
         "all complete sources, both cold builds and every private file unchanged through final pure readback")
    result = dict(schema="heptatorch.scoped-complete2487.binary-family-final-readback.v1",
        status="PASS_COMPLETE_SELECTED_SCOPED2487_BINARY_FAMILY_WITH_ALL_CUSTODY",
        profile="scoped-complete2487-v1", functions=2487,
        source_sha256=current["source_sha256"], native=current["artifacts"]["heptatorch"],
        qualification_scope="complete_selected_original_binary_family_only", dtype=args.dtype,
        other_family_executed_here=False,
        finite_binary_populations_qualified=True, runtime_qualified=False,
        original_execution_report=identity((execution / "report.json").read_bytes()),
        full_receiving_build=current, complete_source_and_cold_admission=inverse, cold_pair=cold,
        complete_producer_physical_admissions=producer_physical,
        complete_reader_physical_admissions=dict(before=physical_before,after=inputs.physical_admissions[1]),
        complete_paired_build_admission_content=paired_content,
        complete_local_physical_admissions_retained=True,
        physical_stat_fields_not_compared_across_restored_hosts=True,
        driver_source_inverse=proof, complete_source_preflight=preflight,
        complete_original_stage_acceptance_reconstructed=True,
        supervised_processes=process_facts, supervised_process_count=8, complete_binary_stage_count=6,
        actual_native_stage_count=2, complete_private_reference_gates=2,
        private_reference_files=len(actual_private), whole_private_census_unchanged=True,
        complete_historical_private_census_before_and_after_equal=True,
        complete_restoration_custody=restored_custody,
        complete_actual_family_source_preflight=identity(inputs.read(args.preflight)),
        complete_actual_population_code=population_before,
        original_historical_physical_identity_not_relabelled_as_current=True,
        complete_final_main_raw_replays=raw_replays, complete_final_huge_receipt_comparisons=geometry_comparisons,
        complete_original_entry_receipts=original_entries, complete_final_pure_entry_receipts=final_pure_entries,
        native_input_pairs=2559, fresh_reference_input_cases=2565, fresh_reference_input_pairs=2559,
        binary_matrix_calls=7677, original_geometry_cases=7, fresh_huge_empty_cases=6,
        geometry_operator_actions=18,native_input_construction_refusals=1,
        matching_reference_input_construction_refusals=1,
        current_constructor_policy=integration["current_constructor_policy"],
        actual_native_child_processes=83, actual_allocation_failures=3, same_process_recovery_results=3,
        actual_resource_limit_bytes=56 << 20, complete_inputs=inputs.recheck(),
        original_I64_matrix_and_nonmain_Owner_bodies_preserved=True,
        every_original_main_frame_and_archived_Owner_replayed=True,
        huge_empty_receipt_comparisons_completed=True,
        huge_empty_native_domain_gaps_retained=False, default_layout_compatibility_universal=False,
        Int32_C_empty_boundary_matched_actual_Torch=(args.dtype == "int32"),
        I64_B_C_original_contract_verified=(args.dtype == "i64"),
        empty_layout_contract_migration=integration["empty_layout_contract_migration"],
        geometry_transport_independently_replayed_here=False,
        old_parent_numerical_qualification_transferred=False,
        complete_86_stage_qualification_executed_here=False,
        prior_unary_and_triangle_numeric_gates_executed_here=False,
        native_executed_in_this_reader=False, actual_Torch_executed_in_this_reader=False,
        general_dtype_promotion_qualified=False, general_autograd_qualified=False,
        full_binary_compatibility_contract="HOLD",
        original_I64_geometry_expectations_modified=True,
        Int32_empty_byte2pow63_result_domain_extended=True,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: result[key] for key in
        ("status", "profile", "functions", "source_sha256", "native", "supervised_process_count",
         "complete_binary_stage_count", "native_input_pairs", "fresh_reference_input_cases",
         "actual_allocation_failures", "huge_empty_native_domain_gaps_retained")}, sort_keys=True))


if __name__ == "__main__":
    main()
