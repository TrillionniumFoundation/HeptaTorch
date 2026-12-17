"""Run both complete I64 and signed32 comparison populations on one fully admitted2487 image."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "sources.py": "a567f69a3ea7dbce1e5b765d0ba01cf6693635f2592662013803232a0f38325d",
    "preflight.py": "980e5c83e60c7f814e30d25e43891341c2f076bce529f090729a8bcc51076276",
    "entry.py": "75025cf7ca471d715d5c95b4565f0454a8d59fc11615d447f7f4a83d0ecabc2f",
    "build_binding.py": "d38db5c009be89b0176db796d7dc47faf1aeeb55192ee58a26c9b238645cc63c"
}
REQUIRED = {
    "reference-i64-compare", "native-i64-compare", "replay-i64-compare",
    "reader-controls-i64-compare", "native-resources-i64-compare", "replay-resources-i64-compare",
    "reference-int32-compare", "native-int32-compare", "replay-int32-compare",
    "reader-controls-int32-compare", "native-resources-int32-compare", "replay-resources-int32-compare",
}
CONTROL_NAMES = {
    "Bool_value_bit", "output_dtype", "output_stride", "output_aliases_input",
    "outputs_alias_each_other", "wrong_response_opcode", "unknown_comparison_action", "nonzero_reserved_word",
}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def source_check(inputs=None):
    for name, pin in PINS.items():
        need(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == pin,
             "exact complete comparison entry dependency: " + name)
        if inputs is not None:
            inputs.read(HERE / name, dict(sha256=pin))
    if inputs is not None:
        inputs.read(HERE / "execute.py")
    return load(HERE / "preflight.py", "comparison_whole_source_preflight").check(inputs)


def execute(stage, inputs, application, prefix, wheel, binary, baseline, references, native, output):
    need(__debug__ and len(REQUIRED) == 12, "both complete six-stage comparison populations")
    preflight = source_check(inputs)
    proof = preflight["complete_source_proof"]
    source = load(HERE / "sources.py", "comparison_source_receiver")
    bridge = load(HERE / "build_binding.py", "comparison_full2487_receiver")
    application, prefix = Path(application).resolve(strict=True), Path(prefix).resolve(strict=True)
    wheel, binary = Path(wheel).resolve(strict=True), Path(binary).resolve(strict=True)
    references, native, output = Path(references), Path(native), Path(output)
    context = bridge.context(application)
    need(context["current"] == baseline and context["source_proof"] == proof
         and context["binary"] == binary == application / "cold-a/heptatorch"
         and baseline["functions"] == 2487 and wheel == prefix / "pytorch-reference-wheel.whl",
         "all comparison stages use the same full source, actual primary ELF and private interpreter")
    view, build_path = context["build"], context["build_report"]
    need(context["bind_build"](build_path, binary) == view, "all ten original build fields have actual current values")
    completed = set()
    def selected(label, *args, **kwargs):
        need(label in REQUIRED and label not in completed, "exact complete comparison stage census")
        report = stage(label, *args, **kwargs)
        completed.add(label)
        return report

    def inventory(directory, reader_output, admission):
        path = reader_output / "input-inventory.json"
        rows = inputs.json(path, admission["input_inventory"])
        names = {row["path"] for row in rows}
        actual = set()
        for item in directory.rglob("*"):
            need(not item.is_symlink(), "ordinary immutable complete native evidence")
            if item.is_file():
                actual.add(item.relative_to(directory).as_posix())
            else:
                need(item.is_dir(), "no special native evidence entry")
        need(len(rows) == len(names) == admission["complete_original_native_files_read"]
             and names == actual, "every original native evidence file belongs to the pure readback")
        for row in rows:
            item = (directory / row["path"]).resolve(strict=True)
            need(item.is_relative_to(directory.resolve(strict=True)), "bounded original native evidence path")
            inputs.read(item, {key:row[key] for key in ("bytes", "sha256")})
        return dict(files=len(rows), inventory=source.identity(path.read_bytes()))

    populations = {}
    for dtype in ("i64", "int32"):
        original = dtype == "i64"
        folder, tag = (source.I64, "I64") if original else (HERE, "INT32")
        cases, calls = (2566, 15396) if original else (2569, 15414)
        successes, frames, operations, refusals, structural = (
            (15012, 8491, 15090, 728, 179) if original else (15030, 8539, 15108, 764, 182))
        label = dtype + "-compare"
        ref, target = references / label, native / label
        resource = native / (label+"-resources")
        readback, controls = output / (label+"-readback"), output / (label+"-reader-controls")
        resource_readback = output / (label+"-resources-readback")
        reference = selected("reference-"+label,
            (folder / "collect_reference.py").relative_to(ROOT).as_posix(),
            ["--python", prefix / "bin/python3.12", "--output", ref],
            ref / "report.json", "PASS_RANKN_"+tag+"_COMPARE_PINNED_TORCH_REFERENCE",
            dict(cases=cases, calls=calls, successes=successes, expected_broadcast_errors=384,
                 torch_version="2.15.0+cpu", torch_git="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e",
                 cpu_capability="AVX2", native_executed=False))
        reader = load(folder / "replay.py", "complete_"+dtype+"_comparison_reference_reader")
        rows, rebound = reader.reference_rows(ref)
        qualifier = load(folder / "qualify.py", "complete_"+dtype+"_comparison_reference_binding")
        bound_rows, reference_binding = qualifier.bind_reference(ref)
        need(rebound == reference and rows == bound_rows and len(rows) == cases
             and Path(reference["executable"]).resolve(strict=True) ==
                 (prefix / "bin/python3.12").resolve(strict=True),
             "every actual complete Torch observation and source came from this selected private interpreter")
        process = inputs.json(ref / "process.json")
        need(process["command"] == [str(prefix / "bin/python3.12"), "-I", "-B",
                                   str(folder / "reference.py"), "--output", str(ref.resolve())]
             and process["collector_sha256"] == source.identity((folder / "collect_reference.py").read_bytes())["sha256"]
             and process["exit_code"] == 0 and process["stderr_bytes"] == 0
             and isinstance(reference["process_id"], int) and reference["process_id"] > 0,
             "whole original collector and actual private Torch process, not a model reference")
        reference_files = {item.name for item in ref.iterdir() if item.is_file()}
        need(reference_files == {"report.json", "observations.jsonl", "process.json",
                                 "process.stdout", "process.stderr", "provenance.json"}
             and not any(item.is_symlink() or not item.is_file() for item in ref.iterdir()),
             "all six complete original actual-reference artifacts retained")
        for item in sorted(ref.iterdir()):
            inputs.read(item)
        inputs.read(prefix / "bin/python3.12")
        common = ["--dtype", dtype, "--binary", binary, "--build-report", build_path, "--reference", ref]
        actual = selected("native-"+label, "tests/scoped_complete2487_compare_v1/entry.py",
            ["--entry", "native", *common, "--output", target], target / "report.json",
            "PASS_RANKN_"+tag+"_COMPARE_NATIVE_TORCH_AND_LIFECYCLE",
            dict(cases=cases, calls=calls, full_matrix=True, frames=frames, native_processes=82,
                 native_executed=True, torch_executed_separately=True, model_execution_used=False,
                 lifecycle_cases=12, positive_local_reference_chains=6, late_failure_transactions=8,
                 default_torch_stride_identity_claimed=True, allocation_pressure_gate_complete=False),
            image_path="identity.build.native_sha256")
        need(actual["identity"]["build"] == view and actual["identity"]["reference"] == reference_binding
             and actual["identity"]["sources"]["qualify.py"] ==
                 source.identity((folder / "qualify.py").read_bytes())["sha256"]
             and actual["identity"]["sources"]["build_binding.py"] ==
                 source.identity((folder / "build_binding.py").read_bytes())["sha256"]
             and actual["default_stride_differences"] == reference["default_stride_differences"]
             and [run["name"] for run in actual["runs"]] ==
                 [*(f"batch-{index:03d}" for index in range(81)), "lifecycle-and-refusals"]
             and all(run["exit_code"] == 0 for run in actual["runs"]),
             "all original matrix, alias, lifetime, rollback and refusal processes on this actual image")
        replayed = selected("replay-"+label, "tests/scoped_complete2487_compare_v1/entry.py",
            ["--entry", "replay", *common, "--native", target, "--output", readback],
            readback / "report.json", "PASS_INDEPENDENT_RANKN_"+tag+"_COMPARE_EVIDENCE_REPLAY",
            dict(frames=frames, successful_operations=operations, rejected_transactions=refusals,
                 readonly_transactions=25, physical_matrix_cases=structural, physical_lifecycles=12,
                 native_cases=cases, native_processes=82, torch_calls=calls,
                 runtime_executed_here=False, recovered_previous_execution=True,
                 original_native_execution_verified=True, original_reference_execution_verified=True,
                 allocation_pressure_gate_complete=False))
        need(replayed["native_report_sha256"] == source.identity((target / "report.json").read_bytes())["sha256"]
             and replayed["torch_observations_sha256"] == reference["observations_sha256"]
             and replayed["replay_source_sha256"] == source.identity((folder / "replay.py").read_bytes())["sha256"]
             and replayed["rollback_bytes"] == actual["rollback_bytes"] > 0
             and replayed["readonly_bytes"] == actual["readonly_bytes"] > 0
             and replayed["default_stride_differences"] == reference["default_stride_differences"],
             "all original raw frames, physical values and complete Owner rollback/readonly evidence replayed")
        controlled = selected("reader-controls-"+label, "tests/scoped_complete2487_compare_v1/entry.py",
            ["--entry", "reader-controls", *common, "--native", target, "--output", controls],
            controls / "report.json", "PASS_ACTUAL_FRAME_REPLAY_CONTROLS",
            dict(runtime_executed_here=False, recovered_previous_execution=True))
        need(len(controlled["controls"]) == 9
             and controlled["controls"][0] == dict(name="original_actual_frame", accepted=True)
             and {item["name"] for item in controlled["controls"][1:]} == CONTROL_NAMES
             and all(item["rejected"] and isinstance(item["reason"], str) for item in controlled["controls"][1:])
             and controlled["native_report_sha256"] == source.identity((target / "report.json").read_bytes())["sha256"]
             and controlled["replay_sha256"] == source.identity((folder / "replay.py").read_bytes())["sha256"],
             "all eight unchanged actual-frame mutations rejected after accepting the unaltered original")
        pressured = selected("native-resources-"+label, "tests/scoped_complete2487_compare_v1/entry.py",
            ["--entry", "native-resources", *common, "--output", resource], resource / "report.json",
            "PASS_NATIVE_BOOL_ALLOCATION_FAILURE_AND_RECOVERY",
            dict(native_executed_here=True, torch_executed_here=False,
                 rank=64, output_elements=16777216, output_payload_bytes=16777216,
                 actual_address_limit_bytes=24 << 20, failed_actions=[1,2,3,4,5,6],
                 recovery_case="r64-permuted-wrap", recovery_successes=6, frames=11, exit_code=0),
            image_path="source_and_build.native_sha256")
        need(pressured["source_and_build"] == view and pressured["reference"] == reference_binding
             and pressured["recorder_sha256"] == source.identity((folder / "resources.py").read_bytes())["sha256"]
             and pressured["rollback_bytes"] > 0 and pressured["owner_records"] > 0,
             "the complete original24MiB allocation gate and same-child recovery ran the current image")
        pressure_read = selected("replay-resources-"+label, "tests/scoped_complete2487_compare_v1/entry.py",
            ["--entry", "replay-resources", *common, "--native", resource, "--output", resource_readback],
            resource_readback / "report.json", "PASS_INDEPENDENT_COMPARISON_RESOURCE_REPLAY",
            dict(runtime_executed_here=False, actual_prior_native_execution_verified=True,
                 original_frames=11, rejected_actions=[1,2,3,4,5,6],
                 successful_recovery_operations=6, actual_address_limit_bytes=24 << 20,
                 resource_errors_observed_in_original_responses=True))
        need(pressure_read["native_report_sha256"] == source.identity((resource / "report.json").read_bytes())["sha256"]
             and pressure_read["source_sha256"] == source.identity((folder / "replay_resources.py").read_bytes())["sha256"]
             and pressure_read["complete_rollback_bytes"] == pressured["rollback_bytes"]
             and pressure_read["actual_mapping_bytes"] < 24 << 20
             and pressure_read["actual_mapping_bytes"] + 16777216 > 24 << 20,
             "actual mappings prove genuine allocation pressure; every failed Owner and later recovery was read")
        admissions, inventories = {}, {}
        entries = (("native", target, None), ("replay", readback, target),
                   ("reader-controls", controls, target), ("native-resources", resource, None),
                   ("replay-resources", resource_readback, resource))
        for entry, directory, evidence in entries:
            admission = inputs.json(directory / "comparison-entry-admission.json")
            need(admission["schema"] == "heptatorch.int32-i64-compare.complete-entry.v1"
                 and admission["status"] == "PASS_COMPLETE_COMPARISON_ENTRY_ON_2487"
                 and admission["dtype"] == dtype and admission["entry"] == entry
                 and admission["build"] == view and admission["full_receiving_build"] == baseline
                 and admission["complete_receiving_candidate"] == context["candidate"]
                 and admission["complete_original_source_proof"] == proof
                 and admission["native_executed"] == (evidence is None)
                 and not admission["actual_Torch_executed"]
                 and admission["old_fixed1421_image_admission_explicitly_replaced"]
                 and admission["all_ten_original_build_fields_preserved"]
                 and admission["original_numeric_Owner_protocol_alias_resource_and_reader_predicates_preserved"]
                 and admission["original_I64_main_only_image_guard_changed"] == original
                 and admission["whole_Int32_and_I64_producer_inverses_checked"]
                 and not admission["old_image_evidence_transferred"]
                 and admission["original_output_report"] == source.identity((directory / "report.json").read_bytes()),
                 "every complete actual numerical or pure-reader entry and its full current source admission")
            inverse = admission["complete_receiving_source_and_cold_admission"]
            physical = admission["complete_receiving_physical_admissions"]
            need(inverse == context["inverse"] and type(physical) is list and len(physical) == 1
                 and admission["complete_physical_admissions_retained"] is True
                 and admission["physical_stat_fields_are_host_local"] is True
                 and context["paired_content_receipt"](physical[0]) ==
                     inverse["complete_paired_build_admission_content"],
                 "complete entry source and cold content and its entire separately retained local physical admission")
            need(inverse["complete_corrected_source_inverses_reexecuted"]
                 and inverse["complete_two_cold_builds_compared"]
                 and inverse["complete_current_source_sha256"] == baseline["source_sha256"]
                 and inverse["complete_current_native_sha256"] == baseline["native_sha256"]
                 and admission["cold_pair"]["source_sha256"] == baseline["source_sha256"]
                 and admission["cold_pair"]["native_sha256"] == baseline["native_sha256"]
                 and admission["cold_pair"]["compared_files"] == 3*baseline["units"]+6,
                 "every entry verifies all complete source inverses and both original cold builds")
            for path, fact in admission["complete_inputs"].items():
                inputs.read(path, fact)
            for path, fact in proof["complete_inputs"].items():
                inputs.read(directory / "producer" / Path(path).relative_to(ROOT), fact)
            if evidence is not None:
                inventories[entry] = inventory(evidence, directory, admission)
            admissions[entry] = dict(
                receipt=source.identity((directory / "comparison-entry-admission.json").read_bytes()),
                complete_live_modules=admission["complete_live_modules"],
                original_output_report=admission["original_output_report"])
        need(inventories["replay"] == inventories["reader-controls"],
             "both complete pure matrix readers consume the identical original native file set")
        populations[dtype] = dict(actual_reference=reference, native=actual, raw_replay=replayed,
            reader_controls=controlled, native_resources=pressured, resources_replay=pressure_read,
            complete_entry_admissions=admissions, complete_evidence_inventories=inventories,
            fresh_input_cases=cases, native_input_cases=cases, matrix_calls=calls,
            actual_successes=successes, actual_broadcast_errors=384,
            full_original_geometry_and_case_order_preserved=True,
            all_source_and_output_Storage_Version_and_Owner_predicates_preserved=True,
            complete24MiB_resource_limit_preserved=True)
    need(completed == REQUIRED and source_check(inputs) == preflight,
         "all twelve entire source-bound comparison stages remain admitted")
    context["inputs"].recheck()
    return dict(schema="heptatorch.complete-int32-and-i64-comparison.same-image.v1",
        status="PASS_COMPLETE_INT32_AND_ORIGINAL_I64_COMPARISON_ON_2487",
        required=sorted(completed), functions=2487, native=baseline["artifacts"]["heptatorch"],
        source_sha256=baseline["source_sha256"], build=view, complete_source_preflight=preflight,
        populations=populations, fresh_comparison_input_cases=5135, native_comparison_input_cases=5135,
        matrix_calls=30810, matrix_successes=30042, actual_broadcast_refusals=768,
        native_processes=166, raw_frames=17052, actual_allocation_failures=12,
        same_process_recovery_results=12, semantic_reader_controls=16,
        complete_structural_matrix_Owner_cases=361, complete_lifecycle_Owner_cases=24,
        actual_comparison_successes_including_lifecycle_and_recovery=30210,
        all_original_I64_predicates_and_populations_preserved=True,
        all_complete_original_and_new_source_inverses_rechecked=True,
        complete_private_installation_custody_required=True,
        both_full_native_images_and_actual_Torch_reference_processes_required=True,
        every_matrix_input_owned_region_checked=True,
        every_failed_transaction_full_Owner_pointer_and_bytes_unchanged=True,
        all_successful_readonly_full_Owner_bytes_unchanged=True,
        all_original24MiB_resource_limits_preserved=True,
        all_pure_readers_report_native_execution_false=True,
        actual_same_image_native_and_complete_raw_replay_passed=True,
        mixed_dtype_promotion_implemented=False,
        all_other_acquire2440_same_image_populations_still_required=True,
        old_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
