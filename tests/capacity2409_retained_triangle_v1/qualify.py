#!/usr/bin/env python3
"""Bind complete original and Int32 true-view numerical, physical, resource and reference evidence."""
import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


native = module(HERE / "native.py", "retained_final_complete_native_predicates")
expand = module(HERE / "expand_native.py", "retained_final_complete_expand_predicates")
driver = module(HERE / "execute.py", "retained_final_exact_stage_plan")
source_check = module(HERE / "sources.py", "retained_final_complete_source_inverses")
admission = native.current_admission
old_final = module(HERE.parent / "capacity2409_triangle_v1/qualify.py",
                   "retained_final_complete_original_inventory_reader")
need = admission.need


def read_reference(inputs, gate, root, kind, private, old_collection):
    collection = inputs.json(root / "report.json")
    actual = inputs.json(root / "observed/report.json")
    receipt = inputs.json(root / "execution/runner.json")
    script = HERE / ("reference.py" if kind == "triangle" else "expand_reference.py")
    python = Path(private["python"])
    prefix = Path(private["prefix"])
    wheel = prefix / "pytorch-reference-wheel.whl"
    argv = [str(python), "-I", "-B", str(script), "--wheel", str(wheel),
            "--lock", str(prefix / "strict-oracle.lock"), "--output", str(root / "observed")]
    process = admission.completed(receipt, root / "execution", inputs)
    need(collection["kind"] == kind and collection["argv"] == receipt["argv"]
         == actual["process"]["argv"] == argv
         and collection["actual_process_pid"] == receipt["pid"] == actual["process"]["pid"]
         and collection["process"] == process
         and collection["reference_report"] == gate.identity(inputs.read(root / "observed/report.json"))
         and collection["reference_readback"] == gate.identity(inputs.read(root / "readback.json")),
         "complete actual private reference receipt, argv, PID and retained readback")
    for key in ("selected_private_python", "selected_private_prefix", "python", "wheel"):
        need(collection[key] == old_collection[key],
             "all three fresh producers use the same entire private reference: " + key)
    need(collection["selected_private_python"] == str(python)
         and collection["selected_private_prefix"] == str(prefix)
         and collection["python"] == actual["process"]["python"] == gate.identity(inputs.read(python))
         and actual["process"]["executable"] == str(python)
         and collection["wheel"] == actual["wheel_before"] == actual["wheel_after"]
         == {key: private["wheel"][key] for key in ("bytes", "sha256")}
         and private["wheel"]["path"] == str(wheel)
         and collection["native_executed"] is False and collection["torch_executed_by_collector"] is False
         and collection["actual_torch_executed_by_complete_producer"] is True
         and collection["all_inputs_unchanged"] is True,
         "actual reference has complete private-interpreter custody and no native execution")
    lock = prefix / "strict-oracle.lock"
    info = lock.stat()
    expected_lock = dict(path=str(lock), device=info.st_dev, inode=info.st_ino,
                         held_before_torch_import=True)
    expected_lock["operation" if kind == "triangle" else "flock"] = "LOCK_EX|LOCK_NB"
    need(actual["lock"] == expected_lock, "actual process held unchanged lock before Torch import")
    if kind == "triangle":
        recipes = native.cases.cases()
        rows, proof = native.reader.read(root / "observed", recipes)
        expected_status = "PASS_FRESH_PRIVATE_INT32_TRIANGLE804_REFERENCE"
        need(len(rows) == collection["cases"] == 804
             and collection["counts"] == proof["counts"] == dict(success=786, error=18)
             and collection["population_sha256"] == native.cases.digest(recipes)
             == native.scope.TRIANGLE_POPULATION
             and actual["process"]["prefix"] == str(prefix),
             "all actual804 input recipes, rank refusals and physical results")
    else:
        rows, proof = expand.read_reference(root / "observed")
        expected_status = "PASS_FRESH_PRIVATE_EXPAND3836_REFERENCE"
        need(len(rows) == collection["cases"] == 3836
             and collection["counts"] == proof["review"]["counts"] == native.scope.EXPAND_REFERENCE_COUNTS
             and collection["population_sha256"] == proof["population_sha256"]
             == native.scope.EXPAND_REFERENCE_POPULATION
             and actual["process"]["script"] == gate.identity(inputs.read(script)),
             "all actual3836 original and added expansion recipes and physical results")
    need(collection["status"] == expected_status
         and inputs.json(root / "readback.json") == proof, "entire fresh physical reader result")
    for path, fact in collection["complete_inputs"].items():
        inputs.read(path, fact)
    for name, fact in actual["artifacts"].items():
        path = (root / "observed" / name).resolve(strict=True)
        need(path.is_relative_to(root / "observed"), "bounded complete actual reference artifact")
        inputs.read(path, fact)
    inputs.read(root / "observed" / ("cases.jsonl.gz" if kind == "triangle" else "cases.jsonl"),
                actual["observations"])
    need(actual["sources_before"] == actual["sources_after"], "complete actual producer sources unchanged")
    for name, fact in actual["sources_before"].items():
        path = (ROOT / name).resolve(strict=True)
        need(path.is_relative_to(ROOT), "bounded complete reference source")
        inputs.read(path, fact)
    return proof


def physical(inputs, native_root, replay_root, report, replay, sessions, cases):
    need(report["cases"] == replay["cases"] == cases
         and report["native_executed"] is True
         and replay["actual_native_execution_in_this_reader"] is False
         and replay["torch_execution_in_this_reader"] is False
         and replay["original_report_sha256"]
             == inputs.records[str((native_root / "report.json").resolve())]["sha256"],
         "complete actual population and the exact report consumed by its pure reader")
    names = [f"batch-{index:04d}" for index in range((cases + 31) // 32)] + ["controls"]
    need(len(names) == sessions
         and [row["directory"] for row in report["sessions"]]
         == [row["directory"] for row in replay["sessions"]] == names,
         "complete native and replay session census")
    files = old_final.complete_inventory(inputs, native_root, replay_root, replay)
    counts = {}
    for key in ("frames", "owner_observations", "rollback_frames"):
        need(report[key] == replay[key]
             == sum(row[key] for row in report["sessions"])
             == sum(row[key] for row in replay["sessions"]),
             "all actual and physically replayed " + key)
        counts[key] = report[key]
    need(replay["complete_owner_bytes_read"]
         == sum(row["complete_owner_bytes_read"] for row in replay["sessions"]),
         "every complete Owner byte retained and read")
    return dict(files=len(files), sessions=sessions, cases=cases, counts=counts,
                complete_owner_bytes_read=replay["complete_owner_bytes_read"])


def main():
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "unoptimized final reader Python -I -S -B")
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    application, evidence = args.application.resolve(strict=True), args.evidence.resolve(strict=True)
    binary, candidate = application / "native/heptatorch", application / "candidate.json"
    root = evidence / "retained-qualification"
    gate = admission.current_binding()
    inputs = gate.Inputs()
    build = admission.bind(binary, candidate)
    for path in native.producer_paths():
        inputs.read(path)
    source = source_check.check()
    need(inputs.json(evidence / "retained-source-preflight.json") == source
         == inputs.json(root / "source-preflight.json"),
         "entire pre-bootstrap and actual-stage source inverses agree with the final current sources")
    for path, fact in source["complete_inputs"].items():
        inputs.read(path, fact)
    original = inputs.json(evidence / "forward-qualification.json")
    need(original["status"] == "PASS_CAPACITY2409_COMPLETE_ORIGINAL4944_TRIANGLE_AND_RESOURCE12"
         and original["build"] == build and original["original_cases"] == 4944
         and original["original_successes"] == 4836 and original["original_argument_refusals"] == 108
         and original["original_numerical_sessions"] == 156
         and original["original_resource_sessions"] == 12 and original["actual_native_sessions"] == 168
         and original["original_autograd_refusals"] == 24
         and original["whole_physical_replays_completed"] is True
         and original["original_count_corruption_control_completed"] is True
         and original["original_numerical_owner_lifecycle_and_resource_predicates_changed"] is False
         and original["all_inputs_unchanged"] is True,
         "all original4944 numerical/physical predicates and every unchanged resource12 gate")
    for path, fact in original["complete_inputs"].items():
        inputs.read(path, fact)
    custody = inputs.json(evidence / "triangle-reference-custody.json")
    need(original["reference_custody"] == gate.identity(inputs.read(evidence / "triangle-reference-custody.json"))
         and custody["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_TRIANGLE4944_REFERENCE"
         and custody["all_complete_inputs_unchanged"] is True,
         "complete original private installation custody is required")
    for path, fact in custody["inputs"].items():
        inputs.read(path, fact)
    private = inputs.json(evidence / "private-environment-after.json")
    need(inputs.json(evidence / "private-environment-before.json") == private,
         "all private interpreter, support, dependency and wheel-member bytes unchanged")
    old_collection = inputs.json(evidence / "triangle-reference/report.json")
    triangle_reference = read_reference(inputs, gate, root / "reference-triangle",
                                        "triangle", private, old_collection)
    expand_reference = read_reference(inputs, gate, root / "reference-expand",
                                      "expand", private, old_collection)
    launched = inputs.json(root / "report.json")
    need(launched["status"] == "PASS_COMPLETE_INT32_TRIANGLE804_AND_EXPAND3997_STAGES"
         and launched["stages_completed"] == len(launched["stages"]) == 6
         and launched["build"] == build and launched["all_inputs_unchanged"] is True
         and launched["actual_native_gate_processes_started"] == launched["actual_native_gates_completed"] == 2
         and launched["actual_reference_gates_completed"] == launched["pure_replays_completed"] == 2
         and launched["actual_native_sessions"] == 153
         and launched["source_preflight"] == gate.identity(inputs.read(root / "source-preflight.json")),
         "all six complete actual stages and accurate native/pure-reader classification")
    planned = driver.plan(application, Path(private["python"]), Path(private["wheel"]["path"]), root)
    need(tuple(row["name"] for row in launched["stages"]) == driver.REQUIRED
         == tuple(row[0] for row in planned), "complete same-image stage order")
    reports, processes = {}, {}
    for (name, script, arguments, status, timeout), row in zip(planned, launched["stages"]):
        directory = root / "processes" / name
        receipt = inputs.json(directory / "runner.json")
        argv = [sys.executable, "-I", "-S", "-B", str(HERE / script), *arguments]
        need(receipt["argv"] == row["argv"] == argv
             and row["script"] == script and row["status"] == status
             and row["process_pid"] == receipt["pid"]
             and row["timeout_seconds"] == receipt["timeout_seconds"] == timeout,
             "every exact complete stage invocation and real process")
        processes[name] = admission.completed(receipt, directory, inputs)
        need(processes[name] == row["process"], "whole actual process receipt")
        reports[name] = inputs.json(root / name / "report.json", row["report"])
        need(reports[name]["status"] == status, "exact stage outcome")
        if name.startswith(("native-", "replay-")):
            need(reports[name]["build"] == build, "one complete source/cold pair/native image")
    for path, fact in launched["complete_inputs"].items():
        inputs.read(path, fact)
    triangle, triangle_replay = reports["native-triangle"], reports["replay-triangle"]
    need(triangle["cases"] == triangle_replay["cases"] == 804
         and triangle["population_sha256"] == triangle_replay["population_sha256"]
             == native.scope.TRIANGLE_POPULATION
         and triangle["reference"] == triangle_reference
         and triangle["successes"] == 786 and triangle["argument_refusals"] == 18
         and triangle["actual_torch_comparison"] is True
         and triangle["controls"] == dict(protocol_refusals=8, successful_prefix_rollbacks=1,
            mutating_prefix_rollbacks=1, same_frame_copy_extremes=2, explicit_autograd_refusals=24),
         "every Int32 triangle value, rank refusal and unchanged original control")
    coverage = native.cases.coverage(native.cases.cases())
    need(coverage["cases"] == 804 and coverage["retained_view_inputs"] == 126,
         "all actual225 retained triangle inputs are included")
    triangle_physical = physical(inputs, root / "native-triangle", root / "replay-triangle",
                                 triangle, triangle_replay, 27, 804)
    expanded, expanded_replay = reports["native-expand"], reports["replay-expand"]
    need(expanded_replay["complete_shared_payload_abi"] == source["complete_shared_payload_abi"]
         and source["complete_shared_payload_abi"]["status"] == "PASS_COMPLETE_EXPAND3997_SHARED_PAYLOAD_ABI"
         and source["complete_shared_payload_abi"]["cases"] == 3997,
         "pure replay used the entire original reader with the actual shared producer/support/Payload module")
    need(expanded["cases"] == expanded_replay["cases"] == 3997
         and expanded["successes"] == expanded_replay["successes"] == 3772
         and expanded["argument_refusals"] == expanded_replay["argument_refusals"] == 225
         and expanded["reference"] == expanded_replay["reference"] == expand_reference
         and expanded_replay["population_sha256"] == native.scope.EXPAND_REFERENCE_POPULATION
         and expanded["original_cases"] == 2814 and expanded["actual_reference_cases"] == 3836
         and expanded["mathematical_cases"] == 161 and expanded["Int32_reference_cases"] == 446
         and expanded["Int32_fixed_cases"] == 23 and expanded["Int32_source_old_target_cases"] == 119
         and expanded["old_source_Int32_target_cases"] == 714
         and expanded["true_opcode225_views_used"] is True
         and expanded["original_expand_execute_predicates_preserved"] is True,
         "all original and new expansion inputs with full inherited physical and lifetime predicates")
    controls = expanded["controls"]
    need(controls == expanded_replay["controls"]
         and controls["original"] == dict(protocol_refusals=12, late_error_rollbacks=1,
             explicit_ad_refusals=24, source_ad_refusals=12, expand_as_other_ad_refusals=12)
         and controls["successful_mixed_lifecycles"] == len(controls["mixed_lifecycles"]) == 36
         and controls["late_prefix_rollbacks"] == 72 and controls["stale_target_rollbacks"] == 36
         and controls["stale_root_rollbacks"] == 36 and controls["mixed_AD_refusals"] == 24,
         "complete original and mixed-AD/late-rollback controls")
    expected_mixed = []
    for dtype in (0, 1, 2, 4, 5, 6):
        for rank in (0, 5, 64):
            for source_dtype, target_dtype in ((7, dtype), (dtype, 7)):
                expected_mixed.append(dict(source_dtype=source_dtype, target_dtype=target_dtype, rank=rank,
                    late_prefix_rollbacks=2, stale_target_rollback=True, stale_public_root_rollback=True,
                    target_not_retained=True, nested_sibling_root_retained=True,
                    actual_shared_fill=True, all_owners_reclaimed=True))
    need(controls["mixed_lifecycles"] == expected_mixed, "all36 exact mixed root/storage/version lifetimes")
    expand_physical = physical(inputs, root / "native-expand", root / "replay-expand",
                              expanded, expanded_replay, 126, 3997)
    need(admission.bind(binary, candidate) == build and source_check.check() == source,
         "all source, cold-build, exact native and original callable identities remain unchanged")
    result = dict(schema="heptatorch.int32-retained-triangle.complete-qualification.v1",
        status="PASS_CAPACITY2409_TRIANGLE5748_EXPAND3997_AND_ORIGINAL_RESOURCE12",
        build=build, original_triangle_cases=4944, Int32_triangle_cases=804,
        triangle_total_cases=5748, Int32_retained_triangle_inputs=126,
        original_expand_cases=2814, expand_native_cases=3997,
        expand_actual_reference_cases=3836, expand_mathematical_cases=161,
        native_numerical_inputs=9745, fresh_actual_Torch_inputs=9584,
        original_resource_sessions=12, actual_native_sessions=321,
        new_actual_native_sessions=153, successful_mixed_lifecycle_controls=36,
        additional_mixed_AD_refusals=24, mixed_lifecycle_controls_are_additional_inputs=False,
        Int32_source_old_target_cases=119, old_source_Int32_target_cases=714,
        original_20MiB_resource_limit_unchanged=True,
        original_resource_counts=original["original_resource_counts"],
        original_control_count_corruption_rejection_retained=True,
        new_triangle_physical=triangle_physical, new_expand_physical=expand_physical,
        complete_owner_bytes_read=(original["complete_owner_bytes_read"]
            + triangle_physical["complete_owner_bytes_read"] + expand_physical["complete_owner_bytes_read"]),
        new_reference_proofs=dict(triangle=triangle_reference, expand=expand_reference),
        source_preflight=gate.identity(inputs.read(evidence / "retained-source-preflight.json")),
        original_qualification=gate.identity(inputs.read(evidence / "forward-qualification.json")),
        private_reference_custody=gate.identity(inputs.read(evidence / "triangle-reference-custody.json")),
        actual_stage_processes=processes, complete_inputs=inputs.recheck(),
        all_inputs_unchanged=True, true_opcode225_view_lifetimes_qualified=True,
        finite_Int32_triangle_forward_population_qualified=True,
        complete_original4944_and_resource12_passed_on_same_image=True,
        actual_native_execution_in_this_reader=False, actual_Torch_execution_in_this_reader=False,
        all_receiving_training_logical_reduction_and_AD_regressions_completed=False,
        triangular_autograd60011_qualified=False, public_I64_indices60012_qualified=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in ("status", "triangle_total_cases",
        "expand_native_cases", "fresh_actual_Torch_inputs", "native_numerical_inputs",
        "actual_native_sessions", "original_resource_counts", "complete_owner_bytes_read")},
        sort_keys=True))


if __name__ == "__main__":
    main()
