#!/usr/bin/env python3
"""Bind complete original4944 numerical, physical, resource and private-reference evidence."""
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
assert hashlib.sha256(_raw).hexdigest() == "67be9b7ecfbe069b57a240e808904cefc85c78aa0f6e58745ee1ff2d37c98125"
_spec = importlib.util.spec_from_file_location("triangle2409_complete_qualification_admission", _path)
admission = importlib.util.module_from_spec(_spec)
exec(compile(_raw, str(_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _path.read_bytes() == _raw


def complete_inventory(inputs, native_root, reader_root, reader_report):
    raw = inputs.read(reader_root / "input-inventory.json",
                      dict(sha256=reader_report["input_inventory_sha256"]))
    rows = json.loads(raw)
    present = []
    for path in sorted(native_root.rglob("*")):
        admission.need(not path.is_symlink(), "no evidence symlink redirection")
        if path.is_file():
            present.append(path.relative_to(native_root).as_posix())
    admission.need([row["path"] for row in rows] == present
                   and len(rows) == reader_report["complete_files_read"],
                   "exact complete original evidence file census")
    for row in rows:
        admission.need(set(row) == {"path", "bytes", "sha256"}, "entire original file identity")
        path = (native_root / row["path"]).resolve(strict=True)
        admission.need(path.is_relative_to(native_root), "bounded complete original evidence")
        inputs.read(path, {key: row[key] for key in ("bytes", "sha256")})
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
    launch = admission.load(HERE / "launch.py", "triangle2409_complete_original_stage_plan",
        "b5e0bc1daf352f02e36ad7b13ebf7ccebc5ded12fda8584201acd361380209f2")
    deriver = admission.load(HERE / "derive.py", "triangle2409_complete_gate_source_inverses",
        "29888d0de2bb9ab86d13d4eba0a1d42c07791cfc9f34ba82057d3b60097759c0")
    proofs = {name: deriver.derive(name)[1] for name in deriver.PARENTS}
    preflight = inputs.json(evidence / "forward-source-preflight.json")
    admission.need(preflight["status"] == "PASS_COMPLETE_ORIGINAL_TRIANGLE_GATE_SOURCE_ADMISSION"
                   and preflight["derivations"] == proofs
                   and preflight["original_cases"] == 4944
                   and preflight["original_resource_cases"] == 12
                   and preflight["original_ad_refusals"] == 24
                   and preflight["actual_original_callable_code_checks"] == 26
                   and preflight["rejected_source_control_count"] == 19
                   and preflight["original_count_control_main_preserved_except_host_timeout"]
                   and preflight["count_control_host_reader_timeout_seconds"] == 1200
                   and preflight["count_control_host_supervisor_timeout_seconds"] == 1500
                   and preflight["count_control_actual_main_timeout_inverse"]["original"] ==
                       preflight["count_control_actual_main_timeout_inverse"]["restored"]
                   and preflight["native_executed"] is False
                   and preflight["torch_executed"] is False,
                   "entire actual pre-bootstrap source admission and original populations")
    for path, fact in preflight["sources"].items():
        inputs.read(path, fact)
    launched = inputs.json(original / "report.json")
    admission.need(launched["status"] == "PASS_ALL_FIVE_ORIGINAL_TRIANGLE_GATES_ON_CLONE2413"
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
        admission.need(process_identities[name] == stage["process"], "complete retained process identity")
        path = original / name / "report.json"
        inputs.read(path, stage["report"])
        reports[name] = inputs.json(path)
        admission.need(reports[name]["status"] == status, "complete original stage outcome")
        if name != "counts-control":
            admission.need(reports[name]["build"] == build, "same complete current source and ELF")
    for path, fact in launched["complete_inputs"].items():
        inputs.read(path, fact)

    native, replay = reports["native"], reports["replay"]
    allocation, allocation_replay = reports["resource-native"], reports["resource-replay"]
    control = reports["counts-control"]
    fixtures = admission.load(ROOT / "tests/rankn_triangle_v1/cases.py",
        "triangle2409_final_unchanged_frozen_cases",
        admission.ORIGINAL_PINS["tests/rankn_triangle_v1/cases.py"])
    reader = admission.load(ROOT / "tests/rankn_triangle_v1/reference_rows.py",
        "triangle2409_final_complete_actual_reader",
        admission.ORIGINAL_PINS["tests/rankn_triangle_v1/reference_rows.py"])
    recipes = fixtures.cases()
    observed, reference_proof = reader.read(reference, recipes)
    admission.need(len(recipes) == len(observed) == native["cases"] == replay["cases"] == 4944
                   and native["population_sha256"] == replay["population_sha256"]
                   == fixtures.FROZEN_POPULATION_SHA256 == fixtures.digest(recipes)
                   and native["reference"] == reference_proof
                   and native["native_executed"] is True and native["actual_torch_comparison"] is True,
                   "all original4944 actual comparisons and full physical readback")
    admission.need(native["successes"] == reference_proof["counts"]["success"] == 4836
                   and native["argument_refusals"] == reference_proof["counts"]["error"] == 108,
                   "all frozen success and original argument-error rows")
    expected_controls = dict(protocol_refusals=8, successful_prefix_rollbacks=1,
        mutating_prefix_rollbacks=1, same_frame_copy_extremes=2, explicit_autograd_refusals=24)
    admission.need(native["controls"] == expected_controls
                   and replay["actual_native_execution_in_this_reader"] is False
                   and replay["torch_execution_in_this_reader"] is False,
                   "every original protocol, transactional and gradient refusal predicate")
    admission.need(replay["original_report_sha256"]
                   == inputs.records[str((original / "native/report.json").resolve())]["sha256"],
                   "full reader consumed this exact actual native report")
    native_files = complete_inventory(inputs, original / "native", original / "replay", replay)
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
                   and len(expected_names) == 156
                   and replay["complete_owner_bytes_read"]
                   == sum(row["complete_owner_bytes_read"] for row in replay["sessions"]),
                   "all original156 sessions and every physical Owner byte")

    expected_resource_counts = dict(actual_allocation_failures=36, successful_prefix_rollbacks=12,
        mutating_prefix_rollbacks=12, same_process_recoveries=12, stale_handle_refusals=12)
    admission.need(allocation["cases"] == allocation_replay["cases"] == len(allocation["sessions"])
                   == len(allocation_replay["sessions"]) == 12
                   and allocation["counts"] == allocation_replay["counts"] == expected_resource_counts
                   and allocation["native_executed"] is True
                   and allocation["torch_executed"] is False
                   and allocation["actual_child_address_limit_bytes"] == (20 << 20)
                   and allocation_replay["native_executed"] is False
                   and allocation_replay["torch_executed"] is False
                   and allocation["population_sha256"] == allocation_replay["population_sha256"],
                   "complete original twelve actual fixed-budget allocation and same-process recovery sessions")
    admission.need(allocation_replay["original_report_sha256"]
                   == inputs.records[str((original / "resource-native/report.json").resolve())]["sha256"],
                   "complete resource reader consumed this original report")
    resource_files = complete_inventory(inputs, original / "resource-native",
                                        original / "resource-replay", allocation_replay)
    resource_counts = {}
    for key in ("frames", "owner_observations", "rollback_frames"):
        admission.need(allocation[key] == allocation_replay[key]
                       == sum(row[key] for row in allocation["sessions"])
                       == sum(row[key] for row in allocation_replay["sessions"]),
                       "all actual and replayed original resource " + key)
        resource_counts[key] = allocation[key]
    admission.need(allocation_replay["complete_owner_bytes_read"]
                   == sum(row["complete_owner_bytes_read"] for row in allocation_replay["sessions"]),
                   "every physical resource Owner byte")

    negative = original / "counts-control"
    admission.need(control["mutated_field"] == "counts.actual_allocation_failures"
                   and control["original_value"] == 36 and control["changed_value"] == 35
                   and control["exit_code"] != 0 and control["original_evidence_unchanged"] is True
                   and control["native_executed"] is False and control["torch_executed"] is False
                   and control["unchanged_other_files"] == len(resource_files) - 1,
                   "unchanged original full-reader count corruption control")
    admission.need(inputs.read(negative / "stdout.bin", control["stdout"]) == b""
                   and b"every reported resource count equals complete replayed outcomes and frozen totals"
                   in inputs.read(negative / "stderr.bin", control["stderr"]),
                   "negative reader reached the exact original complete-count predicate")
    inputs.read(HERE / "verify.py", control["verifier"])
    inputs.read(HERE / "counts_control.py", control["controller"])
    inputs.read(original / "resource-native/report.json", control["original_report"])
    mutated = inputs.json(negative / "mutated-copy/report.json", control["mutated_report"])
    expected_mutation = copy.deepcopy(allocation)
    expected_mutation["counts"]["actual_allocation_failures"] = 35
    admission.need(mutated == expected_mutation, "only the original declared summary count changed")
    copied_paths = []
    for path in sorted((negative / "mutated-copy").rglob("*")):
        admission.need(not path.is_symlink(), "ordinary private count-control copy")
        if path.is_file():
            copied_paths.append(path.relative_to(negative / "mutated-copy").as_posix())
    admission.need(copied_paths == [row["path"] for row in resource_files],
                   "complete original private copy file population")
    for row in resource_files:
        if row["path"] != "report.json":
            inputs.read(negative / "mutated-copy" / row["path"],
                        {key: row[key] for key in ("bytes", "sha256")})

    custody = inputs.json(evidence / "triangle-reference-custody.json")
    admission.need(custody["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_TRIANGLE4944_REFERENCE"
                   and custody["cases"] == 4944 and custody["counts"] == reference_proof["counts"]
                   and custody["reference"] == reference_proof
                   and custody["triangular"] == fixtures.coverage(recipes)
                   and custody["all_complete_inputs_unchanged"] is True
                   and custody["original_reports_modified"] is False
                   and custody["actual_torch_executed_by_reader"] is False
                   and custody["native_executed_by_reader"] is False,
                   "complete actual fresh private interpreter, wheel and reference custody")
    for path, fact in custody["inputs"].items():
        inputs.read(path, fact)
    admission.need(admission.bind(binary, candidate) == build,
                   "entire original source/build/cold-pair admission unchanged at final qualification")
    result = dict(
        schema="heptatorch.nested-triangle.original4944-complete-qualification.v1",
        status="PASS_CLONE2413_COMPLETE_ORIGINAL4944_TRIANGLE_AND_RESOURCE12",
        build=build, source_derivations=proofs, original_cases=4944,
        original_successes=4836, original_argument_refusals=108,
        original_numerical_sessions=156, original_resource_sessions=12,
        actual_native_sessions=168, original_autograd_refusals=24,
        original_controls=expected_controls, original_resource_counts=expected_resource_counts,
        numerical=native_counts, resource=resource_counts,
        complete_owner_bytes_read=replay["complete_owner_bytes_read"] + allocation_replay["complete_owner_bytes_read"],
        numerical_original_files=len(native_files), resource_original_files=len(resource_files),
        whole_physical_replays_completed=True, original_count_corruption_control_completed=True,
        fresh_actual_original_reference=reference_proof, reference_custody=gate.identity(
            inputs.read(evidence / "triangle-reference-custody.json")),
        actual_stage_processes=process_identities, complete_inputs=inputs.recheck(),
        all_inputs_unchanged=True, finite_original_triangle_forward_population_qualified=True,
        original_numerical_owner_lifecycle_and_resource_predicates_changed=False,
        actual_native_execution_in_this_reader=False, actual_torch_execution_in_this_reader=False,
        all_receiving_parent_numerical_regressions_completed=False,
        triangular_autograd60011_qualified=False, public_I64_indices60012_qualified=False,
        Int32_triangular_forward_qualified=False, whole_pytorch_contract_qualified=False,
        full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in
        ("status", "original_cases", "original_successes", "original_argument_refusals",
         "actual_native_sessions", "original_autograd_refusals", "original_resource_counts",
         "numerical", "resource", "complete_owner_bytes_read")}, sort_keys=True))


if __name__ == "__main__":
    main()
