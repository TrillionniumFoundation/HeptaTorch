#!/usr/bin/env python3
"""Read every original stage, raw replay, private file and cold build after the complete reduction run."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING = ROOT / "tests/nested_options_int32_public_ad_acquire_v1/binding.py"
BINDING_SHA = "fb00274a69bf6e23fa81ac1a94d8b75da0aa318f9f41748a644e2c821ea89df1"
CHECK_SHA = "c1b954dfbc638ed7b232f2c2642a751844e6139cbaddafc6e9a80ad1f55fb5f8"
REDUCTION_EXECUTE_SHA = "b7306ef114ba4f8484c566649e0d2c82b317dd1de45f66202bf74ee6f472a37f"


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def identity(raw):
    return dict(bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())


def load(path,name,pin=None):
    raw = path.read_bytes()
    need(pin is None or identity(raw)["sha256"] == pin,"entire fixed final-reader dependency")
    spec = importlib.util.spec_from_file_location(name,path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    need(path.read_bytes() == raw,"entire dependency stable during import")
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application","prefix","manifest","execution","preflight","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized complete pure final reader")
    application,prefix,manifest,execution = (
        path.resolve(strict=True) for path in
        (args.application,args.prefix,args.manifest,args.execution))
    need(not args.output.exists(),"fresh independent final verdict")
    binding = load(BINDING,"reduction2440_final_complete_binding",BINDING_SHA)
    inputs = binding.Inputs()
    inputs.read(Path(__file__))
    checker = load(HERE / "check.py","reduction2440_final_source_checker",CHECK_SHA)
    preflight = inputs.json(args.preflight)
    need(checker.check() == preflight,"all original/derived source and live-code preflights identical after execution")
    for path,fact in preflight["sources"].items():
        inputs.read(path,fact)
    constructor = load(HERE / "derive.py","reduction2440_final_coordinator")
    original,derived,proof = constructor.derive()
    coordinator,actual_proof = constructor.module(HERE / "run.py")
    need(actual_proof == proof == preflight["driver_source_inverse"],"entire actual coordinator source inverse")
    for name,expected in (("original-coordinator.py",original),("derived-coordinator.py",derived),
                          ("coordinator-wrapper.py",(HERE / "run.py").read_bytes()),
                          ("coordinator-constructor.py",(HERE / "derive.py").read_bytes())):
        need(inputs.read(execution / name) == expected,"complete executed coordinator producer retained: "+name)
    need(inputs.json(execution / "coordinator-source-inverse.json") == proof,"original full driver proof retained")
    current,inverse,binary,cold = binding.admit_application(application,inputs)
    report = inputs.json(execution / "report.json")
    reduction = load(ROOT / "tests/typed_triangle_int32_reduction_v1/execute.py",
                 "reduction2440_final_complete_populations",REDUCTION_EXECUTE_SHA)
    required = {"private-before","private-after"} | reduction.REQUIRED
    need(len(reduction.REQUIRED) == 18 and len(required) == 20
         and report["schema"] == "heptatorch.complete-reduction2440.independent-execution.v1"
         and report["status"] == "PASS_COMPLETE_REDUCTION2440_WITH_PRIVATE_AND_COLD_CUSTODY"
         and report["profile"] == "nestedint32publicadacquire_2440"
         and report["functions"] == current["functions"] == 2440
         and report["application"] == str(application)
         and report["qualification_scope"] == "complete_original_I64_and_Int32_reductions_only"
         and report["complete_current_build"] == current
         and report["source_and_reader_inverse"] == inverse and report["cold_pair"] == cold
         and report["whole_driver_derivation"] == proof
         and report["source_sha256"] == current["source_sha256"]
         and report["native_sha256"] == current["native_sha256"]
         and report["native_executed"] and report["native_execution_attempted"]
         and report["all_required_gates_completed"] and not report["failures"]
         and report["required_gate_count"] == 20 and report["required_reduction_stage_count"] == 18
         and report["host_stage_budgets"] == dict(default_seconds=5400, int32_native_seconds=14400,
                                                native_request_timeouts_unchanged=True)
         and set(report["gates"]) == set(report["processes"]) == required
         and report["native_gate_processes_started"] == report["native_gates_admitted"] ==
             ["native-i64-reduce-all","native-i64-reduce-dim","native-i64-reduce-dim-resources","native-i64-reduce-multi","native-i64-reduce-multi-controls","native-int32-reduction","native-int32-reduction-resources"]
         and not report["runtime_qualified"] and not report["general_autograd_qualified"]
         and not report["old_parent_numerical_qualification_transferred"]
         and not report["complete_69_stage_qualification_executed_here"]
         and not report["full_pytorch_rewrite_complete"],
         "complete independent eighteen-stage numerical scope with both full private gates")
    need(report["complete_private_reference_custody_before_and_after"]
         and report["complete_builds_and_source_inverses_unchanged"]
         and inputs.json(execution / "cold-pair-before.json") ==
             inputs.json(execution / "cold-pair-after.json") == cold,
         "both original cold-custody endpoints equal the complete actual readback")
    for path,fact in report["complete_inputs"].items():
        inputs.read(path,fact)
    expected = {}
    host = [sys.executable, "-I", "-S", "-B"]
    for label in ("private-before", "private-after"):
        expected[label] = ([str(prefix / "bin/python3.12"), "-I", "-B",
            str(ROOT / "tests/common2019_base270_v1/reference.py"),
            "--prefix", str(prefix), "--manifest", str(manifest),
            "--output", str(execution / (label + ".json"))],
            execution / (label + ".json"), "PASS_COMPLETE_PRIVATE_REFERENCE_INSTALLATION")
    for family, reference_status in (
        ("all", "PASS_RANKN_I64_REDUCE_PINNED_TORCH_REFERENCE"),
        ("dim", "PASS_RANKN_I64_DIM_REDUCE_PINNED_TORCH_REFERENCE"),
        ("multi", "PASS_RANKN_I64_MULTI_PINNED_TORCH_REFERENCE")):
        label = "i64-reduce-" + family
        ref, target = execution / "references" / label, execution / "native" / label
        expected["reference-" + label] = ([*host, str(ROOT / "tests/typed_triangle_int32_reduction_v1/collect_reference.py"),
            "--family", family, "--python", str(prefix / "bin/python3.12"), "--output", str(ref),
            "--lock", str(execution / "oracle.lock")], ref / "report.json", reference_status)
        common = ["--family", family, "--binary", str(binary),
                  "--build-report", str(application / "native/build.json"), "--reference", str(ref)]
        entry = str(ROOT / "tests/typed_triangle_int32_reduction_v1/entry.py")
        for mode in ("native", "replay"):
            directory = target if mode == "native" else execution / (label + "-readback")
            argv = [*host, entry, "--entry", mode, *common]
            if mode == "replay":
                argv += ["--native", str(target)]
            argv += ["--output", str(directory)]
            expected[mode + "-" + label] = (argv, directory / "i64-entry-admission.json",
                                            "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_2440")
        if family in ("dim", "multi"):
            kind = "resources" if family == "dim" else "controls"
            bounded = execution / "native" / (label + "-" + kind)
            pure = execution / (label + "-" + kind + "-readback")
            expected["native-" + label + "-" + kind] = (
                [*host, entry, "--entry", kind, *common, "--output", str(bounded)],
                bounded / "i64-entry-admission.json", "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_2440")
            expected["replay-" + label + "-" + kind] = (
                [*host, entry, "--entry", kind + "-replay", *common, "--native", str(bounded), "--output", str(pure)],
                pure / "i64-entry-admission.json", "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_2440")
    ref = execution / "references/int32-reduction"
    target = execution / "native/int32-reduction"
    expected["reference-int32-reduction"] = (
        [*host, str(ROOT / "tests/typed_triangle_int32_reduction_v1/collect_reference.py"),
         "--family", "int32", "--python", str(prefix / "bin/python3.12"), "--output", str(ref),
         "--lock", str(execution / "oracle.lock")],
        ref / "report.json", "PASS_RANKN_INT32_REDUCTION_ACTUAL_TORCH_REFERENCE")
    common = ["--binary", str(binary), "--build-report", str(application / "native/build.json"), "--reference", str(ref)]
    for mode, script, status in (
        ("native", "native.py", "PASS_COMPLETE_INT32_REDUCTION_NATIVE_2440"),
        ("resources", "resources.py", "PASS_COMPLETE_INT32_REDUCTION_ACTUAL_RESOURCES_2440")):
        suffix = "" if mode == "native" else "-resources"
        target = execution / "native" / ("int32-reduction" + suffix)
        pure = execution / ("int32-reduction" + suffix + "-readback")
        expected["native-int32-reduction" + suffix] = (
            [*host, str(ROOT / "tests/typed_triangle_int32_reduction_v1" / script), *common, "--output", str(target)],
            target / "report.json", status)
        expected["replay-int32-reduction" + suffix] = (
            [*host, str(ROOT / "tests/typed_triangle_int32_reduction_v1/replay.py"),
             "--mode", mode, "--native", str(target), "--reference", str(ref), "--output", str(pure)],
            pure / "report.json", "PASS_COMPLETE_INT32_REDUCTION_PURE_REPLAY_2440")
    need(set(expected) == required and len(expected) == 20, "complete explicit command registry")
    process_facts = {}
    for label,(argv,result_path,status) in expected.items():
        directory = execution / "processes" / label
        receipt = inputs.json(directory / "runner.json")
        need(receipt == report["processes"][label] and receipt["argv"] == argv
             and receipt["timeout_seconds"] == (14400 if label == "native-int32-reduction" else 5400)
             and receipt["started"] and receipt["exit_code"] == 0
             and receipt["stdout_EOF"] and receipt["stderr_EOF"]
             and not receipt.get("timed_out") and not receipt["forced_cleanup"]
             and not receipt["cleanup_errors"] and not receipt.get("running_descendants_after_cleanup")
             and receipt["stderr_bytes"] == 0 and receipt["stdout_bytes"] > 0
             and receipt["stderr_mirrored"] is False
             and receipt["termination_method"] == "exact-PID-starttime-and-pidfd-signals"
             and type(receipt["pid"]) is int and receipt["pid"] > 0,
             "whole original clean supervised process and exact complete command: "+label)
        for channel in ("stdout","stderr"):
            inputs.read(directory / ("runner."+channel),
                dict(bytes=receipt[channel+"_bytes"],sha256=receipt[channel+"_sha256"]))
        result = inputs.json(result_path,report["gates"][label]["report"])
        need(result["status"] == report["gates"][label]["status"] == status
             and report["gates"][label]["report_path"] == str(result_path)
             and report["gates"][label]["same_image_verified"] == label.startswith("native-"),
             "every complete original stage result matches its process and exact source scope")
        process_facts[label] = dict(pid=receipt["pid"],argv=argv,timeout_seconds=receipt["timeout_seconds"],
            receipt=identity((directory / "runner.json").read_bytes()),
            original_result=identity(result_path.read_bytes()))
    need(set(process_facts) == required,"all twenty original stage processes consumed")
    copied = inputs.json(manifest)
    before = inputs.json(execution / "private-census-before.json")
    after = inputs.json(execution / "private-census-after.json")
    actual_private = coordinator.private_census(prefix,copied)
    need(before == after == actual_private and len(actual_private) == report["private_reference_files"]
         and len(actual_private) > 12567,
         "every actual private Python/dependency/Torch file, byte, mode and physical identity still matches")
    for label in ("private-before","private-after"):
        private = inputs.json(execution / (label+".json"))
        need(private["installation_files"] == len(actual_private)
             and private["wheel_members"] == 12567
             and private["complete_wheel_member_bytes_and_modes_verified"]
             and private["all_regular_files"] and private["all_single_link"]
             and private["all_private_inodes_unique"] and private["public_installation_not_reused"],
             "both complete original private-reference admission gates")
    for relative,fact in actual_private.items():
        inputs.read(prefix / relative,{key:fact[key] for key in ("bytes","sha256")})
    integration = report["reduction_integration"]
    numerical = reduction.source_check(inputs)
    need(integration["status"] == "PASS_COMPLETE_INT32_AND_ORIGINAL_I64_REDUCTION_ON_2440"
         and set(integration["required"]) == reduction.REQUIRED and integration["functions"] == 2440
         and integration["native"] == current["artifacts"]["heptatorch"]
         and integration["source_sha256"] == current["source_sha256"]
         and integration["complete_source_preflight"] == numerical
         and integration["native_matrix_input_cases"] == integration["fresh_matrix_input_cases"] == 6172
         and integration["fresh_reduction_records"] == 486389
         and integration["complete_original_I64_inputs"] == integration["complete_new_Int32_inputs"] == 3086
         and integration["complete_original_I64_regular_calls"] == 161114
         and integration["complete_new_Int32_regular_calls"] == 325275
         and integration["all_native_processes"] == 676
         and integration["actual_I64_allocation_failures"] == 18
         and integration["actual_Int32_allocation_failures"] == 56
         and integration["complete_original_I64_predicates_preserved"]
         and integration["complete_private_installation_custody_required"]
         and integration["all_pure_readers_execute_no_runtime"]
         and integration["all_original_source_inverses_checked"]
         and integration["actual_same_image_native_and_full_raw_replay_passed"]
         and not integration["old_numerical_qualification_transferred"],
         "complete actual old/new reduction populations and accurately scoped source/private custody")
    bridge = load(ROOT / "tests/typed_triangle_int32_reduction_v1/build_binding.py", "final_reduction_build_bridge")
    context = bridge.context(application)
    need(context["current"] == current and context["inverse"] == inverse and context["cold"] == cold
         and context["build"] == integration["build"]
         and context["source_proof"] == numerical["source_proof"], "same full receiver and all whole original producer inverses")
    proof_sources = numerical["source_proof"]
    source = load(ROOT / "tests/typed_triangle_int32_reduction_v1/sources.py", "final_reduction_code_source")
    entry = load(ROOT / "tests/typed_triangle_int32_reduction_v1/entry.py", "final_whole_original_I64_entry")
    source.live_code(entry, ROOT / "tests/typed_triangle_int32_reduction_v1/entry.py")
    raw_root = args.output.resolve().with_name(args.output.stem + "-raw-replays")
    need(not raw_root.exists(), "fresh final complete pure replays")
    raw_root.mkdir(parents=True)
    raw_replays, entry_receipts = {}, {}
    def consume_inventory(directory, rows):
        found = {str(path.relative_to(directory)) for path in directory.rglob("*") if path.is_file()}
        need(set(rows) == found and not any(path.is_symlink() for path in directory.rglob("*")),
             "every original native evidence file accounted for by the complete pure reader")
        for relative, recorded in rows.items():
            path = (directory / relative).resolve(strict=True)
            need(path.is_relative_to(directory.resolve(strict=True)), "bounded native evidence file")
            inputs.read(path, {key: recorded[key] for key in ("bytes", "sha256")})
            need(path.stat().st_mode & 0o7777 == recorded["mode"], "all actual original evidence modes unchanged")

    for family in ("all", "dim", "multi"):
        label = "i64-reduce-" + family
        ref, target = execution / "references" / label, execution / "native" / label
        population = integration["populations"][family]
        need(inputs.json(ref / "report.json") == population["reference"]
             and inputs.json(target / "report.json") == population["native"]
             and inputs.json(execution / (label + "-readback/report.json")) == population["replay"],
             "same entire original I64 reference, native and pure reports")
        entries = [("replay", target, execution / (label + "-readback"), population["replay"])]
        if family in ("dim", "multi"):
            kind = "resources" if family == "dim" else "controls"
            entries.append((kind + "-replay", execution / "native" / (label + "-" + kind),
                            execution / (label + "-" + kind + "-readback"), population[kind]["replay"]))
            need(inputs.json(entries[-1][1] / "report.json") == population[kind]["native"],
                 "whole original real resource/control report")
        for mode, original_native, saved_directory, expected_report in entries:
            saved = inputs.json(saved_directory / "i64-entry-admission.json")
            expected_native_mode = {"replay": "native", "resources-replay": "resources",
                                    "controls-replay": "controls"}[mode]
            live = inputs.json(original_native / "i64-entry-admission.json")
            for admission, kind, is_native in ((saved, mode, False), (live, expected_native_mode, True)):
                need(admission["status"] == "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_2440"
                     and admission["family"] == family and admission["entry"] == kind
                     and admission["build"] == integration["build"]
                     and admission["full_receiving_build"] == current
                     and admission["complete_receiving_admission"] == inverse and admission["cold_pair"] == cold
                     and admission["complete_source_proof"] == proof_sources
                     and admission["native_executed"] == is_native and admission["pure_replay"] == (not is_native)
                     and not admission["old_image_qualification_transferred"], "entire original producing/pure program admission")
            consume_inventory(original_native, saved["original_evidence_inventory"])
            replay_directory = raw_root / (label + "-" + mode)
            old_argv = sys.argv
            try:
                sys.argv = [str(ROOT / "tests/typed_triangle_int32_reduction_v1/entry.py"),
                    "--family", family, "--entry", mode, "--binary", str(binary),
                    "--build-report", str(application / "native/build.json"),
                    "--reference", str(ref), "--native", str(original_native), "--output", str(replay_directory)]
                entry.main()
            finally:
                sys.argv = old_argv
            replayed = inputs.json(replay_directory / "report.json")
            admitted = inputs.json(replay_directory / "i64-entry-admission.json")
            need(replayed == expected_report == saved["original_output_report"]
                 and admitted["original_output_report"] == replayed
                 and admitted["complete_original_producer"] == saved["complete_original_producer"]
                 and not admitted["native_executed"] and admitted["original_evidence_unchanged"],
                 "final pure execution re-runs every unchanged original I64 numerical/Owner/raw predicate")
            consume_inventory(original_native, admitted["original_evidence_inventory"])
            key = family + ":" + mode
            raw_replays[key] = replayed
            entry_receipts[key] = dict(original=identity((saved_directory / "i64-entry-admission.json").read_bytes()),
                                       final=identity((replay_directory / "i64-entry-admission.json").read_bytes()))
        if family == "all":
            need(population["replay"]["frames"] == 4186 and population["replay"]["successful_reductions"] == 4978
                 and population["replay"]["rejected_transactions"] == 250
                 and population["replay"]["structural_matrix_cases"] == population["replay"]["structural_lifecycles"] == 7,
                 "all original omitted-dim I64 cases, lifetimes and raw frames")
        elif family == "dim":
            need(population["replay"]["frames"] == 11052 and population["replay"]["successful_reductions"] == 107888
                 and population["replay"]["rejected_transactions"] == 1207
                 and population["replay"]["structural_numeric_batches"] == 13
                 and population["resources"]["replay"]["actual_allocation_refusals"] == 16
                 and population["resources"]["replay"]["successful_recovery_reductions"] == 64,
                 "all original single-axis numeric, physical, allocation and recovery populations")
        else:
            need(population["replay"]["operations"] == population["replay"]["physical_outputs"] == 45342
                 and population["replay"]["refusals"] == 3012
                 and population["controls"]["replay"]["allocation_refusals"] == 2
                 and population["controls"]["replay"]["late_failures"] == 4,
                 "all original multi-axis physical outputs, rollback and real allocation controls")
    reader = load(ROOT / "tests/typed_triangle_int32_reduction_v1/replay.py", "final_full_int32_reduction_raw_reader")
    source.live_code(reader, ROOT / "tests/typed_triangle_int32_reduction_v1/replay.py")
    int32 = integration["populations"]["int32"]
    ref = execution / "references/int32-reduction"
    need(inputs.json(ref / "report.json") == int32["reference"]
         and int32["reference"]["cases"] == 3086 and int32["reference"]["reduction_calls"] == 325275
         and int32["reference"]["successes"] == 321811 and int32["reference"]["empty_axis_errors"] == 3464
         and int32["reference"]["invalid_axis_errors"] == 2060 and int32["reference"]["unsupported_overloads"] == 39,
         "all actual Int32 default/explicit dtype and geometry reference records")
    for mode in ("native", "resources"):
        suffix = "" if mode == "native" else "-resources"
        target = execution / "native" / ("int32-reduction" + suffix)
        saved_directory = execution / ("int32-reduction" + suffix + "-readback")
        population = int32 if mode == "native" else int32["resources"]
        actual, saved = inputs.json(target / "report.json"), inputs.json(saved_directory / "report.json")
        need(actual == population["native"] and saved == population["replay"]
             and actual["identity"]["build"] == integration["build"]
             and actual["identity"]["complete_receiving_source"] == current
             and actual["identity"]["complete_source_inverse"] == inverse
             and actual["identity"]["complete_cold_pair"] == cold
             and actual["identity"]["source_proof"] == proof_sources
             and saved["complete_source_proof"] == proof_sources and not saved["runtime_executed_here"],
             "entire actual Int32 producing and pure source/image admission")
        consume_inventory(target, inputs.json(saved_directory / "original-inventory.json", saved["original_inventory"]))
        replay_directory = raw_root / ("int32-" + mode)
        old_argv = sys.argv
        try:
            sys.argv = [str(ROOT / "tests/typed_triangle_int32_reduction_v1/replay.py"),
                        "--mode", mode, "--native", str(target), "--reference", str(ref), "--output", str(replay_directory)]
            reader.main()
        finally:
            sys.argv = old_argv
        replayed = inputs.json(replay_directory / "report.json")
        need(replayed == saved and len(replayed["semantic_controls"]["rejected"]) == 12,
             "final complete independent Int32 raw/Owner replay and all twelve actual semantic mutations")
        consume_inventory(target, inputs.json(replay_directory / "original-inventory.json", replayed["original_inventory"]))
        raw_replays["int32:" + mode] = replayed
        if mode == "native":
            need(replayed["cases"] == 3086 and replayed["operations"] == 321813
                 and replayed["physical_outputs"] == 321811 and replayed["refusals"] == 5739
                 and actual["alias_lifecycles"] == 29 and actual["native_processes"] == 98,
                 "every original Int32 matrix value, physical output and alias/refusal")
        else:
            need(actual["address_limit_bytes"] == 56 << 20 and actual["native_processes"] == 2
                 and actual["frames"] == replayed["frames"] == 166
                 and actual["actual_allocation_refusals"] == replayed["actual_allocation_refusals"] == 56
                 and actual["recovery_successful_outputs"] == replayed["operations"] == 256
                 and replayed["refusals"] == 120,
                 "complete real Int32 allocation, shape-overflow and same-process recovery gates")
    source.live_code(entry, ROOT / "tests/typed_triangle_int32_reduction_v1/entry.py")
    source.live_code(reader, ROOT / "tests/typed_triangle_int32_reduction_v1/replay.py")
    final, inverse_after, _, cold_after = binding.admit_application(application, inputs)
    need(final == current and inverse_after == inverse and cold_after == cold
         and coordinator.private_census(prefix, copied) == actual_private
         and checker.check() == preflight,
         "every full private file, both cold images, source inverse and actual producer unchanged through final replay")
    result = dict(schema="heptatorch.reduction2440.independent-final-readback.v1",
        status="PASS_COMPLETE_REDUCTION2440_ORIGINAL_I64_AND_INT32_WITH_ALL_CUSTODY",
        profile="nestedint32publicadacquire_2440", functions=2440,
        source_sha256=current["source_sha256"], native=current["artifacts"]["heptatorch"],
        qualification_scope="complete_original_I64_and_Int32_reductions_only",
        finite_reduction_populations_qualified=True, runtime_qualified=False,
        original_execution_report=identity((execution / "report.json").read_bytes()),
        full_receiving_build=current, complete_source_and_cold_admission=inverse, cold_pair=cold,
        driver_source_inverse=proof, complete_source_preflight=preflight,
        supervised_processes=process_facts, supervised_process_count=20, complete_reduction_stage_count=18,
        actual_native_stage_count=7, complete_private_reference_gates=2,
        host_stage_budgets=report["host_stage_budgets"],native_request_timeouts_unchanged=True,
        private_reference_files=len(actual_private), whole_private_census_unchanged=True,
        complete_final_raw_replays=raw_replays, complete_entry_receipts=entry_receipts,
        native_input_cases=6172, fresh_reference_input_cases=6172, reduction_matrix_calls=486389,
        actual_native_child_processes=676, original_I64_allocation_failures=18,
        Int32_allocation_failures=56, same_process_recovery_results=321,
        new_actual_semantic_reader_controls=24, complete_inputs=inputs.recheck(),
        original_I64_populations_and_predicates_preserved=True,
        every_original_frame_and_archived_Owner_replayed=True,
        old_parent_numerical_qualification_transferred=False,
        complete_69_stage_qualification_executed_here=False,
        native_executed_in_this_reader=False, actual_Torch_executed_in_this_reader=False,
        general_autograd_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: result[key] for key in (
        "status", "profile", "functions", "source_sha256", "native", "supervised_process_count",
        "complete_reduction_stage_count", "native_input_cases", "fresh_reference_input_cases",
        "original_I64_allocation_failures", "Int32_allocation_failures", "new_actual_semantic_reader_controls")},
        sort_keys=True))


if __name__ == "__main__":
    main()
