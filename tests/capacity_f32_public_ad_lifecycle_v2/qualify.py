#!/usr/bin/env python3
"""Read all720 lifecycle cases, complete physical replay and fresh independent private Torch custody."""
import argparse
import copy
import json
import sys


import hashlib
import importlib.util
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
_admission_path = HERE / "admission.py"
_admission_raw = _admission_path.read_bytes()
assert hashlib.sha256(_admission_raw).hexdigest() == "ccdc1630b42e74660b2a5f9251e775cf4758c97f0f97a89b5210e319bdf36f43"
_admission_spec = importlib.util.spec_from_file_location("capacity2409_F32_lifecycle_exact_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

native_module = admission.load(HERE / "native.py", "f32_lifecycle_final_complete_native_predicates",
                               "2bc772ee5b75e558afb5d9fab405059ff3ffa8adc34f90eec51da039499ea4f7")
lifecycle, fixtures, reader, derive = native_module.lifecycle, native_module.cases, native_module.reader, native_module.derive
def complete_inventory(inputs, root, rows, count, byte_count):
    root = Path(root).resolve(strict=True)
    present = []
    for path in sorted(root.rglob("*")):
        admission.need(not path.is_symlink(), "no complete evidence symlink redirection")
        if path.is_file():
            present.append(path.relative_to(root).as_posix())
    admission.need(sorted(rows) == present and len(rows) == count
                   and sum(row["bytes"] for row in rows.values()) == byte_count,
                   "every physical evidence file and exact complete byte census")
    for relative, fact in rows.items():
        admission.need(set(fact) == {"bytes", "sha256"}, "complete original file identity")
        path = (root / relative).resolve(strict=True)
        admission.need(path.is_relative_to(root), "bounded complete physical evidence")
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
    reference = evidence / "lifecycle-reference/observed"
    execution = evidence / "lifecycle-qualification"
    build = admission.bind(binary, candidate)
    gate = admission.current_binding()
    inputs = gate.Inputs()
    producers = admission.source_inventory(inputs)
    launch = admission.load(HERE / "launch.py", "f32_lifecycle_complete_stage_plan",
                            "21fb88084ac14afcddc580d95644bb549bcb8f6abd9385304adb687ab02ff5e5")
    source_check = admission.load(HERE / "check.py", "f32_lifecycle_complete_source_readback",
                                  "3559d0c7b9900ef7b24b9e96d6af71631dd1278d3ad7e8d3ba0d94b10e170e53")
    preflight = inputs.json(evidence / "lifecycle-source-preflight.json")
    recipes = fixtures.cases()
    coverage = fixtures.coverage(recipes)
    proof, predicates = derive.derive_all(), native_module.predicates()
    payload_abi = lifecycle.wire_abi()
    code_stability = derive.code_reference_stability()
    constant_controls = derive.code_constant_controls()
    native_entry_code = derive.assert_actual_module(native_module)
    admission.need(preflight["status"] == "PASS_F32_V2_LIFECYCLE720_SOURCE_AND_ABI_ADMISSION"
                   and preflight["source_inverses"] == proof
                   and preflight["complete_gate_source_inverse"] == admission.successor_source_proof()
                   and preflight["actual_predicates"] == predicates
                   and preflight["actual_native_entry_code"] == native_entry_code
                   and preflight["actual_payload_abi"] == payload_abi
                   and preflight["complete_CodeType_reference_stability"] == code_stability
                   and preflight["complete_typed_constant_controls"] == constant_controls
                   and preflight["coverage"] == coverage
                   and preflight["own_python_source_count"] == 15
                   and preflight["rejected_source_code_and_ABI_control_count"] == 27
                   and len(set(preflight["rejected_controls"])) == 27
                   and preflight["complete_producer_identities"] == producers
                   and preflight["all_inputs_unchanged"] is True
                   and preflight["original_transport_replay_and_numeric_methods_unchanged"] is True
                   and preflight["native_executed"] is False and preflight["torch_executed"] is False,
                   "six whole-source inverses, complete actual CodeTypes, actual Payload ABI and all27 controls")
    for path, fact in preflight["complete_inputs"].items():
        inputs.read(path, fact)
    launched = inputs.json(execution / "report.json")
    admission.need(launched["status"] == "PASS_F32_V2_LIFECYCLE720_THREE_COMPLETE_STAGES"
                   and launched["stages_completed"] == len(launched["stages"]) == 3
                   and launched["build"] == build and launched["coverage"] == coverage
                   and launched["all_inputs_unchanged"] is True
                   and launched["complete720_actual_lifecycle_cases_executed"] is True
                   and launched["complete_physical_reader_executed"] is True
                   and launched["unchanged_original_gradient_corruption_control_executed"] is True,
                   "all three completed actual processes on the exact whole capacity2409 image")
    reports, process_identities = {}, {}
    planned = launch.plan(binary, candidate, reference, execution)
    admission.need([row["name"] for row in launched["stages"]] == [row[0] for row in planned],
                   "complete declared stage order")
    for (name, script, arguments, status, timeout), stage in zip(planned, launched["stages"]):
        directory = execution / "processes" / name
        receipt = inputs.json(directory / "runner.json")
        expected_argv = [sys.executable, "-I", "-S", "-B", str(HERE / script), *arguments]
        admission.need(receipt["argv"] == stage["argv"] == expected_argv
                       and stage["script"] == script and stage["status"] == status
                       and receipt["pid"] == stage["process_pid"]
                       and receipt["timeout_seconds"] == stage["timeout_seconds"] == timeout,
                       "exact complete stage argv, actual PID and bounded process lifetime")
        process_identities[name] = admission.completed(receipt, directory, inputs)
        admission.need(process_identities[name] == stage["process"], "whole actual supervisor receipt")
        path = execution / name / "report.json"
        inputs.read(path, stage["report"])
        reports[name] = inputs.json(path)
        admission.need(reports[name]["status"] == status, "entire actual stage outcome")
        if name != "gradient-control":
            admission.need(reports[name]["build"] == build, "same whole source and exact native image")
    for path, fact in launched["complete_inputs"].items():
        inputs.read(path, fact)
    native, replay, control = reports["native"], reports["replay"], reports["gradient-control"]
    observed, reference_proof = reader.read(reference, recipes)
    admission.need(len(recipes) == len(observed) == 720
                   and reference_proof["counts"] == dict(success=720, error=0,
                       backward_success=4320, backward_error=0)
                   and reference_proof["coverage"] == coverage
                   and reference_proof["lifetime_phases"] == 12960
                   and native["cases"] == native["planned_cases"] == replay["cases"] == 720
                   and native["backward_successes"] == replay["backward_successes"] == 4320
                   and native["rolled_back_backward_requests"] == replay["rolled_back_backward_requests"] == 2160
                   and native["total_native_backward_requests"] == replay["total_native_backward_requests"] == 6480
                   and native["full_lifetime_phases"] == replay["full_lifetime_phases"] == 12960
                   and native["private_leaf_backward_successes"] == 1440
                   and native["private_intermediate_backward_successes"] == 720
                   and native["reference"] == replay["reference"] == reference_proof
                   and native["coverage"] == replay["coverage"] == coverage
                   and native["post_execution_build"] == replay["post_execution_build"] == build
                   and native["complete_build_equal_after_execution"] is True
                   and replay["complete_build_equal_after_execution"] is True
                   and native["native_executed"] is True and native["actual_torch_comparison"] is True
                   and replay["actual_torch_comparison"] is True,
                   "all720 fresh actual graphs,4320 commits,2160 rollback backwards and12960 full phases")
    expected_controls = dict(
        complete_unchanged_original_controls=dict(protocol_refusals=8,
            successful_prefix_rollbacks=1,unsupported_dtype_or_rank_refusals=9),
        selected_version2_protocol_refusals=21,
        selected_version2_successful_view_prefix_rollbacks=1,
        original_refusal_expectations_changed=False)
    replay_module = admission.load(HERE / "replay.py", "f32_lifecycle_final_complete_reader",
                                   "ac778ee11a475800b5bacca391b5dc69d37c4cbe92e2b598f5b548c896d8e794")
    admission.need(native["controls"] == expected_controls
                   and native["source_inverses"] == native["post_execution_source_inverses"]
                       == replay["source_inverses"] == replay["post_execution_source_inverses"] == proof
                   and native["actual_predicates"] == native["post_execution_actual_predicates"]
                       == replay["actual_predicates"] == replay["post_execution_actual_predicates"] == predicates
                   and native["complete_predicate_code_equal_after_execution"] is True
                   and replay["complete_predicate_code_equal_after_execution"] is True
                   and native["actual_entry_code"] == native["post_execution_actual_entry_code"] == native_entry_code
                   and replay["actual_reader_code"] == replay["post_execution_actual_reader_code"]
                       == derive.assert_actual_module(replay_module)
                   and native["native_query_abi"] == native["post_execution_native_query_abi"]
                       == replay["native_query_abi"] == lifecycle.source_abi(candidate)
                   and native["complete_CodeType_reference_stability"]
                       == replay["complete_CodeType_reference_stability"] == code_stability
                   and native["complete_typed_constant_controls"]
                       == replay["complete_typed_constant_controls"] == constant_controls
                   and replay["native_executed_by_reader"] is False
                   and replay["torch_executed_by_reader"] is False
                   and replay["original_evidence_modified"] is False
                   and replay["complete_JSON_ABI_normalized_without_projection"] is True
                   and native["all_inputs_unchanged"] is True,
                   "complete unchanged original controls and all physical source, decoder and query-ABI predicates")
    inputs.read(execution / "native/report.json", replay["original_report"])
    native_files = complete_inventory(inputs, execution / "native", replay["original_inventory"],
        replay["complete_original_files"], replay["complete_original_bytes"])
    expected_names = [f"batch-{i:04d}" for i in range(23)] + ["controls"]
    admission.need([row["directory"] for row in native["sessions"]]
                       == [row["directory"] for row in replay["sessions"]] == expected_names
                   and len(expected_names) == 24
                   and replay["complete_owner_bytes_read"]
                       == sum(row["complete_owner_bytes_read"] for row in replay["sessions"]),
                   "all24 actual and replayed processes and every retained physical Owner byte")
    counters = {}
    for key in ("frames", "owner_observations", "rollback_frames"):
        admission.need(native[key] == replay[key]
                       == sum(row[key] for row in native["sessions"])
                       == sum(row[key] for row in replay["sessions"]),
                       "entire actual and replayed " + key)
        counters[key] = native[key]
    admission.need(counters["rollback_frames"] == 5800,
                   "all5760 lifecycle rollback/stale frames and40 complete protocol controls")

    negative = execution / "gradient-control"
    reason = "all raw-owner, graph, gradient and numerical observations replay exactly"
    negative_argv = [sys.executable, "-I", "-S", "-B", str(HERE / "replay.py"),
        "--native", str(negative / "changed-evidence"), "--runtime", str(binary),
        "--build-report", str(candidate), "--output", str(negative / "refused-reader-output"),
        "--reference", str(reference)]
    admission.need(control["changed_file"] == "cases.jsonl"
                   and control["reader_exit_code"] == 1
                   and control["expected_stderr_fragment"] == reason
                   and control["reader_argv"] == negative_argv
                   and control["original_evidence_unchanged"] is True
                   and control["other_private_files_unchanged"] is True
                   and control["native_executed"] is False and control["torch_executed"] is False
                   and control["complete_original_files"] == len(native_files)
                   and control["unchanged_private_files"] == len(native_files) - 1
                   and control["original_inventory"] == native_files
                   and control["changed_file_before"] == native_files["cases.jsonl"],
                   "entire unchanged original saved-gradient corruption gate on this physical matrix")
    inputs.read(negative / "reader.stdout.bin", control["stdout"])
    admission.need(reason.encode() in inputs.read(negative / "reader.stderr.bin", control["stderr"]),
                   "negative reader reached the actual full gradient and Owner comparison")
    original_lines = inputs.read(execution / "native/cases.jsonl").splitlines()
    first = json.loads(original_lines[0])
    gradient = first["backward"][0]["gradients"]["root"]
    admission.need(gradient is not None and gradient["numel"] > 0,
                   "first original observed gradient has actual bytes")
    raw = bytearray.fromhex(gradient["logical_hex"])
    raw[0] ^= 1
    gradient["logical_hex"] = raw.hex()
    expected_changed = list(original_lines)
    expected_changed[0] = reader.canonical(first).encode()
    admission.need(inputs.read(negative / "changed-evidence/cases.jsonl", control["changed_file_after"])
                   == b"\n".join(expected_changed) + b"\n",
                   "exactly the original single saved-gradient byte mutation")
    copied = copy.deepcopy(native_files)
    copied["cases.jsonl"] = control["changed_file_after"]
    complete_inventory(inputs, negative / "changed-evidence", copied, len(copied),
                       sum(row["bytes"] for row in copied.values()))

    collection_root = evidence / "lifecycle-reference"
    collection = inputs.json(collection_root / "report.json")
    reference_receipt = inputs.json(collection_root / "execution/runner.json")
    python = Path(collection["selected_private_python"]).resolve(strict=True)
    prefix = Path(collection["selected_private_prefix"]).resolve(strict=True)
    wheel = prefix / "pytorch-reference-wheel.whl"
    lock = prefix / "strict-oracle.lock"
    reference_argv = [str(python), "-I", "-B",
        str(HERE / "reference.py"),
        "--wheel", str(wheel), "--lock", str(lock), "--output", str(reference)]
    admission.need(collection["status"] == "PASS_FRESH_PRIVATE_ACTUAL_F32_V2_LIFECYCLE720_REFERENCE"
                   and collection["cases"] == 720
                   and collection["counts"] == reference_proof["counts"]
                   and collection["population_sha256"] == fixtures.POPULATION
                   and collection["actual_torch_executed_by_full_derived_producer"] is True
                   and collection["complete_original_reference_custody_predicates_preserved"] is True
                   and collection["complete_lifecycle_reference_reader_executed"] is True
                   and collection["all_inputs_unchanged"] is True
                   and python == prefix / "bin/python3.12"
                   and collection["argv"] == reference_receipt["argv"] == reference_argv
                   and collection["actual_process_pid"] == reference_receipt["pid"],
                   "one fresh complete actual720 lifecycle producer in the actual supervised private interpreter")
    admission.need(admission.completed(reference_receipt, collection_root / "execution", inputs)
                       == collection["process"],
                   "entire fresh actual reference process and both complete EOF streams")
    inputs.read(reference / "report.json", collection["reference_report"])
    inputs.read(collection_root / "readback.json", collection["reference_readback"])
    admission.need(inputs.json(collection_root / "readback.json") == reference_proof,
                   "complete original reference reader provenance")
    for path, fact in collection["complete_inputs"].items():
        inputs.read(path, fact)
    custody = inputs.json(evidence / "lifecycle-reference-custody.json")
    admission.need(custody["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_F32_V2_LIFECYCLE720_REFERENCE"
                   and custody["cases"] == 720
                   and custody["counts"] == reference_proof["counts"]
                   and custody["reference"] == reference_proof
                   and custody["lifecycle"] == coverage
                   and custody["all_complete_inputs_unchanged"] is True
                   and custody["original_reports_modified"] is False
                   and custody["actual_torch_executed_by_reader"] is False
                   and custody["native_executed_by_reader"] is False,
                   "entire private Python, installed support, official wheel and actual reference custody")
    for path, fact in custody["inputs"].items():
        inputs.read(path, fact)
    admission.need(admission.bind(binary, candidate) == build
                   and native_module.predicates() == predicates
                   and derive.derive_all() == proof
                   and derive.assert_actual_module(native_module) == native_entry_code
                   and lifecycle.wire_abi() == payload_abi
                   and derive.code_reference_stability() == code_stability
                   and derive.code_constant_controls() == constant_controls
                   and admission.source_inventory(inputs) == producers
                   and reader.read(reference, recipes)[1] == reference_proof,
                   "all complete source, CodeTypes, actual reference, query bytes and cold-pair identities unchanged")
    result = dict(
        schema="heptatorch.f32-public-ad-v2.complete-lifecycle720-qualification.v1",
        status="PASS_COMPLETE_F32_PUBLIC_V2_LIFECYCLE720",
        build=build, coverage=coverage, actual_reference_graphs=720,
        actual_reference_backwards=4320, actual_native_graphs=720,
        actual_native_backward_commits=4320, rolled_back_native_backward_requests=2160,
        total_actual_native_backward_requests=6480, actual_native_sessions=24,
        full_actual_lifetime_phases=12960,
        actual_private_leaf_backward_commits=1440, actual_private_intermediate_backward_commits=720,
        successful_backward_calls_per_entry=coverage["successful_backwards_per_entry"],
        rolled_back_backward_requests_per_entry=coverage["rolled_back_backwards_per_entry"],
        complete_original_and_selected_v2_controls=expected_controls, numerical=counters,
        complete_owner_bytes_read=replay["complete_owner_bytes_read"],
        complete_original_files=len(native_files), complete_original_bytes=replay["complete_original_bytes"],
        whole_physical_replays_completed=True, unchanged_original_gradient_corruption_control_completed=True,
        fresh_actual_lifecycle_reference=reference_proof,
        fresh_reference_process=collection["process"],
        reference_custody=gate.identity(inputs.read(evidence / "lifecycle-reference-custody.json")),
        actual_stage_processes=process_identities, complete_source_inverses=proof,
        actual_predicates=predicates, actual_native_entry_code=native_entry_code,
        actual_payload_abi=payload_abi, native_query_abi=native["native_query_abi"],
        complete_CodeType_reference_stability=code_stability, complete_typed_constant_controls=constant_controls,
        complete_actual_predicates_equal_before_and_after_native_and_replay=True,
        complete_inputs=inputs.recheck(), all_inputs_unchanged=True,
        original_transport_and_physical_replay_method_bodies_changed=False,
        original_numerical_comparator_changed=False,
        actual_response_headers_rewritten=False, host_VJP_computation_used=False,
        public217_and221_version2_share_existing_generic57_F32_graph=True,
        all_six_same_leaf_same_graph_lifetime_orders_qualified=True,
        root_clear_and_three_real_public_gradient_exports_qualified=True,
        both_graph_first_and_public_gradient_first_release_orders_qualified=True,
        actual_native_execution_in_this_reader=False, actual_torch_execution_in_this_reader=False,
        old_version1_source_refusals_unchanged=True,
        complete_original5436_population_reexecuted_by_this_gate=False,
        original217v1_and221v1_full_populations_reexecuted=False,
        original_resource12_qualified=False, Half_typed_VJP_triangle_traversal_qualified=False,
        all_receiving_parent_numerical_regressions_completed=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in
        ("status", "actual_reference_graphs", "actual_native_graphs",
         "actual_native_backward_commits", "rolled_back_native_backward_requests",
         "full_actual_lifetime_phases", "actual_native_sessions", "numerical", "complete_owner_bytes_read")},
        sort_keys=True))


if __name__ == "__main__":
    main()
