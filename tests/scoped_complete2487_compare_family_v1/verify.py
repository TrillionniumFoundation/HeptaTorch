#!/usr/bin/env python3
"""Read one complete comparison family after full lossless transport and separate historical/restored custody."""
import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING = ROOT / "tests/scoped_complete2487_compare_family_v1/native_binding.py"
BINDING_SHA = "7e92a2943369fbf5337cb108871579cb9148169ad87b7ca81c707547fb7cafe1"
CHECK_SHA = "cfbc39e10672552d03b8ed603a430e5dcf52732cf631d7c49ac88efe0ad3a2ac"
EXECUTE_SHA = "ea6e2031f52a0383be89f3c7be4dded7dac770c26204f9e3ae4f3633220289db"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def load(path, name, pin=None):
    raw = path.read_bytes()
    need(pin is None or identity(raw)["sha256"] == pin, "entire fixed final-reader dependency")
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw, "entire dependency remains unchanged during import")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "prefix", "manifest", "execution", "preflight", "output"):
        parser.add_argument("--"+name, type=Path, required=True)
    parser.add_argument("--dtype", choices=("i64", "int32"), required=True)
    parser.add_argument("--restoration", type=Path, required=True)
    args = parser.parse_args()
    family_cases, family_calls, family_successes, family_frames, family_structural, family_operations = (
        (2566, 15396, 15012, 8502, 179, 15096) if args.dtype == "i64" else
        (2569, 15414, 15030, 8550, 182, 15114))
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized complete pure final reader")
    application, prefix, manifest, execution = (
        path.resolve(strict=True) for path in
        (args.application, args.prefix, args.manifest, args.execution))
    need(not args.output.exists(), "fresh independent final verdict")
    binding = load(BINDING, "compare2487_final_complete_binding", BINDING_SHA)
    inputs = binding.Inputs()
    inputs.read(Path(__file__))
    checker = load(ROOT / "tests/legacy_autograd_session_compare_family_v1/check.py",
                   "compare2487_final_source_checker", CHECK_SHA)
    preflight = inputs.json(args.preflight)
    family_checker = load(HERE / "check.py", "compare2487_family_source_checker")
    need(canonical(family_checker.check()) == canonical(preflight)
         and canonical(checker.check()) == canonical(preflight["complete_parent_source_preflight"]),
         "every whole original and family source and live-code preflight field identical after execution")
    for path, fact in preflight["sources"].items():
        inputs.read(path, fact)
    constructor = load(HERE / "derive.py", "compare2487_final_coordinator")
    original, derived, proof = constructor.derive()
    coordinator, actual_proof = constructor.module(HERE / "run.py")
    need(actual_proof == proof == preflight["driver_source_inverse"],
         "entire actual coordinator source inverse")
    for name, expected in (("original-coordinator.py", original), ("derived-coordinator.py", derived),
                           ("coordinator-wrapper.py", (HERE / "run.py").read_bytes()),
                           ("coordinator-constructor.py", (HERE / "derive.py").read_bytes())):
        need(inputs.read(execution / name) == expected, "complete executed source retained: " + name)
    need(inputs.json(execution / "coordinator-source-inverse.json") == proof, "full actual driver proof retained")
    current, inverse, binary, cold = binding.admit_application(application, inputs)
    physical_before = inputs.physical_admissions[-1]
    need(len(inputs.physical_admissions) == 1
         and binding.paired_content_receipt(physical_before) == inverse["complete_paired_build_admission_content"],
         "fresh complete local physical admission and deterministic content/mode identity")
    report = inputs.json(execution / "report.json")
    comparison = load(HERE / "population.py", "compare2487_final_complete_family")
    population_before = comparison.census()
    need(population_before == report["complete_actual_population_code"],
         "all actual selected population CodeTypes equal the complete producer")
    family_required = comparison.family_required(args.dtype)
    source = load(ROOT / "tests/scoped_complete2487_compare_v1/sources.py", "compare2487_final_source_tools")
    required = {"private-before", "private-after"} | family_required
    native_stages = ["native-" + args.dtype + "-compare", "native-resources-" + args.dtype + "-compare"]
    need(len(comparison.REQUIRED) == 12 and len(family_required) == 6 and len(required) == 8
         and report["schema"] == "heptatorch.scoped-complete2487.compare-family-execution.v1"
         and report["status"] == "PASS_COMPLETE_SCOPED2487_COMPARISON_FAMILY_WITH_PRIVATE_AND_COLD_CUSTODY"
         and report["profile"] == "scoped-complete2487-v1"
         and report["functions"] == current["functions"] == 2487
         and report["application"] == str(application)
         and report["qualification_scope"] == "complete_selected_comparison_family_only"
         and report["dtype"] == args.dtype and not report["other_family_executed_here"]
         and canonical(report["family_source_preflight"]) == canonical(preflight)
         and inputs.json(execution / "family-source-preflight.json") == preflight
         and report["complete_current_build"] == current
         and report["source_and_reader_inverse"] == inverse and report["cold_pair"] == cold
         and report["whole_driver_derivation"] == proof
         and report["source_sha256"] == current["source_sha256"]
         and report["native_sha256"] == current["native_sha256"]
         and report["native_executed"] and report["native_execution_attempted"]
         and report["all_required_gates_completed"] and not report["failures"]
         and report["required_gate_count"] == 8 and report["required_comparison_stage_count"] == 6
         and set(report["gates"]) == set(report["processes"]) == required
         and report["native_gate_processes_started"] == report["native_gates_admitted"] == native_stages
         and not report["runtime_qualified"] and not report["general_autograd_qualified"]
         and not report["old_parent_numerical_qualification_transferred"]
         and report["all_other_acquire2440_same_image_populations_still_required"]
         and not report["mixed_dtype_promotion_implemented"]
         and not report["full_pytorch_rewrite_complete"],
         "exact complete comparison-only population with all original private and cold custody")
    need(report["complete_private_reference_custody_before_and_after"]
         and report["complete_builds_and_source_inverses_unchanged"]
         and inputs.json(execution / "cold-pair-before.json") ==
             inputs.json(execution / "cold-pair-after.json") == cold,
         "both original cold-custody endpoints match the complete current readback")
    producer_physical = report["complete_paired_physical_admissions"]
    need(type(producer_physical) is dict and set(producer_physical) == {"before", "after"}
         and report["complete_physical_admission_custody_before_and_after"] is True
         and producer_physical["before"] == producer_physical["after"]
         and inputs.json(execution / "physical-admission-before.json") == producer_physical["before"]
         and inputs.json(execution / "physical-admission-after.json") == producer_physical["after"]
         and all(binding.paired_content_receipt(value) == inverse["complete_paired_build_admission_content"]
                 for value in producer_physical.values()),
         "whole historical producer receipts retain every stat field; all restored content/modes match")
    for path, fact in report["complete_inputs"].items():
        inputs.read(path, fact)
    expected = {}
    for label in ("private-before", "private-after"):
        expected[label] = (
            [str(prefix / "bin/python3.12"), "-I", "-B",
             str(ROOT / "tests/common2019_base270_v1/reference.py"),
             "--prefix", str(prefix), "--manifest", str(manifest),
             "--output", str(execution / (label+".json"))],
            execution / (label+".json"), "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION")
    pure_programs = {}
    for dtype, tag in ((args.dtype, "I64" if args.dtype == "i64" else "INT32"),):
        folder = source.I64 if dtype == "i64" else ROOT / "tests/scoped_complete2487_compare_v1"
        label = dtype+"-compare"
        ref, target = execution / "references" / label, execution / "native" / label
        resource = execution / "native" / (label+"-resources")
        host = [sys.executable, "-I", "-S", "-B"]
        expected["reference-"+label] = (
            [*host, str(folder / "collect_reference.py"), "--python", str(prefix / "bin/python3.12"),
             "--output", str(ref)], ref / "report.json",
            "PASS_RANKN_"+tag+"_COMPARE_PINNED_TORCH_REFERENCE")
        common = ["--dtype", dtype, "--binary", str(binary),
                  "--build-report", str(application / "cold-a/build.json"), "--reference", str(ref)]
        entry_path = str(ROOT / "tests/scoped_complete2487_compare_v1/entry.py")
        entries = (
            ("native", target, None, "PASS_RANKN_"+tag+"_COMPARE_NATIVE_TORCH_AND_LIFECYCLE", "qualify.py"),
            ("replay", execution / (label+"-readback"), target,
             "PASS_INDEPENDENT_RANKN_"+tag+"_COMPARE_EVIDENCE_REPLAY", "replay.py"),
            ("reader-controls", execution / (label+"-reader-controls"), target,
             "PASS_ACTUAL_FRAME_REPLAY_CONTROLS", "controls.py"),
            ("native-resources", resource, None,
             "PASS_NATIVE_BOOL_ALLOCATION_FAILURE_AND_RECOVERY", "resources.py"),
            ("replay-resources", execution / (label+"-resources-readback"), resource,
             "PASS_INDEPENDENT_COMPARISON_RESOURCE_REPLAY", "replay_resources.py"))
        for entry, directory, evidence, status, filename in entries:
            arguments = ["--entry", entry, *common]
            if evidence is not None:
                arguments += ["--native", str(evidence)]
                pure_programs[entry+"-"+label] = (folder / filename, evidence, ref)
            arguments += ["--output", str(directory)]
            expected[entry+"-"+label] = ([*host, entry_path, *arguments], directory / "report.json", status)
    process_facts = {}
    for label, (argv, result_path, status) in expected.items():
        directory = execution / "processes" / label
        receipt = inputs.json(directory / "runner.json")
        need(receipt == report["processes"][label] and receipt["argv"] == argv
             and receipt["timeout_seconds"] == 5400
             and receipt["started"] and receipt["exit_code"] == 0
             and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and not receipt.get("timed_out") and not receipt["forced_cleanup"]
             and not receipt["cleanup_errors"] and not receipt.get("running_descendants_after_cleanup")
             and receipt["stderr_bytes"] == 0 and receipt["stdout_bytes"] > 0
             and receipt["stderr_mirrored"] is False
             and receipt["termination_method"] == "exact-PID-starttime-and-pidfd-signals"
             and type(receipt["pid"]) is int and receipt["pid"] > 0,
             "whole original clean supervised process and its exact complete command: " + label)
        for channel in ("stdout", "stderr"):
            inputs.read(directory / ("runner."+channel),
                dict(bytes=receipt[channel+"_bytes"], sha256=receipt[channel+"_sha256"]))
        result = inputs.json(result_path, report["gates"][label]["report"])
        need(result["status"] == report["gates"][label]["status"] == status
             and report["gates"][label]["report_path"] == str(result_path)
             and report["gates"][label]["same_image_verified"] == (label in native_stages),
             "every complete recorded stage matches its process and actual execution scope")
        process_facts[label] = dict(pid=receipt["pid"], argv=argv,
            receipt=identity((directory / "runner.json").read_bytes()),
            original_result=identity(result_path.read_bytes()))
    need(set(process_facts) == required and len(pure_programs) == 3,
         "all eight selected supervised processes and all three entire pure-reader programs")
    copied = inputs.json(manifest)
    before = inputs.json(execution / "private-census-before.json")
    after = inputs.json(execution / "private-census-after.json")
    custody = load(HERE / "custody.py", "comparison2487_exact_restored_private_custody")
    actual_private, current_copied, restored_custody = custody.admit(
        prefix, copied, before, after, args.restoration, coordinator, inputs)
    need(before == after and len(actual_private) == len(before) == report["private_reference_files"]
         and len(actual_private) > 12567,
         "entire historical custody and separately verified restored private byte/mode population")
    for label in ("private-before", "private-after"):
        private = inputs.json(execution / (label+".json"))
        need(private["installation_files"] == len(actual_private)
             and private["wheel_members"] == 12567
             and private["complete_wheel_member_bytes_and_modes_verified"]
             and private["all_regular_files"] and private["all_single_link"]
             and private["all_private_inodes_unique"] and private["public_installation_not_reused"],
             "both complete original private-reference gates")
    for relative, fact in actual_private.items():
        inputs.read(prefix / relative, {key:fact[key] for key in ("bytes", "sha256")})
    integration = report["comparison_integration"]
    numerical = comparison.source_check(inputs)
    need(integration["status"] == "PASS_COMPLETE_SELECTED_COMPARISON_FAMILY_ON_2487"
         and integration["dtype"] == args.dtype and not integration["other_family_executed_here"]
         and set(integration["required"]) == family_required
         and integration["functions"] == 2487
         and integration["native"] == current["artifacts"]["heptatorch"]
         and integration["source_sha256"] == current["source_sha256"]
         and canonical(integration["complete_source_preflight"]) == canonical(numerical)
         and integration["native_comparison_input_cases"] == integration["fresh_comparison_input_cases"] == family_cases
         and integration["matrix_calls"] == family_calls and integration["matrix_successes"] == family_successes
         and integration["actual_broadcast_refusals"] == 384
         and integration["native_processes"] == 83 and integration["raw_frames"] == family_frames
         and integration["actual_allocation_failures"] == integration["same_process_recovery_results"] == 6
         and integration["semantic_reader_controls"] == 8
         and integration["complete_structural_matrix_Owner_cases"] == family_structural
         and integration["complete_lifecycle_Owner_cases"] == 12
         and integration["actual_comparison_successes_including_lifecycle_and_recovery"] == family_operations
         and integration["all_original_I64_predicates_and_populations_preserved"]
         and integration["all_complete_original_and_new_source_inverses_rechecked"]
         and integration["complete_private_installation_custody_required"]
         and integration["all_original24MiB_resource_limits_preserved"]
         and integration["all_pure_readers_report_native_execution_false"]
         and not integration["mixed_dtype_promotion_implemented"]
         and not integration["old_numerical_qualification_transferred"],
         "all actual original and signed32 populations, controls, geometry, Owner and real-resource predicates")
    need(report["native_case_total_excluding_controls"] == report["fresh_reference_cases"] == family_cases
         and report["native_comparison_matrix_calls"] == family_calls and report["native_processes"] == 83
         and report["actual_allocation_failures"] == report["same_process_recovery_results"] == 6
         and report["semantic_reader_controls"] == 8 and report["raw_frames"] == family_frames,
         "all coordinator counters equal the complete selected original family")
    entry = load(ROOT / "tests/scoped_complete2487_compare_v1/entry.py", "compare2487_final_readonly_inventory")
    replay_root = args.output.parent / "complete-comparison-final-raw-replays"
    need(not replay_root.exists() and not replay_root.is_symlink(),
         "fresh independent final whole-raw-readback output")
    replay_root.mkdir(parents=True, exist_ok=False)
    pure_results, visited = {}, set()

    def saved_stage(label, relative, arguments, result_path, status, fields=None, private=False,
                    image_path=None, count=None):
        need(label in comparison.REQUIRED and label not in visited,
             "every complete numerical stage consumed once by final readback")
        argv, expected_path, expected_status = expected[label]
        actual_argv = ([str(prefix / "bin/python3.12"), "-I", "-B"] if private else
                       [sys.executable, "-I", "-S", "-B"])
        actual_argv += [str(ROOT / relative), *map(str, arguments)]
        need(actual_argv == argv and Path(result_path) == expected_path and status == expected_status,
             "final execution adapter uses the exact original complete recorded command")
        result = inputs.json(expected_path, report["gates"][label]["report"])
        need(result["status"] == status, "full original stage status remains exact")
        for key, wanted in (fields or {}).items():
            value = result
            for part in key.split("."):
                value = value[part]
            need(value == wanted, "every original complete stage predicate: " + label + ":" + key)
        if image_path is not None:
            value = result
            for part in image_path.split("."):
                value = value[part]
            need(value == current["native_sha256"], "same actual image in the complete original result")
        if count is not None:
            key, wanted = count
            need(len(result[key]) == wanted, "full original recorded stage population")
        if label in pure_programs:
            program_path, evidence, reference = pure_programs[label]
            before_files = entry.directory_inventory(evidence, source)
            program = load(program_path, "complete_final_raw_"+label.replace("-", "_"))
            modules, before_code = entry.module_census(program, source, numerical["complete_source_proof"])
            destination = replay_root / (label+".json")
            old_argv = list(sys.argv)
            stdout, stderr = io.StringIO(), io.StringIO()
            try:
                sys.argv = [str(program_path), "--native", str(evidence),
                            "--reference", str(reference), "--output", str(destination)]
                with contextlib.redirect_stdout(stdout), contextlib.redirect_stderr(stderr):
                    program.main()
            finally:
                sys.argv = old_argv
                (replay_root / (label+".stdout")).write_text(stdout.getvalue())
                (replay_root / (label+".stderr")).write_text(stderr.getvalue())
            rerun = inputs.json(destination)
            need(canonical(rerun) == canonical(result) and not stderr.getvalue()
                 and json.loads(stdout.getvalue().splitlines()[-1]) == rerun,
                 "entire original raw reader reruns with every field and original verdict unchanged")
            need({str(path):source.live_code(module, path) for module, path in modules} == before_code
                 and entry.directory_inventory(evidence, source) == before_files,
                 "all original evidence bytes and complete actual reader CodeTypes unchanged")
            for suffix in ("stdout", "stderr"):
                inputs.read(replay_root / (label+"."+suffix))
            pure_results[label] = dict(report=identity(destination.read_bytes()),
                original_report=identity(expected_path.read_bytes()),
                complete_input_inventory=identity(canonical(before_files)),
                complete_native_files=len(before_files), complete_live_modules=before_code,
                runtime_executed_here=False, actual_Torch_executed_here=False)
        visited.add(label)
        return result

    rebound = comparison.execute(saved_stage, inputs, application, prefix,
        prefix / "pytorch-reference-wheel.whl", binary, current,
        execution / "references", execution / "native", execution, args.dtype)
    need(visited == family_required and set(pure_results) == set(pure_programs)
         and canonical(rebound) == canonical(integration),
         "the complete six-stage acceptance and all three original raw readers remain identical")
    final, inverse_after, _, cold_after = binding.admit_application(application, inputs)
    physical_after = inputs.physical_admissions[-1]
    need(len(inputs.physical_admissions) == 2 and physical_after == physical_before
         and binding.paired_content_receipt(physical_after) == inverse["complete_paired_build_admission_content"],
         "all fresh local physical source/cold stats and complete content unchanged through final pure replay")
    need(final == current and inverse_after == inverse and cold_after == cold
         and coordinator.private_census(prefix, current_copied) == actual_private
         and canonical(checker.check()) == canonical(preflight["complete_parent_source_preflight"])
         and canonical(family_checker.check()) == canonical(preflight)
         and comparison.census() == population_before,
         "all sources, both cold builds and every private file unchanged through the complete final replay")
    result = dict(schema="heptatorch.scoped-complete2487.compare-family-final-readback.v1",
        status="PASS_COMPLETE_SELECTED_SCOPED2487_COMPARISON_FAMILY_WITH_ALL_CUSTODY",
        profile="scoped-complete2487-v1", functions=2487,
        source_sha256=current["source_sha256"], native=current["artifacts"]["heptatorch"],
        qualification_scope="complete_selected_original_comparison_family_only", dtype=args.dtype,
        other_family_executed_here=False,
        declared_comparison_populations_qualified=True, runtime_qualified=False,
        original_execution_report=identity((execution / "report.json").read_bytes()),
        full_receiving_build=current, complete_source_and_cold_admission=inverse, cold_pair=cold,
        complete_producer_physical_admissions=producer_physical,
        complete_reader_physical_admissions=dict(before=physical_before, after=physical_after),
        complete_physical_admission_content=inverse["complete_paired_build_admission_content"],
        complete_local_physical_admissions_retained=True,
        historical_physical_admission_not_relabelled_as_current=True,
        driver_source_inverse=proof, complete_source_preflight=preflight,
        supervised_processes=process_facts, supervised_process_count=8,
        complete_comparison_stage_count=6, actual_native_stage_count=2,
        complete_private_reference_gates=2, private_reference_files=len(actual_private),
        whole_private_census_unchanged=True, complete_final_raw_readers=pure_results,
        complete_historical_private_census_before_and_after_equal=True,
        complete_restoration_custody=restored_custody,
        complete_actual_family_source_preflight=identity(inputs.read(args.preflight)),
        complete_actual_population_code=population_before,
        complete_original_stage_acceptance_reconstructed=True,
        original_historical_physical_identity_not_relabelled_as_current=True,
        complete_final_revalidated_populations=rebound,
        native_input_cases=family_cases, fresh_reference_input_cases=family_cases, comparison_matrix_calls=family_calls,
        actual_native_child_processes=83, actual_original_raw_frames=family_frames,
        actual_allocation_failures=6, same_process_recovery_results=6,
        original_semantic_reader_controls=8,
        complete_structural_matrix_Owner_cases=family_structural, complete_lifecycle_Owner_cases=12,
        actual_resource_limit_bytes=24 << 20,
        complete_inputs=inputs.recheck(),
        original_I64_population_and_predicates_preserved=True,
        every_original_frame_and_archived_Owner_replayed=True,
        all_original24MiB_resource_limits_retained=True,
        old_parent_numerical_qualification_transferred=False,
        all_other_acquire2440_same_image_populations_still_required=True,
        mixed_dtype_promotion_implemented=False,
        native_executed_in_this_reader=False, actual_Torch_executed_in_this_reader=False,
        general_autograd_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False)+"\n")
    print(json.dumps({key:result[key] for key in (
        "status", "profile", "functions", "source_sha256", "native", "supervised_process_count",
        "complete_comparison_stage_count", "native_input_cases", "fresh_reference_input_cases",
        "actual_allocation_failures", "original_semantic_reader_controls")}, sort_keys=True))


if __name__ == "__main__":
    main()
