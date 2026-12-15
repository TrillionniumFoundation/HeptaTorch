#!/usr/bin/env python3
"""Bind all original906 graph, physical Owner, allocation and gradient-control evidence."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_path = HERE / "admission.py"
_raw = _path.read_bytes()
assert hashlib.sha256(_raw).hexdigest() == "cfea81d43124d0e0535d180e37d92d7dbe36aee0df4c4a4375f575ed18edcd21"
_spec = importlib.util.spec_from_file_location("trianglecapacity2409_complete_qualification_admission", _path)
admission = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _path.read_bytes() == _raw


def complete_inventory(inputs, root, rows, count, byte_count):
    root = Path(root).resolve(strict=True)
    present = []
    for path in sorted(root.rglob("*")):
        admission.need(not path.is_symlink(), "no original evidence symlink redirection")
        if path.is_file():
            present.append(path.relative_to(root).as_posix())
    admission.need(sorted(rows) == present and len(rows) == count
                   and sum(row["bytes"] for row in rows.values()) == byte_count,
                   "every original evidence file and exact complete byte census")
    for relative, fact in rows.items():
        admission.need(set(fact) == {"bytes", "sha256"}, "complete original file identity")
        path = (root / relative).resolve(strict=True)
        admission.need(path.is_relative_to(root), "bounded complete original evidence")
        inputs.read(path, fact)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("application", "evidence", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    admission.need(__debug__ and sys.flags.isolated and sys.flags.no_site
                   and sys.dont_write_bytecode, "host Python -I -S -B")
    application = args.application.resolve(strict=True)
    evidence = args.evidence.resolve(strict=True)
    binary, candidate = application / "native/heptatorch", application / "candidate.json"
    reference = evidence / "triangle-reference/observed"
    original = evidence / "triangle-qualification"
    build = admission.bind(binary, candidate)
    gate = admission.current_binding()
    inputs = gate.Inputs()
    for path in admission.producer_paths():
        inputs.read(path)
    launch = admission.load(HERE / "launch.py", "trianglecapacity2409_complete_original_stage_plan",
        "98fc6c1e813785506516007dd1e55540c637482e086eaf8f60df6f91fdc27ebd")
    deriver = admission.load(HERE / "derive.py", "trianglecapacity2409_complete_gate_source_inverses",
        "00a1d0e77a9ded0c9a3759b9990dceed28eb60b91aa624cfd28e406cf66b7c9b")
    proofs = {name: deriver.derive(name)[1] for name in deriver.PARENTS}
    preflight = inputs.json(evidence / "autograd-source-preflight.json")
    admission.need(preflight["status"] == "PASS_COMPLETE_ORIGINAL_TRIANGLE_AUTOGRAD_GATE_SOURCE_ADMISSION"
                   and preflight["derivations"] == proofs
                   and preflight["original_cases"] == 906
                   and preflight["original_resource_cases"] == 12
                   and preflight["original_unsupported_refusals"] == 9
                   and preflight["rejected_source_control_count"] == 18
                   and preflight["own_python_source_count"] == 11
                   and preflight["native_executed"] is False
                   and preflight["torch_executed"] is False,
                   "entire actual pre-bootstrap source admission and frozen original populations")
    for path, fact in preflight["sources"].items():
        inputs.read(path, fact)
    launched = inputs.json(original / "report.json")
    admission.need(launched["status"] == "PASS_ALL_FIVE_ORIGINAL_TRIANGLE_AUTOGRAD_GATES_ON_CAPACITY2409"
                   and launched["stages_completed"] == len(launched["stages"]) == 5
                   and launched["build"] == build and launched["all_inputs_unchanged"] is True,
                   "all five actual original gate processes on this complete current image")
    reports, process_identities = {}, {}
    planned = launch.plan(binary, candidate, reference, original)
    admission.need([row["name"] for row in launched["stages"]] == [row[0] for row in planned],
                   "complete original gate order")
    for (name, script, arguments, status, timeout), stage in zip(planned, launched["stages"]):
        directory = original / "processes" / name
        receipt = inputs.json(directory / "runner.json")
        expected_argv = [sys.executable, "-I", "-S", "-B", str(HERE / script), *arguments]
        admission.need(receipt["argv"] == stage["argv"] == expected_argv
                       and stage["script"] == script and stage["status"] == status
                       and receipt["pid"] == stage["process_pid"]
                       and receipt["timeout_seconds"] == stage["timeout_seconds"] == timeout,
                       "exact actual original stage invocation")
        process_identities[name] = admission.completed(receipt, directory, inputs)
        admission.need(process_identities[name] == stage["process"], "entire actual process identity")
        path = original / name / "report.json"
        inputs.read(path, stage["report"])
        reports[name] = inputs.json(path)
        admission.need(reports[name]["status"] == status, "complete original stage outcome")
        if name != "gradient-control":
            admission.need(reports[name]["build"] == build, "same entire current source and ELF")
    for path, fact in launched["complete_inputs"].items():
        inputs.read(path, fact)

    native, replay = reports["native"], reports["replay"]
    allocation, allocation_replay = reports["resource-native"], reports["resource-replay"]
    control = reports["gradient-control"]
    fixtures = admission.load(ROOT / "tests/rankn_triangle_autograd_v1/cases.py",
        "trianglecapacity2409_final_unchanged_frozen_cases",
        admission.ORIGINAL_PINS["tests/rankn_triangle_autograd_v1/cases.py"])
    reader = admission.load(ROOT / "tests/rankn_triangle_autograd_v1/reference_rows.py",
        "trianglecapacity2409_final_complete_actual_reader",
        admission.ORIGINAL_PINS["tests/rankn_triangle_autograd_v1/reference_rows.py"])
    recipes = fixtures.cases()
    observed, reference_proof = reader.read(reference, recipes)
    expected_reference_counts = dict(success=906, error=0, backward_success=3624, backward_error=0)
    admission.need(len(recipes) == len(observed) == native["cases"] == native["planned_cases"]
                   == replay["cases"] == 906
                   and native["population_sha256"] == fixtures.POPULATION == fixtures.digest(recipes)
                   and native["reference"] == replay["reference"] == reference_proof
                   and native["post_execution_build"] == build
                   and native["backward_successes"] == replay["backward_successes"] == 3624
                   and native["native_executed"] is True and native["actual_torch_comparison"] is True
                   and replay["actual_torch_comparison"] is True
                   and reference_proof["counts"] == expected_reference_counts,
                   "all original906 actual forward graphs and all3624 backward comparisons")
    expected_controls = dict(protocol_refusals=8, successful_prefix_rollbacks=1,
                             unsupported_dtype_or_rank_refusals=9)
    admission.need(native["controls"] == expected_controls
                   and replay["native_executed_by_reader"] is False
                   and replay["torch_executed_by_reader"] is False
                   and replay["original_evidence_modified"] is False,
                   "every original graph protocol, transactional and unsupported-domain predicate")
    inputs.read(original / "native/report.json", replay["original_report"])
    native_files = complete_inventory(inputs, original / "native", replay["original_inventory"],
        replay["complete_original_files"], replay["complete_original_bytes"])
    native_counts = {}
    for key in ("frames", "owner_observations", "rollback_frames"):
        admission.need(native[key] == replay[key]
                       == sum(row[key] for row in native["sessions"])
                       == sum(row[key] for row in replay["sessions"]),
                       "every actual and replayed original " + key)
        native_counts[key] = native[key]
    expected_names = [f"batch-{i:04d}" for i in range((len(recipes) + 31) // 32)] + ["controls"]
    admission.need([row["directory"] for row in native["sessions"]]
                   == [row["directory"] for row in replay["sessions"]] == expected_names
                   and len(expected_names) == 30
                   and replay["complete_owner_bytes_read"]
                   == sum(row["complete_owner_bytes_read"] for row in replay["sessions"]),
                   "all original30 graph sessions and every physical Owner byte")

    resource = admission.load(HERE / "resources.py", "trianglecapacity2409_actual_original_resource_predicates")
    resource_rows = resource.recipes()
    expected_resource_counts = dict(forward_oom=12, backward_oom=18, forward_prefix_rollbacks=6,
        gradient_prefix_rollbacks=6, same_process_recoveries=6,
        larger_budget_forward_successes=12, larger_budget_backward_successes=12, stale_refusals=6)
    admission.need(allocation["cases"] == allocation_replay["cases"] == len(allocation["sessions"])
                   == len(allocation_replay["sessions"]) == len(resource_rows) == 12
                   and allocation["counts"] == allocation_replay["counts"]
                   == resource.TOTALS == expected_resource_counts
                   and allocation["native_executed"] is True
                   and allocation["torch_executed"] is False
                   and allocation["actual_low_address_limit"] == resource.LOW == (20 << 20)
                   and allocation["actual_higher_address_limit"] == resource.HIGH == (128 << 20)
                   and allocation_replay["native_executed"] is False
                   and allocation_replay["torch_executed"] is False
                   and allocation["population_sha256"] == resource.s.sha(resource.encode(resource_rows))
                   and preflight["original_resource_totals"] == expected_resource_counts,
                   "complete original twelve fixed-budget forward/backward failure and recovery sessions")
    admission.need(inputs.json(original / "resource-native/population.json") == resource_rows
                   and [row["directory"] for row in allocation["sessions"]]
                   == [row["directory"] for row in allocation_replay["sessions"]]
                   == [row["id"] for row in resource_rows],
                   "all original ordered low-budget and capacity sessions")
    inputs.read(original / "resource-native/report.json", allocation_replay["original_report"])
    resource_files = complete_inventory(inputs, original / "resource-native",
        allocation_replay["original_inventory"], allocation_replay["complete_original_files"],
        allocation_replay["complete_original_bytes"])
    resource_counts = {}
    for key in ("frames", "owner_observations", "rollback_frames"):
        actual_total = sum(row[key] for row in allocation_replay["sessions"])
        admission.need(allocation[key] == sum(row[key] for row in allocation["sessions"]) == actual_total,
                       "all actual and replayed original resource " + key)
        resource_counts[key] = actual_total
    admission.need(allocation_replay["complete_owner_bytes_read"]
                   == sum(row["complete_owner_bytes_read"] for row in allocation_replay["sessions"]),
                   "every physical resource Owner byte")
    for recipe, session in zip(resource_rows, allocation["sessions"]):
        raw = inputs.read(original / "resource-native" / recipe["id"] / "child-limits.txt",
                          session["child_limits"])
        resource.verify_limit(raw, recipe["address_limit"])

    negative = original / "gradient-control"
    reason = "all raw-owner, graph, gradient and numerical observations replay exactly"
    expected_negative_argv = [sys.executable, "-I", "-S", "-B", str(HERE / "replay.py"),
        "--native", str(negative / "changed-evidence"), "--runtime", str(binary),
        "--build-report", str(candidate), "--output", str(negative / "refused-reader-output"),
        "--reference", str(reference)]
    admission.need(control["changed_file"] == "cases.jsonl"
                   and control["reader_exit_code"] == 1
                   and control["expected_stderr_fragment"] == reason
                   and control["reader_argv"] == expected_negative_argv
                   and control["original_evidence_unchanged"] is True
                   and control["other_private_files_unchanged"] is True
                   and control["native_executed"] is False and control["torch_executed"] is False
                   and control["complete_original_files"] == len(native_files)
                   and control["unchanged_private_files"] == len(native_files) - 1
                   and control["original_inventory"] == native_files
                   and control["changed_file_before"] == native_files["cases.jsonl"],
                   "unchanged original full-reader saved-gradient corruption control")
    inputs.read(negative / "reader.stdout.bin", control["stdout"])
    admission.need(reason.encode() in inputs.read(negative / "reader.stderr.bin", control["stderr"]),
                   "negative reader reached the original complete gradient/Owner comparison")
    original_lines = inputs.read(original / "native/cases.jsonl").splitlines()
    first = json.loads(original_lines[0])
    gradient = first["backward"][0]["gradients"]["root"]
    admission.need(gradient is not None and gradient["numel"] > 0,
                   "original first observed gradient has physical bytes")
    raw = bytearray.fromhex(gradient["logical_hex"])
    raw[0] ^= 1
    gradient["logical_hex"] = raw.hex()
    expected_changed = list(original_lines)
    expected_changed[0] = reader.canonical(first).encode()
    expected_changed_bytes = b"\n".join(expected_changed) + b"\n"
    admission.need(inputs.read(negative / "changed-evidence/cases.jsonl", control["changed_file_after"])
                   == expected_changed_bytes, "exactly the original single saved-gradient byte mutation")
    copied = copy.deepcopy(native_files)
    copied["cases.jsonl"] = control["changed_file_after"]
    complete_inventory(inputs, negative / "changed-evidence", copied, len(copied),
                       sum(row["bytes"] for row in copied.values()))

    custody = inputs.json(evidence / "triangle-reference-custody.json")
    admission.need(custody["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_TRIANGLE_AUTOGRAD906_REFERENCE"
                   and custody["cases"] == 906 and custody["counts"] == reference_proof["counts"]
                   and custody["reference"] == reference_proof
                   and custody["triangular_autograd"] == fixtures.coverage(recipes)
                   and custody["all_complete_inputs_unchanged"] is True
                   and custody["original_reports_modified"] is False
                   and custody["actual_torch_executed_by_reader"] is False
                   and custody["native_executed_by_reader"] is False,
                   "complete actual fresh private interpreter, wheel and original graph reference custody")
    for path, fact in custody["inputs"].items():
        inputs.read(path, fact)
    admission.need(admission.bind(binary, candidate) == build,
                   "entire source/build/cold-pair admission unchanged at final qualification")
    result = dict(
        schema="heptatorch.nested-triangle-autograd.original906-complete-qualification.v1",
        status="PASS_CAPACITY2409_COMPLETE_ORIGINAL906_TRIANGLE_AD_AND_RESOURCE12",
        build=build, source_derivations=proofs, original_cases=906, original_backward_successes=3624,
        original_numerical_sessions=30, original_resource_sessions=12, actual_native_sessions=42,
        original_controls=expected_controls, original_resource_counts=expected_resource_counts,
        numerical=native_counts, resource=resource_counts,
        complete_owner_bytes_read=replay["complete_owner_bytes_read"] + allocation_replay["complete_owner_bytes_read"],
        numerical_original_files=len(native_files), resource_original_files=len(resource_files),
        whole_physical_replays_completed=True, original_gradient_corruption_control_completed=True,
        fresh_actual_original_reference=reference_proof, reference_custody=gate.identity(
            inputs.read(evidence / "triangle-reference-custody.json")),
        actual_stage_processes=process_identities, complete_inputs=inputs.recheck(),
        all_inputs_unchanged=True, finite_original_triangle_autograd_population_qualified=True,
        original_numerical_owner_lifecycle_and_resource_predicates_changed=False,
        actual_native_execution_in_this_reader=False, actual_torch_execution_in_this_reader=False,
        all_receiving_parent_numerical_regressions_completed=False,
        mixed_generic57_and_typed217_221_qualified=False,
        original_forward4944_and_resource12_requalified_on_this_image=False,
        backward_to_optimizer_training48_qualified_on_this_image=False,
        public_I64_indices60012_qualified=False, Int32_triangular_forward_qualified=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in
        ("status", "original_cases", "original_backward_successes", "actual_native_sessions",
         "original_resource_counts", "numerical", "resource", "complete_owner_bytes_read")}, sort_keys=True))


if __name__ == "__main__":
    main()
