"""Execute all three original I64 suites and the complete Int32 suite on one explicitly admitted2487 image."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PINS = {
    "sources.py": "4bfe16d29b3f787ae329ce2255413b21e221eb6795aff95b0fd60ad11d557b87",
    "preflight.py": "18b198a970c1e4be368ef1e2cab98f194b68b0e79808ba3df2b8e5c7ee460649",
    "entry.py": "44a4a99dffb64b509c82645745545fd55d3f450ec6c09bc55f37b39aee6b13bc",
    "build_binding.py": "e78405b5819ddaa384cc58e190075a0ffab4bf27887baf9ff1b06dcff6c67470"
}
REQUIRED = {
    "reference-i64-reduce-all", "native-i64-reduce-all", "replay-i64-reduce-all",
    "reference-i64-reduce-dim", "native-i64-reduce-dim", "replay-i64-reduce-dim",
    "native-i64-reduce-dim-resources", "replay-i64-reduce-dim-resources",
    "reference-i64-reduce-multi", "native-i64-reduce-multi", "replay-i64-reduce-multi",
    "native-i64-reduce-multi-controls", "replay-i64-reduce-multi-controls",
    "reference-int32-reduction", "native-int32-reduction", "replay-int32-reduction",
    "native-int32-reduction-resources", "replay-int32-reduction-resources",
}


def need(ok, reason):
    if not ok:
        raise AssertionError(reason)


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def source_check(inputs=None):
    for name, digest in PINS.items():
        need(hashlib.sha256((HERE / name).read_bytes()).hexdigest() == digest, "exact complete reduction entry: " + name)
        if inputs is not None:
            inputs.read(HERE / name, dict(sha256=digest))
    if inputs is not None:
        inputs.read(HERE / "execute.py")
    return load(HERE / "preflight.py", "complete_reduction_preflight").check(inputs)


def execute(stage, inputs, application, prefix, wheel, binary, baseline, references, native, output):
    need(__debug__ and len(REQUIRED) == 18, "all original I64 and Int32 stage populations")
    preflight = source_check(inputs)
    proof = preflight["source_proof"]
    source = load(HERE / "sources.py", "complete_reduction_source")
    bridge = load(HERE / "build_binding.py", "complete_reduction_legacy_session2487_bridge")
    application, prefix, wheel, binary = (Path(path).resolve(strict=True) for path in (application, prefix, wheel, binary))
    references, native, output = Path(references), Path(native), Path(output)
    context = bridge.context(application)
    need(context["current"] == baseline and context["source_proof"] == proof
         and context["binary"] == binary == application / "cold-a/heptatorch"
         and baseline["functions"] == 2487 and wheel == prefix / "pytorch-reference-wheel.whl",
         "one full source/cold image and the actual supervised private reference installation")
    build_path, view = context["build_report"], context["build"]
    completed = set()
    def selected(label, *args, **kwargs):
        need(label in REQUIRED and label not in completed, "exact complete 18-stage census")
        result = stage(label, *args, **kwargs)
        if label in ("native-int32-reduction", "native-int32-reduction-resources"):
            physical = result["identity"]["complete_receiving_physical_admissions"]
            need(type(physical) is list and len(physical) == 1
                 and result["identity"]["complete_physical_admissions_retained"] is True
                 and result["identity"]["physical_stat_fields_are_host_local"] is True
                 and context["paired_content_receipt"](physical[0]) ==
                     context["inverse"]["complete_paired_build_admission_content"],
                 "all complete native host-local physical receipts and exact guarded content remain retained")
        elif label in ("replay-int32-reduction", "replay-int32-reduction-resources"):
            sidecar = inputs.json(Path(args[2]).with_name("current-physical-admission.json"))
            need(set(sidecar) == {"schema", "complete_historical_native_physical_admissions",
                    "complete_current_pure_physical_admissions", "complete_paired_build_admission_content",
                    "all_original_physical_admissions_retained", "physical_stat_fields_are_host_local",
                    "projected_field", "original_numeric_report_fields_unchanged",
                    "original_numerical_qualification_transferred"}
                 and sidecar["schema"] == "heptatorch.scoped-complete2487.reduction-pure-physical-admission.v1"
                 and sidecar["complete_paired_build_admission_content"] ==
                     context["inverse"]["complete_paired_build_admission_content"]
                 and sidecar["projected_field"] == "complete_input_bindings.<absolute-path>.stat"
                 and sidecar["all_original_physical_admissions_retained"] is True
                 and sidecar["physical_stat_fields_are_host_local"] is True
                 and sidecar["original_numeric_report_fields_unchanged"] is True
                 and sidecar["original_numerical_qualification_transferred"] is False,
                 "complete original physical sidecar is separate from the unchanged numerical report")
            for field in ("complete_historical_native_physical_admissions",
                          "complete_current_pure_physical_admissions"):
                values = sidecar[field]
                need(type(values) is list and len(values) == 1
                     and context["paired_content_receipt"](values[0]) ==
                         context["inverse"]["complete_paired_build_admission_content"],
                     "every original and fresh pure physical receipt passes the complete exact projection")
        completed.add(label)
        return result

    def retain_tree(directory):
        rows = {}
        for path in sorted(Path(directory).rglob("*")):
            need(not path.is_symlink(), "ordinary immutable complete evidence")
            if path.is_file():
                rows[str(path.relative_to(directory))] = source.identity(inputs.read(path))
        return rows

    def check_receipt(receipt, family, entry, directory):
        expected_native = entry in ("native", "resources", "controls")
        need(receipt["status"] == "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_SCOPED_COMPLETE2487"
             and receipt["family"] == family and receipt["entry"] == entry
             and receipt["build"] == view and receipt["full_receiving_build"] == baseline
             and receipt["complete_receiving_admission"] == context["inverse"]
             and receipt["cold_pair"] == context["cold"] and receipt["complete_source_proof"] == proof
             and receipt["native_executed"] == expected_native and receipt["pure_replay"] == (not expected_native)
             and not receipt["old_image_qualification_transferred"],
             "whole original entry, full current source inverse and actual cold image")
        physical = receipt["complete_receiving_physical_admissions"]
        need(type(physical) is list and len(physical) == 1
             and receipt["complete_physical_admissions_retained"] is True
             and receipt["physical_stat_fields_are_host_local"] is True
             and context["paired_content_receipt"](physical[0]) ==
                 context["inverse"]["complete_paired_build_admission_content"],
             "whole historical/current entry physical receipt retained and all content/mode values agree")
        original = inputs.json(directory / "report.json", receipt["original_output_identity"])
        need(original == receipt["original_output_report"], "whole unchanged original acceptance report")
        if expected_native:
            projected = view if family == "all" else dict(
                binding_source_sha256=source.fact(HERE / "build_binding.py")["sha256"],
                binding_schema="heptatorch.rankn60016.complete-scoped2487.original-I64." + family + ".v1", **view)
            need(original["identity"]["build"] == projected and original["native_executed"],
                 "all ten or twelve original build facts carry actual current values")
        else:
            need(receipt["original_evidence_unchanged"] and not original["runtime_executed_here"]
                 and original["original_native_execution_verified"], "complete original pure replay executed no native code")
        for path, fact in proof["complete_inputs"].items():
            inputs.read(path, fact)
            inputs.read(directory / "producer/sources" / Path(path).relative_to(ROOT), fact)
        for key in proof["original_I64_virtual_entries"]:
            raw, _ = source.virtual(key)
            need(inputs.read(directory / "producer/derived-I64" / (key + ".py")) == raw,
                 "retained entire original executed admission body")
        return original

    adapter = load(HERE / "i64.py", "whole_original_reduction_entries")
    populations = {}
    specs = (
        ("all", 1263, 5052, 4922, 130, 0, 41, 4186,
         "PASS_RANKN_I64_REDUCE_PINNED_TORCH_REFERENCE",
         "PASS_RANKN_I64_REDUCE_NATIVE_TORCH_AND_LIFECYCLE",
         "PASS_INDEPENDENT_RANKN_I64_REDUCE_EVIDENCE_REPLAY"),
        ("dim", 1334, 108368, 107776, 592, 480, 43, 11052,
         "PASS_RANKN_I64_DIM_REDUCE_PINNED_TORCH_REFERENCE",
         "PASS_RANKN_I64_DIM_REDUCE_NATIVE_TORCH_AND_LIFECYCLE",
         "PASS_INDEPENDENT_RANKN_I64_DIM_REDUCE_EVIDENCE_REPLAY"),
        ("multi", 489, 47694, 45342, 2352, 660, 489, 16247,
         "PASS_RANKN_I64_MULTI_PINNED_TORCH_REFERENCE",
         "PASS_RANKN_I64_MULTI_NATIVE_NUMERIC_LAYOUT_LIFETIME",
         "PASS_INDEPENDENT_RANKN_I64_MULTI_EVIDENCE_REPLAY"),
    )
    for family, cases, calls, successes, errors, invalid, processes, frames, ref_status, native_status, replay_status in specs:
        label = "i64-reduce-" + family
        ref, target, readback = references / label, native / label, output / (label + "-readback")
        fresh = selected("reference-" + label, "tests/scoped_complete2487_reduction_v1/collect_reference.py",
            ["--family", family, "--python", prefix / "bin/python3.12", "--output", ref,
             "--lock", output / "oracle.lock"], ref / "report.json", ref_status,
            dict(cases=cases, reduction_calls=calls, successes=successes, torch_version="2.15.0+cpu",
                 torch_git="d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", cpu_capability="AVX2", native_executed=False))
        need(fresh["expected_empty_errors" if family == "all" else "empty_axis_errors"] == errors
             and (family == "all" or fresh["invalid_axis_errors"] == invalid), "all original actual reference exceptions")
        original, producer = adapter.program(family, "native", context)
        rows, reference_binding = original.bind_reference(ref.resolve())
        need(len(rows) == cases and [row["input"] for row in rows] == original.inputs.cases(),
             "original full reference reader and physical recipe census")
        custody = inputs.json(ref / "i64-reference-admission.json")
        need(custody["status"] == "PASS_COMPLETE_ORIGINAL_I64_REFERENCE_PROCESS_ON_SCOPED_COMPLETE2487"
             and custody["family"] == family and custody["complete_original_report"] == fresh
             and custody["actual_private_pid"] == fresh["process_id"]
             and Path(custody["private_python"]).resolve(strict=True) == (prefix / "bin/python3.12").resolve(strict=True),
             "entire original fresh producer ran in the actual selected private interpreter")
        retain_tree(ref)
        retain_tree(ref.with_name(ref.name + "-capture"))
        common = ["--family", family, "--binary", binary, "--build-report", build_path, "--reference", ref]
        admission = selected("native-" + label, "tests/scoped_complete2487_reduction_v1/entry.py",
            ["--entry", "native", *common, "--output", target], target / "i64-entry-admission.json",
            "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_SCOPED_COMPLETE2487",
            dict(family=family, entry="native", native_executed=True, pure_replay=False),
            image_path="build.native_sha256")
        actual = check_receipt(admission, family, "native", target)
        need(actual["status"] == native_status and actual["cases"] == cases and actual["reduction_calls"] == calls
             and actual["full_matrix"] and actual["native_processes"] == processes and actual["frames"] == frames
             and all(run["exit_code"] == 0 for run in actual["runs"]), "entire original native matrix and processes")
        if family == "dim":
            need(actual["successful_matrix_reductions"] == 107776 and actual["invalid_axis_calls"] == 480
                 and actual["lifecycle_cases"] == 7 and actual["late_failure_transactions"] == 8,
                 "all original dimension numerical, alias and late-refusal populations")
        if family == "all":
            need(actual["lifecycle_cases"] == 7 and actual["late_failure_transactions"] == 7,
                 "all original scalar reduction lifetimes and late rollbacks")
        if family == "multi":
            need(actual["successful_outputs"] == 45342 and actual["refused_requests"] == 3012
                 and actual["lifecycle_cases"] == 4 and actual["invalid_axis_calls"] == 660,
                 "every original multi-axis physical output, lifetime and refusal")
        receipt = selected("replay-" + label, "tests/scoped_complete2487_reduction_v1/entry.py",
            ["--entry", "replay", *common, "--native", target, "--output", readback],
            readback / "i64-entry-admission.json", "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_SCOPED_COMPLETE2487",
            dict(family=family, entry="replay", native_executed=False, pure_replay=True,
                 **{"build.native_sha256": baseline["native_sha256"]}))
        replayed = check_receipt(receipt, family, "replay", readback)
        need(replayed["status"] == replay_status and replayed["frames"] == frames
             and replayed["native_report_sha256"] == source.fact(target / "report.json")["sha256"]
             and replayed["torch_observations_sha256"] == fresh["observations_sha256"]
             and replayed["rollback_bytes"] == actual["rollback_bytes"] > 0
             and replayed["readonly_bytes"] == actual["readonly_bytes"] > 0,
             "complete original raw frames and all Owner bytes replayed against the actual new image")
        if family in ("all", "dim"):
            need(replayed["native_cases"] == cases and replayed["torch_reduction_calls"] == calls
                 and replayed["successful_reductions"] == (4978 if family == "all" else 107888)
                 and replayed["rejected_transactions"] == (250 if family == "all" else 1207)
                 and replayed["readonly_transactions"] == (15 if family == "all" else 22)
                 and replayed["structural_matrix_cases"] == replayed["structural_lifecycles"] == 7,
                 "all original replay numeric, ownership, alias and refusal denominators")
            if family == "dim":
                need(replayed["structural_numeric_batches"] == 13 and replayed["torch_invalid_axis_calls"] == 480,
                     "all original physical dimension batches")
        else:
            need(replayed["operations"] == replayed["physical_outputs"] == 45342 and replayed["refusals"] == 3012,
                 "all original multi-axis output Storage bytes")
        for relative, identity in receipt["original_evidence_inventory"].items():
            path = target / relative
            inputs.read(path, {key: identity[key] for key in ("bytes", "sha256")})
            need(path.stat().st_mode & 0o7777 == identity["mode"], "original native evidence modes unchanged")
        populations[family] = dict(reference=fresh, native=actual, replay=replayed,
            original_complete_producer=producer, native_admission=source.fact(target / "i64-entry-admission.json"),
            replay_admission=source.fact(readback / "i64-entry-admission.json"))
        if family in ("dim", "multi"):
            kind = "resources" if family == "dim" else "controls"
            resource_target, resource_read = native / (label + "-" + kind), output / (label + "-" + kind + "-readback")
            admitted = selected("native-" + label + "-" + kind, "tests/scoped_complete2487_reduction_v1/entry.py",
                ["--entry", kind, *common, "--output", resource_target], resource_target / "i64-entry-admission.json",
                "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_SCOPED_COMPLETE2487",
                dict(family=family, entry=kind, native_executed=True, pure_replay=False), image_path="build.native_sha256")
            bounded = check_receipt(admitted, family, kind, resource_target)
            pure = selected("replay-" + label + "-" + kind, "tests/scoped_complete2487_reduction_v1/entry.py",
                ["--entry", kind + "-replay", *common, "--native", resource_target, "--output", resource_read],
                resource_read / "i64-entry-admission.json", "PASS_COMPLETE_ORIGINAL_I64_REDUCTION_ENTRY_ON_SCOPED_COMPLETE2487",
                dict(family=family, entry=kind + "-replay", native_executed=False, pure_replay=True,
                     **{"build.native_sha256": baseline["native_sha256"]}))
            bounded_replay = check_receipt(pure, family, kind + "-replay", resource_read)
            if family == "dim":
                need(bounded["status"] == "PASS_RANKN_I64_DIM_REDUCE_ACTUAL_OOM_RECOVERY"
                     and bounded["frames"] == 26 and bounded["actual_allocation_refusals"] == 16
                     and bounded["address_limit_bytes"] == 56 << 20 and bounded["refused_output_bytes"] == 134217728
                     and bounded["native_process_exit_code"] == 0
                     and bounded_replay["status"] == "PASS_INDEPENDENT_RANKN_DIM_RESOURCE_REPLAY"
                     and bounded_replay["successful_recovery_reductions"] == 64
                     and bounded_replay["actual_allocation_refusals"] == 16, "complete original 16 real I64 OOMs and 64-operation recovery")
            else:
                need(bounded["status"] == "PASS_RANKN_I64_MULTI_NATIVE_PROTOCOL_AND_ALLOCATION_CONTROLS"
                     and bounded["native_processes"] == 2 and bounded["frames"] == 66
                     and bounded["rejected_transactions"] == 53
                     and bounded["results"]["resource"]["address_limit_bytes"] == 56 << 20
                     and bounded_replay["status"] == "PASS_INDEPENDENT_RANKN_I64_MULTI_CONTROLS_REPLAY"
                     and bounded_replay["allocation_refusals"] == 2 and bounded_replay["late_failures"] == 4,
                     "all original152 protocol, whole Owner rollback, real OOM and recovery controls")
            need(bounded_replay["frames"] == bounded["frames"]
                 and bounded_replay["rollback_bytes"] == bounded["rollback_bytes"]
                 and bounded_replay["native_report_sha256"] == source.fact(resource_target / "report.json")["sha256"],
                 "complete original bounded-process evidence rechecked")
            for relative, identity in pure["original_evidence_inventory"].items():
                inputs.read(resource_target / relative, {key: identity[key] for key in ("bytes", "sha256")})
                need((resource_target / relative).stat().st_mode & 0o7777 == identity["mode"], "all original resource evidence modes")
            populations[family][kind] = dict(native=bounded, replay=bounded_replay)

    ref, target, readback = references / "int32-reduction", native / "int32-reduction", output / "int32-reduction-readback"
    fresh = selected("reference-int32-reduction", "tests/scoped_complete2487_reduction_v1/collect_reference.py",
        ["--family", "int32", "--python", prefix / "bin/python3.12", "--output", ref, "--lock", output / "oracle.lock"],
        ref / "report.json", "PASS_RANKN_INT32_REDUCTION_ACTUAL_TORCH_REFERENCE",
        dict(cases=3086, reduction_calls=325275, successes=321811, empty_axis_errors=3464,
             invalid_axis_errors=2060, unsupported_overloads=39, native_executed=False))
    reference_reader = load(HERE / "reference_reader.py", "complete_int32_actual_reference_readback")
    rows, rebound, oracle, receipt = reference_reader.read(ref)
    need(rebound == fresh and len(rows) == 3086, "all actual fresh Int32 reference observations")
    del rows, oracle
    retain_tree(ref)
    retain_tree(ref.with_name(ref.name + "-capture"))
    common = ["--binary", binary, "--build-report", build_path, "--reference", ref]
    actual = selected("native-int32-reduction", "tests/scoped_complete2487_reduction_v1/native.py",
        [*common, "--output", target], target / "report.json", "PASS_COMPLETE_INT32_REDUCTION_NATIVE_LEGACY_SESSION2487",
        dict(cases=3086, reduction_calls=325275, successful_outputs=321813, matrix_successes=321811,
             selected_empty_errors=3464, invalid_axis_calls=2060, refused_transactions=5739, alias_lifecycles=29,
             native_processes=98, frames=preflight["expected_native_frames"], native_executed=True,
             full_matrix=True, model_execution_used=False), image_path="identity.build.native_sha256")
    replayed = selected("replay-int32-reduction", "tests/scoped_complete2487_reduction_v1/replay.py",
        ["--mode", "native", "--native", target, "--reference", ref, "--output", readback],
        readback / "report.json", "PASS_COMPLETE_INT32_REDUCTION_PURE_REPLAY_LEGACY_SESSION2487",
        dict(mode="native", cases=3086, native_processes=98, operations=321813, physical_outputs=321811,
             refusals=5739, runtime_executed_here=False, original_evidence_unchanged=True,
             **{"build.native_sha256": baseline["native_sha256"]}))
    resource_target, resource_read = native / "int32-reduction-resources", output / "int32-reduction-resources-readback"
    bounded = selected("native-int32-reduction-resources", "tests/scoped_complete2487_reduction_v1/resources.py",
        [*common, "--output", resource_target], resource_target / "report.json",
        "PASS_COMPLETE_INT32_REDUCTION_ACTUAL_RESOURCES_LEGACY_SESSION2487",
        dict(native_processes=2, frames=166, actual_allocation_refusals=56, selected_empty_refusals=8,
             output_count_refusals=24, canonical_stride_refusals=32, recovery_successful_outputs=256,
             address_limit_bytes=56 << 20, native_executed=True, model_execution_used=False),
        image_path="identity.build.native_sha256")
    bounded_replay = selected("replay-int32-reduction-resources", "tests/scoped_complete2487_reduction_v1/replay.py",
        ["--mode", "resources", "--native", resource_target, "--reference", ref, "--output", resource_read],
        resource_read / "report.json", "PASS_COMPLETE_INT32_REDUCTION_PURE_REPLAY_LEGACY_SESSION2487",
        dict(mode="resources", cases=2, native_processes=2, frames=166, operations=256,
             physical_outputs=256, refusals=120, actual_allocation_refusals=56, runtime_executed_here=False,
             original_evidence_unchanged=True, **{"build.native_sha256": baseline["native_sha256"]}))
    for produced, read, directory, pure_directory in ((actual, replayed, target, readback),
                                                     (bounded, bounded_replay, resource_target, resource_read)):
        identity = produced["identity"]
        need(identity["build"] == view and identity["complete_receiving_source"] == baseline
             and identity["complete_source_inverse"] == context["inverse"] and identity["complete_cold_pair"] == context["cold"]
             and identity["source_proof"] == proof and identity["reference"] == fresh
             and identity["reference_custody"] == receipt
             and read["build"] == view and read["complete_source_proof"] == proof
             and read["native_report"] == source.fact(directory / "report.json")
             and read["rollback_bytes"] == produced["rollback_bytes"] > 0
             and read["readonly_bytes"] == produced["readonly_bytes"] > 0
             and read["frames"] == produced["frames"] and len(read["semantic_controls"]["rejected"]) == 12,
             "all actual Int32 values, full physical outputs, Owner bytes, source and current image agree")
        evidence = inputs.json(pure_directory / "original-inventory.json", read["original_inventory"])
        found = {str(path.relative_to(directory)) for path in directory.rglob("*") if path.is_file()}
        need(set(evidence) == found, "pure replay accounts for every complete original native file")
        for relative, fact in evidence.items():
            path = directory / relative
            inputs.read(path, {key: fact[key] for key in ("bytes", "sha256")})
            need(path.stat().st_mode & 0o7777 == fact["mode"], "actual evidence member mode unchanged")
        retain_tree(pure_directory)
    populations["int32"] = dict(reference=fresh, native=actual, replay=replayed,
                                resources=dict(native=bounded, replay=bounded_replay))
    need(completed == REQUIRED and source_check(inputs) == preflight, "all 18 complete stages and source inverses")
    context["inputs"].recheck()
    return dict(schema="heptatorch.complete-int32-and-original-I64-reduction.same-image.v1",
        status="PASS_COMPLETE_INT32_AND_ORIGINAL_I64_REDUCTION_ON_SCOPED_COMPLETE2487", required=sorted(completed),
        functions=2487, source_sha256=baseline["source_sha256"], native=baseline["artifacts"]["heptatorch"],
        build=view, complete_source_preflight=preflight, populations=populations,
        native_matrix_input_cases=6172, fresh_matrix_input_cases=6172, fresh_reduction_records=486389,
        complete_original_I64_inputs=3086, complete_new_Int32_inputs=3086,
        complete_original_I64_regular_calls=161114, complete_new_Int32_regular_calls=325275,
        all_native_processes=676, actual_I64_allocation_failures=18, actual_Int32_allocation_failures=56,
        complete_original_I64_predicates_preserved=True, complete_private_installation_custody_required=True,
        all_pure_readers_execute_no_runtime=True, all_original_source_inverses_checked=True,
        actual_same_image_native_and_full_raw_replay_passed=True,
        old_numerical_qualification_transferred=False, full_pytorch_rewrite_complete=False)
