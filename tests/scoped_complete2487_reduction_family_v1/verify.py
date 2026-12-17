#!/usr/bin/env python3
"""Read every original stage and complete pure main for one full reduction family after archive restoration."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BINDING = ROOT / "tests/scoped_complete2487_compare_family_v1/native_binding.py"
BINDING_SHA = "7e92a2943369fbf5337cb108871579cb9148169ad87b7ca81c707547fb7cafe1"
ORIGINAL_CHECK_SHA = "c1b954dfbc638ed7b232f2c2642a751844e6139cbaddafc6e9a80ad1f55fb5f8"
ORIGINAL_REDUCTION_EXECUTE_SHA = "b7306ef114ba4f8484c566649e0d2c82b317dd1de45f66202bf74ee6f472a37f"
CUSTODY_IDENTITY = dict(bytes=6214, sha256="1bf11a9608af6b2b199383b882fec5feaf7988df13953fb27cb088253e7283bf")
FAMILIES = ("all", "dim", "multi", "int32")
FAMILY_COUNTS = {
    "all": dict(cases=1263, calls=5052, processes=41, allocation_failures=0, recovery_outputs=0, semantic_controls=0),
    "dim": dict(cases=1334, calls=108368, processes=44, allocation_failures=16, recovery_outputs=64, semantic_controls=0),
    "multi": dict(cases=489, calls=47694, processes=491, allocation_failures=2, recovery_outputs=1, semantic_controls=0),
    "int32": dict(cases=3086, calls=325275, processes=100, allocation_failures=56, recovery_outputs=256, semantic_controls=24),
}
FAMILY_STAGES = {
    "all": ("reference-i64-reduce-all", "native-i64-reduce-all", "replay-i64-reduce-all"),
    "dim": ("reference-i64-reduce-dim", "native-i64-reduce-dim", "replay-i64-reduce-dim",
            "native-i64-reduce-dim-resources", "replay-i64-reduce-dim-resources"),
    "multi": ("reference-i64-reduce-multi", "native-i64-reduce-multi", "replay-i64-reduce-multi",
              "native-i64-reduce-multi-controls", "replay-i64-reduce-multi-controls"),
    "int32": ("reference-int32-reduction", "native-int32-reduction", "replay-int32-reduction",
              "native-int32-reduction-resources", "replay-int32-reduction-resources"),
}
FAMILY_RAW_REPLAYS = {
    "all": ("all:replay",),
    "dim": ("dim:replay", "dim:resources-replay"),
    "multi": ("multi:replay", "multi:controls-replay"),
    "int32": ("int32:native", "int32:resources"),
}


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


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application","prefix","manifest","execution","preflight","restoration","output"):
        parser.add_argument("--"+name,type=Path,required=True)
    parser.add_argument("--family", choices=FAMILIES, required=True)
    args = parser.parse_args()
    selected_family = args.family
    selected_counts = dict(FAMILY_COUNTS[selected_family])
    selected_stages = set(FAMILY_STAGES[selected_family])
    selected_native_stages = [label for label in FAMILY_STAGES[selected_family] if label.startswith("native-")]
    selected_raw_keys = set(FAMILY_RAW_REPLAYS[selected_family])
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.dont_write_bytecode,
         "isolated unoptimized complete pure final reader")
    application,prefix,manifest,execution = (
        path.resolve(strict=True) for path in
        (args.application,args.prefix,args.manifest,args.execution))
    need(not args.output.exists(),"fresh independent final verdict")
    binding = load(BINDING,"reduction-scoped-complete2487_final_complete_binding",BINDING_SHA)
    inputs = binding.Inputs()
    inputs.read(Path(__file__))
    preflight = inputs.json(args.preflight)
    need(str(Path(__file__).resolve(strict=True)) in preflight["sources"]
         and str(HERE / "check.py") in preflight["sources"]
         and str(HERE / "population.py") in preflight["sources"]
         and str(HERE / "custody.py") in preflight["sources"],
         "the complete archived source census includes every current final-reader and family dependency")
    for path,fact in preflight["sources"].items():
        inputs.read(path,fact)
    inputs.read(ROOT / "tests/typed_triangle_int32_reduction_qualification_v1/check.py",
                dict(sha256=ORIGINAL_CHECK_SHA))
    inputs.read(ROOT / "tests/typed_triangle_int32_reduction_v1/execute.py",
                dict(sha256=ORIGINAL_REDUCTION_EXECUTE_SHA))
    inputs.read(ROOT / "tests/typed_triangle_int32_reduction_qualification_v1/verify.py",
                dict(bytes=29198, sha256="0691b79efb6ab3249649c82151bcc5d168e5a1b43046c2f4d221db29a46812f5"))
    checker = load(HERE / "check.py","reduction-scoped-complete2487_family_final_source_checker",
                   preflight["sources"][str(HERE / "check.py")]["sha256"])
    need(canonical(checker.check()) == canonical(preflight),
         "all original/derived source and live-code preflights identical after execution")
    constructor = load(HERE / "derive.py","reduction-scoped-complete2487_final_coordinator")
    original,derived,proof = constructor.derive()
    coordinator,actual_proof = constructor.module(HERE / "run.py")
    need(canonical(actual_proof) == canonical(proof) == canonical(preflight["driver_source_inverse"]),
         "entire actual coordinator source inverse")
    for name,expected in (("original-coordinator.py",original),("derived-coordinator.py",derived),
                          ("coordinator-wrapper.py",(HERE / "run.py").read_bytes()),
                          ("coordinator-constructor.py",(HERE / "derive.py").read_bytes())):
        need(inputs.read(execution / name) == expected,"complete executed coordinator producer retained: "+name)
    need(canonical(inputs.json(execution / "coordinator-source-inverse.json")) == canonical(proof),
         "original full driver proof retained")
    current,inverse,binary,cold = binding.admit_application(application,inputs)
    report = inputs.json(execution / "report.json")
    def admit_physical(rows, count):
        need(type(rows) is list and len(rows) == count,
             "every complete physical admission has its exact original or current host-local census")
        for row in rows:
            need(binding.paired_content_receipt(row) == inverse["complete_paired_build_admission_content"],
                 "every full physical receipt retains all fields and matches the exact shared content/mode receipt")
        return rows

    def pure_physical(path):
        value = inputs.json(path)
        need(set(value) == {"schema", "complete_historical_native_physical_admissions",
                "complete_current_pure_physical_admissions", "complete_paired_build_admission_content",
                "all_original_physical_admissions_retained", "physical_stat_fields_are_host_local",
                "projected_field", "original_numeric_report_fields_unchanged",
                "original_numerical_qualification_transferred"}
             and value["schema"] == "heptatorch.scoped-complete2487.reduction-pure-physical-admission.v1"
             and value["complete_paired_build_admission_content"] == inverse["complete_paired_build_admission_content"]
             and value["all_original_physical_admissions_retained"] is True
             and value["physical_stat_fields_are_host_local"] is True
             and value["projected_field"] == "complete_input_bindings.<absolute-path>.stat"
             and value["original_numeric_report_fields_unchanged"] is True
             and value["original_numerical_qualification_transferred"] is False,
             "the complete pure physical sidecar retains its exact whole-field contract")
        admit_physical(value["complete_historical_native_physical_admissions"], 1)
        admit_physical(value["complete_current_pure_physical_admissions"], 1)
        return value

    execution_physical = admit_physical(report["complete_receiving_physical_admissions"], 2)
    need(execution_physical[0] == execution_physical[1]
         and report["all_complete_physical_admissions_retained"] is True
         and report["complete_local_physical_admissions_before_after_equal"] is True
         and report["physical_stat_fields_are_host_local"] is True
         and report["projected_field"] == "complete_input_bindings.<absolute-path>.stat",
         "complete historical before/after physical fields remain identical on the producer host")
    admit_physical(inputs.physical_admissions, 1)
    physical_entries, physical_pure_sidecars = {}, {}
    reduction = load(HERE / "population.py", "reduction-scoped-complete2487_final_selected_complete_population",
                     preflight["sources"][str(HERE / "population.py")]["sha256"])
    population_code = reduction.census()
    for family in FAMILIES:
        need(set(reduction.family_required(family)) == set(FAMILY_STAGES[family])
             and canonical(reduction.family_counts(family)) == canonical(FAMILY_COUNTS[family]),
             "every family has the complete independently specified original stage and numerical denominator")
    all_reduction_stages = set().union(*(set(FAMILY_STAGES[family]) for family in FAMILIES))
    required = {"private-before","private-after"} | selected_stages
    need(len(all_reduction_stages) == 18
         and len(required) == len(selected_stages) + 2
         and report["schema"] == "heptatorch.reduction-scoped-complete2487.family-execution.v1"
         and report["status"] == "PASS_COMPLETE_REDUCTION_SCOPED_COMPLETE2487_FAMILY_WITH_PRIVATE_AND_COLD_CUSTODY"
         and report["family"] == selected_family
         and report["other_families_executed_here"] is False
         and report["profile"] == "scoped-complete2487-v1"
         and report["functions"] == current["functions"] == 2487
         and report["application"] == str(application)
         and report["qualification_scope"] == "complete_selected_original_reduction_family_only"
         and canonical(report["complete_current_build"]) == canonical(current)
         and canonical(report["source_and_reader_inverse"]) == canonical(inverse)
         and canonical(report["cold_pair"]) == canonical(cold)
         and canonical(report["whole_driver_derivation"]) == canonical(proof)
         and canonical(report["family_source_preflight"]) == canonical(preflight)
         and canonical(report["actual_population_code"]) == canonical(population_code)
         and report["source_sha256"] == current["source_sha256"]
         and report["native_sha256"] == current["native_sha256"]
         and report["native_executed"] and report["native_execution_attempted"]
         and report["all_required_gates_completed"] and not report["failures"]
         and report["required_gate_count"] == len(required)
         and report["required_reduction_stage_count"] == len(selected_stages)
         and report["native_case_total_excluding_controls"] == report["fresh_reference_cases"] == selected_counts["cases"]
         and report["native_reduction_matrix_calls"] == selected_counts["calls"]
         and report["native_processes"] == selected_counts["processes"]
         and report["actual_allocation_failures"] == selected_counts["allocation_failures"]
         and report["same_process_recovery_results"] == selected_counts["recovery_outputs"]
         and report["semantic_reader_controls"] == selected_counts["semantic_controls"]
         and report["complete_family_sources_and_actual_population_unchanged"]
         and report["host_stage_budgets"] == dict(default_seconds=5400, int32_native_seconds=14400,
                                                native_request_timeouts_unchanged=True)
         and set(report["gates"]) == set(report["processes"]) == required
         and report["native_gate_processes_started"] == report["native_gates_admitted"] == selected_native_stages
         and not report["runtime_qualified"] and not report["general_autograd_qualified"]
         and not report["old_parent_numerical_qualification_transferred"]
         and not report["complete_69_stage_qualification_executed_here"]
         and not report["full_pytorch_rewrite_complete"],
         "one complete selected numerical family with both complete historical private gates")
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
        expected["reference-" + label] = ([*host, str(ROOT / "tests/scoped_complete2487_reduction_v1/collect_reference.py"),
            "--family", family, "--python", str(prefix / "bin/python3.12"), "--output", str(ref),
            "--lock", str(execution / "oracle.lock")], ref / "report.json", reference_status)
        common = ["--family", family, "--binary", str(binary),
                  "--build-report", str(application / "cold-a/build.json"), "--reference", str(ref)]
        entry = str(ROOT / "tests/scoped_complete2487_reduction_v1/entry.py")
        for mode in ("native", "replay"):
            directory = target if mode == "native" else execution / (label + "-readback")
            argv = [*host, entry, "--entry", mode, *common]
            if mode == "replay":
                argv += ["--native", str(target)]
            argv += ["--output", str(directory)]
            expected[mode + "-" + label] = (argv, directory / "i64-entry-admission.json",
                                            "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_SCOPED_COMPLETE2487")
        if family in ("dim", "multi"):
            kind = "resources" if family == "dim" else "controls"
            bounded = execution / "native" / (label + "-" + kind)
            pure = execution / (label + "-" + kind + "-readback")
            expected["native-" + label + "-" + kind] = (
                [*host, entry, "--entry", kind, *common, "--output", str(bounded)],
                bounded / "i64-entry-admission.json", "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_SCOPED_COMPLETE2487")
            expected["replay-" + label + "-" + kind] = (
                [*host, entry, "--entry", kind + "-replay", *common, "--native", str(bounded), "--output", str(pure)],
                pure / "i64-entry-admission.json", "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_SCOPED_COMPLETE2487")
    ref = execution / "references/int32-reduction"
    target = execution / "native/int32-reduction"
    expected["reference-int32-reduction"] = (
        [*host, str(ROOT / "tests/scoped_complete2487_reduction_v1/collect_reference.py"),
         "--family", "int32", "--python", str(prefix / "bin/python3.12"), "--output", str(ref),
         "--lock", str(execution / "oracle.lock")],
        ref / "report.json", "PASS_RANKN_INT32_REDUCTION_ACTUAL_TORCH_REFERENCE")
    common = ["--binary", str(binary), "--build-report", str(application / "cold-a/build.json"), "--reference", str(ref)]
    for mode, script, status in (
        ("native", "native.py", "PASS_COMPLETE_INT32_REDUCTION_NATIVE_LEGACY_SESSION2487"),
        ("resources", "resources.py", "PASS_COMPLETE_INT32_REDUCTION_ACTUAL_RESOURCES_LEGACY_SESSION2487")):
        suffix = "" if mode == "native" else "-resources"
        target = execution / "native" / ("int32-reduction" + suffix)
        pure = execution / ("int32-reduction" + suffix + "-readback")
        expected["native-int32-reduction" + suffix] = (
            [*host, str(ROOT / "tests/scoped_complete2487_reduction_v1" / script), *common, "--output", str(target)],
            target / "report.json", status)
        expected["replay-int32-reduction" + suffix] = (
            [*host, str(ROOT / "tests/scoped_complete2487_reduction_v1/replay.py"),
             "--mode", mode, "--native", str(target), "--reference", str(ref), "--output", str(pure)],
            pure / "report.json", "PASS_COMPLETE_INT32_REDUCTION_PURE_REPLAY_LEGACY_SESSION2487")
    need(set(expected) == {"private-before","private-after"} | all_reduction_stages
         and len(expected) == 20, "complete original explicit twenty-command registry retained")
    expected = {label: command for label,command in expected.items() if label in required}
    need(set(expected) == required and len(expected) == len(selected_stages) + 2,
         "only the selected complete family and its two original private commands were executed")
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
    need(set(process_facts) == required,"every original process for the complete selected family consumed")
    copied = inputs.json(manifest)
    before = inputs.json(execution / "private-census-before.json")
    after = inputs.json(execution / "private-census-after.json")
    inputs.read(HERE / "custody.py", CUSTODY_IDENTITY)
    custody = load(HERE / "custody.py", "reduction-scoped-complete2487_family_restored_private_custody",
                   CUSTODY_IDENTITY["sha256"])
    actual_private,current_copied,private_custody = custody.admit(
        prefix,copied,before,after,args.restoration,coordinator,inputs)
    need(before == after and len(actual_private) == report["private_reference_files"]
         and len(actual_private) > 12567,
         "all historical private bytes, modes and physical identities are preserved, and all restored files are independently admitted")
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
    need(integration["schema"] == "heptatorch.reduction-scoped-complete2487.family-population.v1"
         and integration["status"] == "PASS_COMPLETE_SELECTED_REDUCTION_FAMILY_ON_SCOPED_COMPLETE2487"
         and integration["family"] == selected_family
         and not integration["other_families_executed_here"]
         and canonical(integration["selected_population_counts"]) == canonical(selected_counts)
         and integration["same_process_recovery_outputs"] == selected_counts["recovery_outputs"]
         and integration["semantic_reader_controls"] == selected_counts["semantic_controls"]
         and set(integration["required"]) == selected_stages and integration["functions"] == 2487
         and set(integration["populations"]) == {selected_family}
         and integration["native"] == current["artifacts"]["heptatorch"]
         and integration["source_sha256"] == current["source_sha256"]
         and canonical(integration["complete_source_preflight"]) == canonical(numerical)
         and integration["native_matrix_input_cases"] == integration["fresh_matrix_input_cases"] == selected_counts["cases"]
         and integration["fresh_reduction_records"] == selected_counts["calls"]
         and integration["complete_original_I64_inputs"] == (0 if selected_family == "int32" else selected_counts["cases"])
         and integration["complete_new_Int32_inputs"] == (selected_counts["cases"] if selected_family == "int32" else 0)
         and integration["complete_original_I64_regular_calls"] == (0 if selected_family == "int32" else selected_counts["calls"])
         and integration["complete_new_Int32_regular_calls"] == (selected_counts["calls"] if selected_family == "int32" else 0)
         and integration["all_native_processes"] == selected_counts["processes"]
         and integration["actual_I64_allocation_failures"] == (0 if selected_family == "int32" else selected_counts["allocation_failures"])
         and integration["actual_Int32_allocation_failures"] == (selected_counts["allocation_failures"] if selected_family == "int32" else 0)
         and integration["complete_original_I64_predicates_preserved"]
         and integration["complete_private_installation_custody_required"]
         and integration["all_pure_readers_execute_no_runtime"]
         and integration["all_original_source_inverses_checked"]
         and integration["actual_same_image_native_and_full_raw_replay_passed"]
         and not integration["old_numerical_qualification_transferred"],
         "all applicable original selected-family populations and the complete unchanged numerical/private source scope")
    bridge = load(ROOT / "tests/scoped_complete2487_reduction_v1/build_binding.py", "final_reduction_build_bridge")
    context = bridge.context(application)
    need(context["current"] == current and context["inverse"] == inverse and context["cold"] == cold
         and context["build"] == integration["build"]
         and context["source_proof"] == numerical["source_proof"], "same full receiver and all whole original producer inverses")
    proof_sources = numerical["source_proof"]
    source = load(ROOT / "tests/scoped_complete2487_reduction_v1/sources.py", "final_reduction_code_source")
    entry = load(ROOT / "tests/scoped_complete2487_reduction_v1/entry.py", "final_whole_original_I64_entry")
    source.live_code(entry, ROOT / "tests/scoped_complete2487_reduction_v1/entry.py")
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

    for family in (name for name in ("all", "dim", "multi") if name == selected_family):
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
                need(admission["status"] == "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_SCOPED_COMPLETE2487"
                     and admission["family"] == family and admission["entry"] == kind
                     and admission["build"] == integration["build"]
                     and admission["full_receiving_build"] == current
                     and admission["complete_receiving_admission"] == inverse and admission["cold_pair"] == cold
                     and admission["complete_source_proof"] == proof_sources
                     and admission["native_executed"] == is_native and admission["pure_replay"] == (not is_native)
                     and not admission["old_image_qualification_transferred"], "entire original producing/pure program admission")
                admit_physical(admission["complete_receiving_physical_admissions"], 1)
                need(admission["complete_physical_admissions_retained"] is True
                     and admission["physical_stat_fields_are_host_local"] is True,
                     "whole original entry physical receipts are never replaced by the cross-host content view")
            consume_inventory(original_native, saved["original_evidence_inventory"])
            replay_directory = raw_root / (label + "-" + mode)
            old_argv = sys.argv
            try:
                sys.argv = [str(ROOT / "tests/scoped_complete2487_reduction_v1/entry.py"),
                    "--family", family, "--entry", mode, "--binary", str(binary),
                    "--build-report", str(application / "cold-a/build.json"),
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
            admit_physical(admitted["complete_receiving_physical_admissions"], 1)
            need(admitted["complete_physical_admissions_retained"] is True
                 and admitted["physical_stat_fields_are_host_local"] is True,
                 "the fresh pure entry retains its complete independently executed local physical admission")
            consume_inventory(original_native, admitted["original_evidence_inventory"])
            key = family + ":" + mode
            physical_entries[key] = dict(
                original_native=live["complete_receiving_physical_admissions"],
                original_pure=saved["complete_receiving_physical_admissions"],
                final_pure=admitted["complete_receiving_physical_admissions"])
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
    if selected_family == "int32":
        reader = load(ROOT / "tests/scoped_complete2487_reduction_v1/replay.py", "final_full_int32_reduction_raw_reader")
        source.live_code(reader, ROOT / "tests/scoped_complete2487_reduction_v1/replay.py")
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
            admit_physical(actual["identity"]["complete_receiving_physical_admissions"], 1)
            need(actual["identity"]["complete_physical_admissions_retained"] is True
                 and actual["identity"]["physical_stat_fields_are_host_local"] is True,
                 "the complete native Int32 physical admission remains retained")
            saved_physical = pure_physical(saved_directory / "current-physical-admission.json")
            need(saved_physical["complete_historical_native_physical_admissions"] ==
                 actual["identity"]["complete_receiving_physical_admissions"],
                 "the saved pure sidecar binds every complete original native physical field")
            consume_inventory(target, inputs.json(saved_directory / "original-inventory.json", saved["original_inventory"]))
            replay_directory = raw_root / ("int32-" + mode)
            old_argv = sys.argv
            try:
                sys.argv = [str(ROOT / "tests/scoped_complete2487_reduction_v1/replay.py"),
                            "--mode", mode, "--native", str(target), "--reference", str(ref), "--output", str(replay_directory)]
                reader.main()
            finally:
                sys.argv = old_argv
            replayed = inputs.json(replay_directory / "report.json")
            need(replayed == saved and len(replayed["semantic_controls"]["rejected"]) == 12,
                 "final complete independent Int32 raw/Owner replay and all twelve actual semantic mutations")
            consume_inventory(target, inputs.json(replay_directory / "original-inventory.json", replayed["original_inventory"]))
            final_physical = pure_physical(replay_directory / "current-physical-admission.json")
            need(final_physical["complete_historical_native_physical_admissions"] ==
                 actual["identity"]["complete_receiving_physical_admissions"],
                 "the fresh pure sidecar preserves the entire original native physical receipt")
            physical_pure_sidecars["int32:" + mode] = dict(
                original=saved_physical, final=final_physical)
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
    source.live_code(entry, ROOT / "tests/scoped_complete2487_reduction_v1/entry.py")
    if selected_family == "int32":
        source.live_code(reader, ROOT / "tests/scoped_complete2487_reduction_v1/replay.py")
    need(set(raw_replays) == selected_raw_keys
         and set(entry_receipts) == (selected_raw_keys if selected_family != "int32" else set()),
         "every applicable complete original pure main ran, with no fabricated Int32 entry-admission receipt")
    selected_population = integration["populations"][selected_family]
    selected_native = selected_population["native"]
    selected_reference = selected_population["reference"]
    need(selected_native["cases"] == selected_reference["cases"] == selected_counts["cases"]
         and selected_native["reduction_calls"] == selected_reference["reduction_calls"] == selected_counts["calls"],
         "selected native and actual Torch reports independently agree on every full input and regular reduction record")
    actual_processes = selected_native["native_processes"]
    actual_allocation_failures = actual_recovery_outputs = actual_semantic_controls = 0
    if selected_family == "dim":
        # The unchanged original resource main and full raw reader consume one
        # real child, represented by its one complete original transport.
        resource_transport = inputs.json(
            execution / "native/i64-reduce-dim-resources/native/transport/transport.json")
        need(resource_transport["frames"] == 26 and resource_transport["exit_code"] == 0
             and resource_transport["executable_sha256"] == current["native_sha256"],
             "the single original dimension-resource process is the exact current image")
        actual_processes += 1
        actual_allocation_failures = raw_replays["dim:resources-replay"]["actual_allocation_refusals"]
        actual_recovery_outputs = raw_replays["dim:resources-replay"]["successful_recovery_reductions"]
    elif selected_family == "multi":
        control_native = selected_population["controls"]["native"]
        actual_processes += control_native["native_processes"]
        actual_allocation_failures = raw_replays["multi:controls-replay"]["allocation_refusals"]
        actual_recovery_outputs = control_native["results"]["resource"]["post_failure_small_operation_successes"]
    elif selected_family == "int32":
        resource_native = selected_population["resources"]["native"]
        actual_processes += resource_native["native_processes"]
        actual_allocation_failures = raw_replays["int32:resources"]["actual_allocation_refusals"]
        actual_recovery_outputs = resource_native["recovery_successful_outputs"]
        actual_semantic_controls = sum(len(raw_replays[key]["semantic_controls"]["rejected"])
                                       for key in selected_raw_keys)
    need((actual_processes, actual_allocation_failures, actual_recovery_outputs, actual_semantic_controls) ==
         tuple(selected_counts[name] for name in
               ("processes", "allocation_failures", "recovery_outputs", "semantic_controls")),
         "all selected process, real allocation-refusal, recovery and semantic-control counts independently match the original full family")
    final, inverse_after, _, cold_after = binding.admit_application(application, inputs)
    need(final == current and inverse_after == inverse and cold_after == cold
         and coordinator.private_census(prefix, current_copied) == actual_private
         and canonical(checker.check()) == canonical(preflight)
         and canonical(reduction.census()) == canonical(population_code)
         and canonical(reduction.source_check(inputs)) == canonical(numerical),
         "every full private file, both cold images, source inverse and actual producer unchanged through final replay")
    current_physical = admit_physical(inputs.physical_admissions, 2)
    need(current_physical[0] == current_physical[1]
         and set(physical_entries) == (selected_raw_keys if selected_family != "int32" else set())
         and set(physical_pure_sidecars) == (selected_raw_keys if selected_family == "int32" else set()),
         "all current physical before/after fields and every selected complete raw reader receipt are retained")
    result = dict(schema="heptatorch.reduction-scoped-complete2487.family-final-readback.v1",
        status="PASS_COMPLETE_REDUCTION_SCOPED_COMPLETE2487_FAMILY_WITH_ALL_CUSTODY",
        profile="scoped-complete2487-v1", functions=2487, family=selected_family,
        source_sha256=current["source_sha256"], native=current["artifacts"]["heptatorch"],
        qualification_scope="complete_selected_original_reduction_family_only",
        other_families_executed_here=False, selected_family_counts=selected_counts,
        finite_reduction_populations_qualified=True, runtime_qualified=False,
        original_execution_report=identity((execution / "report.json").read_bytes()),
        full_receiving_build=current, complete_source_and_cold_admission=inverse, cold_pair=cold,
        complete_execution_physical_admissions=execution_physical,
        complete_current_reader_physical_admissions=current_physical,
        complete_I64_entry_physical_admissions=physical_entries,
        complete_Int32_pure_physical_sidecars=physical_pure_sidecars,
        complete_local_reader_physical_before_after_equal=True,
        complete_historical_physical_before_after_equal=True,
        all_physical_receipt_fields_retained=True,
        only_shared_input_stat_fields_projected_for_cross_host_equality=True,
        projected_field="complete_input_bindings.<absolute-path>.stat",
        driver_source_inverse=proof, complete_source_preflight=preflight,
        complete_actual_family_source_preflight=preflight, complete_actual_population_code=population_code,
        complete_restoration_custody=private_custody,
        supervised_processes=process_facts, supervised_process_count=len(required),
        complete_reduction_stage_count=len(selected_stages),
        actual_native_stage_count=len(selected_native_stages), complete_private_reference_gates=2,
        host_stage_budgets=report["host_stage_budgets"],native_request_timeouts_unchanged=True,
        private_reference_files=len(actual_private), whole_private_census_unchanged=True,
        historical_and_restored_private_custody_kept_distinct=True,
        complete_final_raw_replays=raw_replays, complete_entry_receipts=entry_receipts,
        complete_final_pure_main_count=len(raw_replays),
        complete_original_command_registry_count=20, complete_original_reduction_stage_source_count=18,
        native_input_cases=selected_counts["cases"], fresh_reference_input_cases=selected_counts["cases"],
        reduction_matrix_calls=selected_counts["calls"], actual_native_child_processes=actual_processes,
        original_I64_allocation_failures=(0 if selected_family == "int32" else actual_allocation_failures),
        Int32_allocation_failures=(actual_allocation_failures if selected_family == "int32" else 0),
        same_process_recovery_results=actual_recovery_outputs,
        new_actual_semantic_reader_controls=actual_semantic_controls, complete_inputs=inputs.recheck(),
        original_I64_populations_and_predicates_preserved=True,
        every_original_frame_and_archived_Owner_replayed=True,
        old_parent_numerical_qualification_transferred=False,
        complete_69_stage_qualification_executed_here=False,
        native_executed_in_this_reader=False, actual_Torch_executed_in_this_reader=False,
        full_reduction_compatibility_contract="HOLD", general_dtype_promotion_qualified=False,
        general_autograd_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2, allow_nan=False) + "\n")
    print(json.dumps({key: result[key] for key in (
        "status", "profile", "functions", "family", "source_sha256", "native", "supervised_process_count",
        "complete_reduction_stage_count", "native_input_cases", "fresh_reference_input_cases",
        "original_I64_allocation_failures", "Int32_allocation_failures", "new_actual_semantic_reader_controls")},
        sort_keys=True))


if __name__ == "__main__":
    main()
