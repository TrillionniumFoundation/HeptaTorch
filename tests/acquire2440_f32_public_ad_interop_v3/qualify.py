#!/usr/bin/env python3
"""Bind all5436 same-graph trajectories, full physical replay and fresh original906 private custody."""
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
assert hashlib.sha256(_admission_raw).hexdigest() == "789145481d3cf592dbf01d14a7b01f2ed4542dc9e64c2f907c99bace7262005b"
_admission_spec = importlib.util.spec_from_file_location("f32_public_interop_complete_admission", _admission_path)
admission = importlib.util.module_from_spec(_admission_spec)
exec(compile(_admission_raw, str(_admission_path), "exec", dont_inherit=True, optimize=0), admission.__dict__)
assert _admission_path.read_bytes() == _admission_raw

routing = admission.load(HERE / "routing.py", "f32_public_interop_final_original_predicates",
                         "97f03e600af0b6a60a32ba1782c8e850aa90a8bc0819178af2631fb519a67988")
plan = routing.plan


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
    reference = evidence / "triangle-reference/observed"
    execution = evidence / "interop-qualification"
    build = admission.bind(binary, candidate)
    gate = admission.current_binding()
    inputs = gate.Inputs()
    for path in admission.producer_paths():
        inputs.read(path)
    launch = admission.load(HERE / "launch.py", "f32_public_interop_complete_stage_plan",
                            "7550efc266c88436a751723ffcb96828afa307046b82e0bb259d186015c70a5a")
    source_check = admission.load(HERE / "check.py", "f32_public_interop_complete_source_readback",
                                  "0f84fee73d9d14067322b7345a206f203a8bf7533cb2480a059fc575f0369542")
    preflight = inputs.json(evidence / "interop-source-preflight.json")
    census, coverage = routing.predicate_census(), plan.coverage()
    ledger = inputs.json(HERE / "source-edits.json")
    admission.need(preflight["status"] == "PASS_F32_PUBLIC_V2_SAME_GRAPH_SOURCE_AND_ROUTE_ADMISSION"
                   and preflight["admission_inverse"] == source_check.admission_inverse(ledger)
                   and preflight["complete_gate_source_inverse"] == admission.successor_source_proof()
                   and preflight["negative_host_reader_budget"] == dict(
                       original_seconds=180,current_seconds=1800,outer_supervision_seconds=2400,
                       complete_original_negative_inverse=True,native_request_and_memory_limits_changed=False)
                   and preflight["complete_current_negative_source"] ==
                       gate.identity(inputs.read(HERE / "negative.py"))
                   and preflight["original_predicate_code_census"] == census
                   and preflight["complete_payload_abi"] == routing.wire_abi()
                   and preflight["complete_CodeType_reference_stability"] == routing.code_reference_stability()
                   and preflight["coverage"] == coverage
                   and preflight["own_python_source_count"] == 9
                   and preflight["rejected_source_and_route_control_count"] == 20
                   and len(set(preflight["rejected_controls"])) == 20
                   and preflight["native_executed"] is False and preflight["torch_executed"] is False,
                   "all original source predicates and complete actual pre-bootstrap route admission")
    admission.need(admission.canonical(preflight["explicit_protocol_control_plan"]) ==
                       admission.canonical(source_check.protocol_plan_controls())
                   and preflight["explicit_protocol_control_plan"]["rejected_condition_count"] == 12
                   and preflight["explicit_protocol_control_plan"]["native_error_response_simulated"] is False
                   and preflight["explicit_protocol_control_plan"]["actual_native_migration_executed"] is False,
                   "all12 additional pure plan controls retain the original20 and simulate no native outcomes")
    for path, fact in preflight["sources"].items():
        inputs.read(path, fact)
    launched = inputs.json(execution / "report.json")
    admission.need(launched["status"] == "PASS_F32_PUBLIC_V2_SAME_GRAPH_THREE_COMPLETE_STAGES"
                   and launched["stages_completed"] == len(launched["stages"]) == 3
                   and launched["build"] == build and launched["coverage"] == coverage
                   and launched["all_inputs_unchanged"] is True,
                   "all three actual processes on the complete admitted acquire2440 image")
    reports, process_identities = {}, {}
    planned = launch.plan(binary, candidate, reference, execution)
    admission.need(tuple(row[4] for row in planned) == (10800,10800,2400),
                   "unchanged native/full replay limits and explicit bounded pure-host corruption reader supervision")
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
                       "exact actual complete stage invocation and process identity")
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
    recipes = plan.recipes()
    observed, reference_proof = routing.original.reader.read(reference, recipes)
    admission.need(len(recipes) == len(observed) == plan.ORIGINAL_CASES
                   and reference_proof["counts"] == dict(success=906, error=0,
                       backward_success=3624, backward_error=0)
                   and native["cases"] == native["planned_cases"] == replay["cases"] == plan.NATIVE_CASES
                   and native["backward_successes"] == replay["backward_successes"] == plan.BACKWARDS
                   and native["reference"] == replay["reference"] == reference_proof
                   and native["coverage"] == replay["coverage"] == coverage
                   and native["post_execution_build"] == build
                   and native["native_executed"] is True and native["actual_torch_comparison"] is True
                   and replay["actual_torch_comparison"] is True,
                   "all fresh906 actual observations and all5436 same-graph native trajectories")
    expected_entries = {str(entry): plan.BACKWARDS_PER_ENTRY for entry in plan.ENTRIES}
    unique_tensors = {"leaf": 2, "chain": 3, "branch": 4, "transpose": 3}
    expected_getters = len(plan.SCHEDULES) // len(plan.ENTRIES) * 5 * sum(
        unique_tensors[row["category"]] for row in recipes)
    admission.need(native["native_backward_calls_per_entry"]
                       == replay["native_backward_calls_per_entry"] == expected_entries
                   and replay["gradient_getter_calls_per_entry"]
                       == {str(entry): expected_getters for entry in plan.ENTRIES}
                   and native["controls"] == replay["controls"] == plan.CONTROL_TOTALS
                   and native["original_predicate_code_census"]
                       == native["post_execution_predicate_code_census"]
                       == replay["original_predicate_code_census"]
                       == replay["post_execution_predicate_code_census"] == census
                   and native["complete_build_equal_after_execution"] is True
                   and native["complete_predicate_code_equal_after_execution"] is True
                   and replay["complete_build_equal_after_execution"] is True
                   and replay["complete_predicate_code_equal_after_execution"] is True
                   and replay["native_executed_by_reader"] is False
                   and replay["torch_executed_by_reader"] is False
                   and replay["original_evidence_modified"] is False
                   and replay["physical_response_projection_used"] is False
                   and native["physical_response_projection_used"] is False,
                   "every actual physical entry, unchanged original control and full independent reader")
    inputs.read(execution / "native/report.json", replay["original_report"])
    native_files = complete_inventory(inputs, execution / "native", replay["original_inventory"],
        replay["complete_original_files"], replay["complete_original_bytes"])
    admission.need(type(native["protocol_control_migrations"]) is list
                   and type(replay["protocol_control_migrations"]) is list
                   and len(native["protocol_control_migrations"]) ==
                       len(replay["protocol_control_migrations"]) == 1
                   and admission.canonical(native["protocol_control_migrations"]) ==
                       admission.canonical(replay["protocol_control_migrations"])
                   and admission.canonical(native["protocol_control_migration_totals"]) ==
                       admission.canonical(replay["protocol_control_migration_totals"]) ==
                       admission.canonical(plan.PROTOCOL_MIGRATION_TOTALS),
                   "one exact protocol-domain migration independently required by both actual producers")
    protocol_migration = routing.validate_protocol_migration(
        native["protocol_control_migrations"][0], execution / "native/original-controls")
    admission.need(protocol_migration["before"] == dict(frames=2, owners=0, rollbacks=0)
                   and protocol_migration["after"] == dict(frames=4, owners=4, rollbacks=2),
                   "the first original version control has both actual requests after initialization and leaf creation")
    expected_names = [row["directory"] for row in plan.sessions()] + ["original-controls"]
    admission.need([row["directory"] for row in native["sessions"]]
                       == [row["directory"] for row in replay["sessions"]] == expected_names
                   and len(expected_names) == plan.TOTAL_SESSIONS
                   and replay["complete_owner_bytes_read"]
                       == sum(row["complete_owner_bytes_read"] for row in replay["sessions"]),
                   "all175 actual and replayed processes and every retained physical Owner byte")
    counters = {}
    for key in ("frames", "owner_observations", "rollback_frames"):
        admission.need(native[key] == replay[key]
                       == sum(row[key] for row in native["sessions"])
                       == sum(row[key] for row in replay["sessions"]),
                       "entire actual and replayed " + key)
        counters[key] = native[key]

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
    expected_changed[0] = routing.original.reader.canonical(first).encode()
    admission.need(inputs.read(negative / "changed-evidence/cases.jsonl", control["changed_file_after"])
                   == b"\n".join(expected_changed) + b"\n",
                   "exactly the original single saved-gradient byte mutation")
    copied = copy.deepcopy(native_files)
    copied["cases.jsonl"] = control["changed_file_after"]
    complete_inventory(inputs, negative / "changed-evidence", copied, len(copied),
                       sum(row["bytes"] for row in copied.values()))

    collection_root = evidence / "triangle-reference"
    collection = inputs.json(collection_root / "report.json")
    reference_receipt = inputs.json(collection_root / "execution/runner.json")
    python = Path(collection["selected_private_python"]).resolve(strict=True)
    prefix = Path(collection["selected_private_prefix"]).resolve(strict=True)
    wheel = prefix / "pytorch-reference-wheel.whl"
    lock = prefix / "strict-oracle.lock"
    reference_argv = [str(python), "-I", "-B",
        str(ROOT / "tests/rankn_triangle_autograd_v1/reference.py"),
        "--wheel", str(wheel), "--lock", str(lock), "--output", str(reference)]
    admission.need(collection["status"] == "PASS_FRESH_PRIVATE_ORIGINAL906_TRIANGLE_AUTOGRAD_REFERENCE"
                   and collection["cases"] == plan.ORIGINAL_CASES
                   and collection["counts"] == reference_proof["counts"]
                   and collection["population_sha256"] == plan.fixtures().POPULATION
                   and collection["actual_torch_executed_by_original_producer"] is True
                   and collection["original_reference_source_unchanged"] is True
                   and collection["complete_original_reference_reader_executed"] is True
                   and collection["all_inputs_unchanged"] is True
                   and python == prefix / "bin/python3.12"
                   and collection["argv"] == reference_receipt["argv"] == reference_argv
                   and collection["actual_process_pid"] == reference_receipt["pid"],
                   "one fresh complete original906 producer in the actual supervised private interpreter")
    admission.need(admission.completed(reference_receipt, collection_root / "execution", inputs)
                       == collection["process"],
                   "entire fresh actual reference process and both complete EOF streams")
    inputs.read(reference / "report.json", collection["reference_report"])
    inputs.read(collection_root / "readback.json", collection["reference_readback"])
    admission.need(inputs.json(collection_root / "readback.json") == reference_proof,
                   "complete original reference reader provenance")
    for path, fact in collection["complete_inputs"].items():
        inputs.read(path, fact)
    custody = inputs.json(evidence / "triangle-reference-custody.json")
    admission.need(custody["status"] == "PASS_COMPLETE_PRIVATE_ACTUAL_TRIANGLE_AUTOGRAD906_REFERENCE"
                   and custody["cases"] == plan.ORIGINAL_CASES
                   and custody["counts"] == reference_proof["counts"]
                   and custody["reference"] == reference_proof
                   and custody["triangular_autograd"] == plan.fixtures().coverage(recipes)
                   and custody["all_complete_inputs_unchanged"] is True
                   and custody["original_reports_modified"] is False
                   and custody["actual_torch_executed_by_reader"] is False
                   and custody["native_executed_by_reader"] is False,
                   "entire private Python, installed support, official wheel and actual reference custody")
    for path, fact in custody["inputs"].items():
        inputs.read(path, fact)
    admission.need(admission.bind(binary, candidate) == build
                   and routing.predicate_census() == census,
                   "all full source/cold-pair and unchanged callable identities at final readback")
    result = dict(
        schema="heptatorch.f32-public-ad-v2.complete-same-graph-qualification.v1",
        status="PASS_COMPLETE_F32_PUBLIC_V2_ORIGINAL906_SIX_ORDERS_5436",
        build=build, coverage=coverage, original_reference_graphs=plan.ORIGINAL_CASES,
        actual_native_graphs=plan.NATIVE_CASES, actual_native_backwards=plan.BACKWARDS,
        actual_native_sessions=plan.TOTAL_SESSIONS,
        native_backward_calls_per_entry=expected_entries,
        gradient_getter_calls_per_entry={str(entry): expected_getters for entry in plan.ENTRIES},
        original_controls=plan.CONTROL_TOTALS, numerical=counters,
        protocol_control_migration=protocol_migration,
        protocol_control_migration_totals=plan.PROTOCOL_MIGRATION_TOTALS,
        protocol_migration_source_controls=preflight["explicit_protocol_control_plan"],
        original_protocol_control_totals_unchanged=True,
        current60011_version2_missing_handle_and_version3_format_errors_executed=True,
        additional_physical_protocol_frame_count=1,
        complete_owner_bytes_read=replay["complete_owner_bytes_read"],
        complete_original_files=len(native_files),
        whole_physical_replays_completed=True, original_gradient_corruption_control_completed=True,
        negative_host_reader_budget=preflight["negative_host_reader_budget"],
        fresh_actual_original_reference=reference_proof,
        fresh_reference_process=collection["process"],
        reference_custody=gate.identity(inputs.read(evidence / "triangle-reference-custody.json")),
        actual_stage_processes=process_identities, original_predicate_code_census=census,
        complete_inputs=inputs.recheck(), all_inputs_unchanged=True,
        original_numerical_owner_and_replay_predicates_changed=False,
        actual_response_headers_rewritten=False,
        public217_and221_version2_share_existing_generic57_F32_graph=True,
        all_six_same_leaf_same_graph_backward_orders_qualified=True,
        actual_native_execution_in_this_reader=False, actual_torch_execution_in_this_reader=False,
        old_version1_source_refusals_unchanged=True,
        original217v1_and221v1_full_populations_reexecuted=False,
        v2_clear_view_and_saved_gradient_lifetimes_qualified=False,
        original_resource12_qualified=False,
        Half_typed_VJP_triangle_traversal_qualified=False,
        all_receiving_parent_numerical_regressions_completed=False,
        whole_pytorch_contract_qualified=False, full_pytorch_rewrite_complete=False)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("x") as stream:
        json.dump(result, stream, sort_keys=True, indent=2, allow_nan=False)
        stream.write("\n")
    print(json.dumps({key: result[key] for key in
        ("status", "original_reference_graphs", "actual_native_graphs", "actual_native_backwards",
         "actual_native_sessions", "native_backward_calls_per_entry",
         "gradient_getter_calls_per_entry", "numerical", "complete_owner_bytes_read")}, sort_keys=True))


if __name__ == "__main__":
    main()
