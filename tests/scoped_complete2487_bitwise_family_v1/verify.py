#!/usr/bin/env python3
"""Recheck all bitwise evidence for one full dtype after whole archive restoration."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING = ROOT / "tests/scoped_complete2487_bitwise_family_v1/native_binding.py"
BINDING_SHA = "7e262ba91ac09e72d4493d60e511b6e9e70d35899b500267ff8ff20b3d908ce1"
CHECK_SHA = "0040fb1eedf372b2f70a342194db8a49fa349923f06ac3afc1818af8f35df98a"
ENTRY_SHA = "17b7145f45149cbd63b4b225de1aff149d8eea76a0f43fb8a10cadbb894c2322"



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
    binding = load(BINDING, "binary2440_final_complete_binding", BINDING_SHA)
    inputs = binding.Inputs()
    inputs.read(Path(__file__))
    checker = load(ROOT / "tests/legacy_autograd_session_bitwise_family_v1/check.py",
                   "bitwise2469_original_family_source_checker", CHECK_SHA)
    preflight = inputs.json(args.preflight)
    family_checker = load(HERE / "check.py", "binary2440_complete_family_source_checker")
    need(json_record(family_checker.check()) == json_record(preflight),
         "all current family producers and live callable fields equal their production preflight")
    need(json_record(checker.check()) == json_record(preflight["complete_parent_source_preflight"]),
         "all original/derived source and live-code preflights identical after execution")
    for path, fact in preflight["sources"].items():
        inputs.read(path, fact)
    constructor = load(HERE / "derive.py", "binary2440_final_coordinator")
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
    physical_before = inputs.physical_admissions[-1]
    need(binding.paired_content_receipt(physical_before) == inverse["complete_paired_build_admission_content"],
         "complete actual restored physical admission binds its precise content/mode view")
    report = inputs.json(execution / "report.json")
    population = load(HERE / "population.py", "binary2440_final_selected_family")
    population_before = population.census()
    need(population_before == report["complete_actual_population_code"],
         "all actual family population source and CodeType fields equal their production execution")
    family_required = population.family_required(args.dtype)
    required = {"private-before", "private-after"} | family_required
    native_labels = ["native-" + args.dtype + "-bitwise"]
    need(len(population.REQUIRED) == 6 and len(family_required) == 3 and len(required) == 5
         and report["schema"] == "heptatorch.scoped-complete2487.bitwise.family-execution.v1"
         and report["status"] == "PASS_COMPLETE_SCOPED_COMPLETE2487_BITWISE_FAMILY_WITH_PRIVATE_AND_COLD_CUSTODY"
         and report["profile"] == "scoped-complete2487-v1"
         and report["functions"] == current["functions"] == 2487
         and report["application"] == str(application)
         and report["qualification_scope"] == "complete_selected_bitwise_family_only"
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
         and report["required_gate_count"] == 5 and report["required_bitwise_stage_count"] == 3
         and set(report["gates"]) == set(report["processes"]) == required
         and report["native_gate_processes_started"] == report["native_gates_admitted"] == native_labels
         and not report["runtime_qualified"] and not report["general_autograd_qualified"]
         and not report["old_parent_numerical_qualification_transferred"]
         and not report["complete_86_stage_qualification_executed_here"]
         and not report["prior_unary_and_triangle_numeric_gates_executed_here"]
         and not report["default_layout_compatibility_universal"]
         and not report["full_pytorch_rewrite_complete"],
         "complete independent three-stage bitwise family with both full historical private gates")
    need(report["complete_private_reference_custody_before_and_after"]
         and report["complete_builds_and_source_inverses_unchanged"]
         and inputs.json(execution / "cold-pair-before.json") ==
             inputs.json(execution / "cold-pair-after.json") == cold,
         "both original cold-custody endpoints equal the complete actual readback")
    for name in ("complete_current_physical_admission_before", "complete_current_physical_admission_after"):
        need(binding.paired_content_receipt(report[name]) == inverse["complete_paired_build_admission_content"],
             "entire historical producer physical receipts agree with every current restored content/mode field")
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
    need(json_record(integration) == json_record(report["bitwise_integration"]) and set(process_facts) == required,
         "entire selected bitwise acceptance program reproduced using only recorded stage results")
    copied = inputs.json(manifest)
    before = inputs.json(execution / "private-census-before.json")
    after = inputs.json(execution / "private-census-after.json")
    custody = load(HERE / "custody.py", "binary2440_exact_restored_private_custody")
    actual_private, current_copied, restored_custody = custody.admit(
        prefix, copied, before, after, args.restoration, coordinator, inputs)
    need(before == after and len(actual_private) == len(before) == report["private_reference_files"]
         and len(actual_private) > 12567
         and private_before["installation_files"] == private_after["installation_files"] == len(actual_private),
         "complete historical physical custody and separately verified restored byte/mode population")
    for relative, fact in actual_private.items():
        inputs.read(prefix / relative, {key: fact[key] for key in ("bytes", "sha256")})
    planned = integration["complete_source_preflight"]["populations"][args.dtype]
    need(integration["status"] == "PASS_COMPLETE_SELECTED_BITWISE_FAMILY_ON_SCOPED_COMPLETE2487"
         and integration["dtype"] == args.dtype and not integration["other_family_executed_here"]
         and integration["native_bitwise_input_pairs"] == integration["fresh_bitwise_input_pairs"] == 2559
         and integration["native_bitwise_matrix_calls"] == 7677
         and integration["actual_native_child_processes"] == 82
         and integration["actual_allocation_failures"] == integration["same_process_recovery_results"] == 3
         and integration["actual_address_limit_bytes"] == 56 << 20
         and integration["native_frames"] == planned["frames"]
         and integration["rejected_native_frames"] == planned["rejected_frames"]
         and integration["successful_native_operations"] == 7527
         and integration["readonly_native_frames"] == 25
         and integration["physical_matrix_cases"] == 172 and integration["full_physical_lifecycles"] == 12
         and integration["source_geometry_words64bit"]
         and integration["all_original_I64_numeric_Owner_and_resource_predicates_preserved"]
         and integration["original_full2559_and7677_populations_preserved"]
         and integration["complete_original_Int32_source_inverses_rechecked"]
         and integration["complete_private_installation_custody_required"]
         and integration["original_native_execution_verified"]
         and not integration["general_dtype_promotion_qualified"] and not integration["general_autograd_qualified"]
         and not integration["old_numerical_qualification_transferred"]
         and integration["full_bitwise_compatibility_contract"] == report["full_bitwise_compatibility_contract"] == "HOLD"
         and not report["original_I64_geometry_expectations_modified"],
         "all original bitwise inputs, full physical Owner and actual56MiB allocation populations retain their exact scope")
    need(report["native_case_total_excluding_controls"] == report["fresh_bitwise_input_pairs"] == 2559
         and report["fresh_reference_cases"] == 2559 and report["native_bitwise_matrix_calls"] == 7677
         and report["native_processes"] == 82 and report["native_frames"] == planned["frames"]
         and report["rejected_native_frames"] == planned["rejected_frames"]
         and report["successful_native_operations"] == 7527 and report["readonly_native_frames"] == 25
         and report["actual_allocation_failures"] == report["same_process_recovery_results"] == 3,
         "coordinator totals equal every complete bitwise population and resource transcript")
    entry = load(HERE / "entry.py", "bitwise2469_final_complete_pure_entry", ENTRY_SHA)
    original_entries, final_pure_entries, raw_replays = {}, {}, {}
    for dtype in (args.dtype,):
        label = dtype + "-bitwise"
        selected = integration["populations"][dtype]
        reference = execution / "references" / label
        target = execution / "native" / label
        original_directories = {
            "native": (target, "native_entry"),
            "replay": (execution / (label + "-readback"), "replay_entry"),
        }
        for kind, (directory, key) in original_directories.items():
            receipt_path = directory / "bitwise-entry-admission.json"
            admitted = inputs.json(receipt_path)
            need(admitted == selected[key]
                 and admitted["native_executed"] == (kind == "native")
                 and admitted["full_receiving_build"] == current
                 and admitted["complete_receiving_source_and_cold_admission"] == inverse
                 and admitted["cold_pair"] == cold,
                 "both complete selected-family execution/readback admissions retain their actual role")
            need(binding.paired_content_receipt(admitted["complete_current_physical_admission"]) ==
                 inverse["complete_paired_build_admission_content"]
                 and admitted["current_physical_and_historical_content_custody_distinct"],
                 "whole historical entry physical receipt remains separate from its content projection")
            original_entries[dtype + ":" + kind] = identity(receipt_path.read_bytes())
        kind = "replay"
        final_output = args.output.parent / ("bitwise2469-final-pure-" + dtype + "-" + kind)
        need(not final_output.exists(), "fresh pure complete bitwise raw readback directory")
        admitted = entry.run_entry(dtype, kind, binary, application / "cold-a/build.json",
                                   reference, target, final_output)
        result = inputs.json(final_output / "report.json")
        need(result == selected["complete_raw_replay"] and not admitted["native_executed"]
             and not admitted["actual_Torch_executed"]
             and admitted["full_receiving_build"] == current
             and admitted["complete_receiving_source_and_cold_admission"] == inverse
             and admitted["cold_pair"] == cold,
             "entire complete bitwise pure main rerun reproduces its original result on immutable evidence")
        need(binding.paired_content_receipt(admitted["complete_current_physical_admission"]) ==
             inverse["complete_paired_build_admission_content"]
             and admitted["current_physical_and_historical_content_custody_distinct"],
             "complete newly executed pure entry has its own actual physical receipt")
        for path, fact in admitted["complete_inputs"].items():
            inputs.read(path, fact)
        inventory = inputs.json(final_output / "input-inventory.json", admitted["input_inventory"])
        original_output = original_directories[kind][0]
        need(inventory == inputs.json(original_output / "input-inventory.json"),
             "every actual original native evidence file reread by the complete pure producer")
        reference_inventory = inputs.json(final_output / "reference-inventory.json",
                                           admitted["reference_inventory"])
        need(reference_inventory == inputs.json(original_output / "reference-inventory.json"),
             "every original reference evidence file reread unchanged")
        final_pure_entries[dtype + ":" + kind] = dict(
            directory=str(final_output.resolve(strict=True)),
            receipt=identity(inputs.read(final_output / "bitwise-entry-admission.json")),
            result=identity((final_output / "report.json").read_bytes()),
            original_native_files_read=len(inventory), original_reference_files_read=len(reference_inventory))
        raw_replays[dtype] = result
    final, inverse_after, _, cold_after = binding.admit_application(application, inputs)
    physical_after = inputs.physical_admissions[-1]
    need(binding.paired_content_receipt(physical_after) == binding.paired_content_receipt(physical_before) ==
         inverse["complete_paired_build_admission_content"],
         "all current physical custody checks run again after complete pure replay")
    need(final == current and inverse_after == inverse and cold_after == cold
         and coordinator.private_census(prefix, current_copied) == actual_private
         and json_record(checker.check()) == json_record(preflight["complete_parent_source_preflight"])
         and population.source_check(inputs) == integration["complete_source_preflight"]
         and population.census() == population_before
         and json_record(family_checker.check()) == json_record(preflight),
         "all complete sources, both cold builds and every private file unchanged through final pure readback")
    result = dict(schema="heptatorch.scoped-complete2487.bitwise.family-final-readback.v1",
        status="PASS_COMPLETE_SELECTED_SCOPED_COMPLETE2487_BITWISE_FAMILY_WITH_ALL_CUSTODY",
        profile="scoped-complete2487-v1", functions=2487,
        source_sha256=current["source_sha256"], native=current["artifacts"]["heptatorch"],
        qualification_scope="complete_selected_original_bitwise_family_only", dtype=args.dtype,
        other_family_executed_here=False,
        finite_bitwise_populations_qualified=True, runtime_qualified=False,
        original_execution_report=identity((execution / "report.json").read_bytes()),
        full_receiving_build=current, complete_source_and_cold_admission=inverse, cold_pair=cold,
        complete_current_physical_admission_before=physical_before,
        complete_current_physical_admission_after=physical_after,
        historical_producer_physical_custody_preserved=True,
        exact_current_content_mode_projection_only=True,
        original_cold_images=2, repaired_cold_images=2, complete_fresh_cold_images=4,
        complete_native_compiler_linker_children=180, new_native_identity_predicted=False,
        driver_source_inverse=proof, complete_source_preflight=preflight,
        complete_original_stage_acceptance_reconstructed=True,
        supervised_processes=process_facts, supervised_process_count=5, complete_bitwise_stage_count=3,
        actual_native_stage_count=1, complete_private_reference_gates=2,
        private_reference_files=len(actual_private), whole_private_census_unchanged=True,
        complete_historical_private_census_before_and_after_equal=True,
        complete_restoration_custody=restored_custody,
        complete_actual_family_source_preflight=identity(inputs.read(args.preflight)),
        complete_actual_population_code=population_before,
        original_historical_physical_identity_not_relabelled_as_current=True,
        complete_final_main_raw_replays=raw_replays,
        complete_original_entry_receipts=original_entries, complete_final_pure_entry_receipts=final_pure_entries,
        native_input_pairs=2559, fresh_reference_input_cases=2559, fresh_reference_input_pairs=2559,
        bitwise_matrix_calls=7677, native_frames=planned["frames"], rejected_native_frames=planned["rejected_frames"],
        successful_native_operations=7527, readonly_native_frames=25,
        physical_matrix_cases=172, full_physical_lifecycles=12,
        actual_native_child_processes=82, actual_allocation_failures=3, same_process_recovery_results=3,
        actual_resource_limit_bytes=56 << 20, complete_inputs=inputs.recheck(),
        original_I64_numeric_and_nonmain_Owner_bodies_preserved=True,
        every_original_main_frame_and_archived_Owner_replayed=True,
        original_geometry_words64bit=True, default_layout_compatibility_universal=False,
        old_parent_numerical_qualification_transferred=False,
        complete_86_stage_qualification_executed_here=False,
        prior_unary_and_triangle_numeric_gates_executed_here=False,
        native_executed_in_this_reader=False, actual_Torch_executed_in_this_reader=False,
        general_dtype_promotion_qualified=False, general_autograd_qualified=False,
        full_bitwise_compatibility_contract="HOLD",
        original_I64_geometry_expectations_modified=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: result[key] for key in
        ("status", "profile", "functions", "source_sha256", "native", "supervised_process_count",
         "complete_bitwise_stage_count", "native_input_pairs", "fresh_reference_input_cases",
         "actual_allocation_failures", "native_frames", "rejected_native_frames")}, sort_keys=True))


if __name__ == "__main__":
    main()
