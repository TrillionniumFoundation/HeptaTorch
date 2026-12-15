#!/usr/bin/env python3
"""Join complete retained gate reports without rerunning or relabelling their producers."""
import argparse
import hashlib
import json
from pathlib import Path
import sys

SOURCE = "c557f392d5e0c56e37fe03296dc1d8cbe579f54ab4a15e1106dafd7283fea60e"
NATIVE = "e478f549d4523d93fb04b4aaaad94e8a47d3e9551a2bc57d717583cc9971a44d"
RECORDS = {
    "build": ("triangle_integrated_work/paired-v1/report.json", "PASS_TRIANGLE_INTEGRATED_PAIRED_COLD_BUILD_ONLY"),
    "build_after": ("triangle_integrated_work/paired-v1-final-gate-recheck.json", "PASS_COMPLETE_TRIANGLE_INTEGRATED_BUILD_RECORD_RECHECK"),
    "triangle": ("triangle_integrated_work/triangle4944-native-v1/report.json", "PASS_NATIVE_TRIANGLE_ACTUAL_DIFFERENTIAL"),
    "triangle_replay": ("triangle_integrated_work/triangle4944-replay-v1/report.json", "PASS_COMPLETE_TRIANGLE_RAW_REPLAY"),
    "indices": ("triangle_integrated_work/indices-native-actual-v1/report.json", "PASS_NATIVE_TRIANGLE_INDICES_DECLARED_POPULATION"),
    "indices_replay": ("triangle_integrated_work/indices-replay-actual-v1/report.json", "PASS_COMPLETE_TRIANGLE_INDICES_RAW_REPLAY"),
    "indices_resources": ("triangle_integrated_work/indices-resources-v1/report.json", "PASS_NATIVE_TRIANGLE_INDICES_ALLOCATION_RECOVERY"),
    "indices_resource_replay": ("triangle_integrated_work/indices-resources-replay-v1/report.json", "PASS_COMPLETE_TRIANGLE_INDICES_RESOURCE_REPLAY"),
    "indices_count_control": ("triangle_integrated_work/indices-resource-count-control-v1/report.json", "PASS_CHANGED_COUNT_REJECTED"),
    "autograd": ("native_gap/triangle-integrated-ad-actual906-v1/report.json", "PASS_NATIVE_TRIANGLE_INTEGRATED_AUTOGRAD_ACTUAL_DIFFERENTIAL"),
    "autograd_replay": ("native_gap/triangle-integrated-ad-actual906-replay-v1/report.json", "PASS_COMPLETE_TRIANGLE_INTEGRATED_AUTOGRAD_ACTUAL_DIFFERENTIAL_READBACK"),
    "autograd_resources": ("native_gap/triangle-integrated-ad-resources-v1/report.json", "PASS_NATIVE_TRIANGLE_INTEGRATED_AUTOGRAD_ALLOCATION_RECOVERY"),
    "autograd_resource_replay": ("native_gap/triangle-integrated-ad-resources-replay-v1/report.json", "PASS_COMPLETE_TRIANGLE_INTEGRATED_AUTOGRAD_RESOURCE_REPLAY"),
    "autograd_gradient_control": ("native_gap/triangle-integrated-ad-actual906-integrity-v1/report.json", "PASS_CHANGED_GRADIENT_REJECTED"),
    "training492": ("ancestor_training/training492-integrated2322-v1/report.json", "PASS_ORIGINAL_TRAINING492_ON_TRIANGLE_INTEGRATED2322"),
    "public_step56": ("ancestor_training/public-step56-integrated2322-v1/report.json", "PASS_PUBLIC_MODE1_STEP56_ON_INTEGRATED2322"),
    "mode0_original56": ("ancestor_training/mode0-original56-integrated2322-v1/report.json", "OPEN_TORCH_ERROR_STATE_NAMESPACE_DIFFERENCE"),
    "finite284": ("ancestor_training/finite284-integrated2322-v1/report.json", "PASS_ORIGINAL_FINITE284_ON_TRIANGLE_INTEGRATED2322"),
    "family94": ("ancestor_training/family94-integrated2322-v1/report.json", "PASS_ORIGINAL_FAMILY94_ON_TRIANGLE_INTEGRATED2322"),
    "native44": ("ancestor_training/native44-integrated2322-v1/report.json", "PASS_ORIGINAL_NATIVE44_ON_TRIANGLE_INTEGRATED2322"),
}


def identity(path):
    raw = Path(path).read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def need(value, message):
    if not value:
        raise ValueError(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(__debug__ and sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode,
         "isolated complete record reader")
    root = args.workspace.resolve(strict=True)
    inputs, data = {}, {}
    for name, (relative, status) in RECORDS.items():
        path = root / relative
        inputs[relative] = identity(path)
        record = json.loads(path.read_text())
        need(record["status"] == status, "original retained status: " + name)
        if "build" in record:
            need(record["build"]["native_sha256"] == NATIVE, "exact current executable: " + name)
            if "source_sha256" in record["build"]:
                need(record["build"]["source_sha256"] == SOURCE, "exact current source: " + name)
        if "binary" in record:
            need(record["binary"]["sha256"] == NATIVE, "exact original runner executable: " + name)
        if "build_before" in record:
            need(record["build_before"] == record["build_after"], "unchanged complete before/after build: " + name)
        need("full_pytorch_rewrite_complete" not in record or record["full_pytorch_rewrite_complete"] is False,
             "original scope remains bounded: " + name)
        data[name] = record

    for name, expected in (("runtime.hepta", SOURCE), ("heptatorch", NATIVE)):
        relative = "triangle_integrated_work/paired-v1/native-first/" + name
        inputs[relative] = identity(root / relative)
        need(inputs[relative]["sha256"] == expected, "entire actual application source and executable")
    build, after = data["build"], data["build_after"]
    need(build["functions"] == 2322 and build["complete_products_identical"] is True
         and after["source_sha256"] == SOURCE and after["native_sha256"] == NATIVE
         and after["source_inverse_regenerated"] is True and after["original_reports_modified"] is False
         and after["counts"] == dict(native_products=266, native_processes=86, coordinator_processes=4)
         and after["parent_mode"] == "provided_exact_2305", "complete local paired build and final recheck")

    for name, cases, files, owner_bytes in (("triangle", 4944, 74604, 24023357808),
                                          ("indices", 1368, 21960, 6762007344),
                                          ("autograd", 906, 31973, 10798522752)):
        run, replay = data[name], data[name + "_replay"]
        need(run["native_executed"] is True and run["actual_torch_comparison"] is True
             and run["cases"] == replay["cases"] == cases, "all actual same-image comparisons: " + name)
        for key in ("frames", "owner_observations", "rollback_frames"):
            need(run[key] == replay[key], "complete original replay census: " + name + "/" + key)
        need(replay.get("complete_files_read", replay.get("complete_original_files")) == files
             and replay["complete_owner_bytes_read"] == owner_bytes, "complete recorded raw replay: " + name)
        need(replay.get("original_report_sha256", replay.get("original_report", {}).get("sha256"))
             == inputs[RECORDS[name][0]]["sha256"], "reader bound this entire original report: " + name)
    need(data["indices"]["actual_reference_cases"] == 1318
         and data["indices"]["mathematical_boundary_cases"] == 50
         and data["autograd"]["backward_successes"] == 3624, "exact reference and separate boundary populations")
    for name, failures in (("indices_resources", dict(actual_allocation_failures=6, successful_prefix_rollbacks=2,
            mutating_prefix_rollbacks=2, same_process_recoveries=2, stale_handle_refusals=2)),
        ("autograd_resources", dict(backward_oom=18, forward_oom=12, forward_prefix_rollbacks=6,
            gradient_prefix_rollbacks=6, larger_budget_backward_successes=12,
            larger_budget_forward_successes=12, same_process_recoveries=6, stale_refusals=6))):
        replay_name = name.replace("resources", "resource_replay")
        need(data[name]["counts"] == data[replay_name]["counts"] == failures,
             "complete actual allocation and recovery counts: " + name)
    need(data["indices_count_control"]["exit_code"] != 0
         and data["indices_count_control"]["original_evidence_unchanged"] is True
         and data["autograd_gradient_control"]["reader_exit_code"] != 0
         and data["autograd_gradient_control"]["original_evidence_unchanged"] is True,
         "both independent changed-evidence controls preserve all originals")
    need(data["training492"]["totals"]["cases"] == 492
         and data["training492"]["all_original_owners_read_back"] is True
         and data["training492"]["original_gate_source_edits"] == 0,
         "complete original training492 population and unchanged original gate code")
    public = data["public_step56"]
    need(public["cases_executed"] == 56 and public["public_step_calls"] == 168
         and public["actual_torch_events_compared"] == 224
         and public["public_step_namespace_differences"] == public["reference_image_mismatches"]
         == public["reference_state_mismatches"] == 0, "complete actual public mode-1 population")
    need(data["mode0_original56"]["totals"]["namespace_differences"] == 36
         and data["mode0_original56"]["expected_exit_code"] == 2
         and data["mode0_original56"]["original_failure_reclassified"] is False,
         "original mode-0 failure population remains open")
    need(data["finite284"]["complete_original284"] is True
         and data["family94"]["complete_original94"] is True
         and data["native44"]["complete_original44"] is True
         and data["native44"]["replay_counts"]["complete_gate_replays"] == 44,
         "all original backward/family populations executed on this image")
    producer = Path(__file__).resolve()
    inputs[str(producer)] = identity(producer)
    for relative, expected in inputs.items():
        need(identity(root / relative) == expected, "entire report input unchanged: " + relative)
    scalar_keys = ("cases", "cases_executed", "actual_reference_cases", "mathematical_boundary_cases",
        "frames", "owner_observations", "rollback_frames", "backward_successes", "complete_files_read",
        "complete_original_files", "complete_owner_bytes_read", "public_step_calls", "actual_torch_events_compared",
        "caught_runtime_errors", "complete_owner_logical_bytes", "backwards", "transaction_rollbacks",
        "native_cases", "expected_exit_code", "reader_exit_code", "exit_code")
    records = {}
    for name, record in data.items():
        selected = {key: record[key] for key in scalar_keys if key in record and not isinstance(record[key], (dict, list))}
        for key in ("counts", "totals", "replay_counts", "owner_readback"):
            if key in record:
                selected[key] = record[key]
        records[name] = dict(path=RECORDS[name][0], original=inputs[RECORDS[name][0]],
            status=record["status"], observed=selected)
    result = dict(schema="heptatorch.triangle-integrated.local-recorded-qualification.v1",
        status="PASS_LOCAL_SAME_IMAGE_RECORDED_GATES", functions=2322,
        source_sha256=SOURCE, native_sha256=NATIVE, records=records, inputs=inputs,
        private_torch_execution_in_this_local_run=False,
        actual_reference_comparisons_executed_on_current_image=True,
        historical_passes_transferred=False, original_reports_modified=False,
        full_raw_replays_executed_by_bound_original_readers=True,
        native_execution_in_this_aggregator=False, torch_execution_in_this_aggregator=False,
        full_owner_replay_in_this_aggregator=False, independent_default_history_ci_qualified=False,
        original_mode0_namespace_differences=36, genuine_backward_owned_training48_qualified=False,
        whole_pytorch_contract_qualified=False, default_runtime_promoted=False,
        full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:
        stream.write(json.dumps(result, sort_keys=True, indent=2) + "\n")
    print(json.dumps(dict(status=result["status"], records=len(records), complete_inputs=len(inputs))))


if __name__ == "__main__":
    main()
