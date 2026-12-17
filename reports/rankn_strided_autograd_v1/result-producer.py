#!/usr/bin/env python3
"""Bind completed 2088 raw runs without re-executing HIA or Torch."""
import argparse
import hashlib
import json
from pathlib import Path


def require(condition, description):
    if not condition:
        raise AssertionError(description)


def identity(path):
    data = Path(path).read_bytes()
    return {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def read(path):
    data = Path(path).read_bytes()
    return json.loads(data), {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--work", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    root = args.work.resolve()
    require(not args.output.exists(), "fresh qualification output")
    names = ("native2394-v1", "replay2394-v1", "negative2394-v1")
    records, reports, captures = {}, {}, {}
    for name in names:
        report, ident = read(root / name / "report.json")
        records[name] = report
        reports[name] = {"path": str(root / name / "report.json"), **ident}
        capture, capture_ident = read(root / (name + ".process.json"))
        require(capture["exit_code"] == 0 and capture["stdout_EOF"] is True
                and capture["stderr_EOF"] is True, "successful actual process termination " + name)
        for stream in ("stdout", "stderr"):
            require(identity(root / (name + "." + stream)) == capture[stream], "whole captured stream " + name)
        require(capture["stderr"]["bytes"] == 0, "empty successful process stderr " + name)
        captures[name] = {"record": capture_ident, **capture}
    native, replay, negative = (records[name] for name in names)
    require(native["status"] == "PASS_NATIVE_ACTUAL_STRIDED_AUTOGRAD2088", "native status")
    require(replay["status"] == "PASS_COMPLETE_STRIDED_AUTOGRAD2088_RAW_READBACK", "pure status")
    require(negative["status"] == "PASS_STRIDED_AUTOGRAD_CHANGED_CASE_AND_COUNT_REJECTED", "negative status")
    expected = dict(cases=2088, forward_success=2088, backward_success=8352,
                    gradient_clear=2088, prefix_rollbacks=12528,
                    stale_refusals=10440, actual_mismatches=0)
    require(native["counts"] == replay["counts"] == expected, "entire fixed population and exact counters")
    require(native["population_sha256"] == replay["population_sha256"]
            == "0c677bff7183c9de05798dc3b2fbeef11ecd5abb1ed9acdcfc7050bebbf4a53a", "fixed original population")
    require(native["native_executed"] is True and native["graph_backward"] is True
            and native["actual_torch_executed_this_run"] is False, "native execution and separate actual reference")
    require(replay["native_executed_by_reader"] is False and replay["torch_executed_by_reader"] is False
            and replay["original_evidence_modified"] is False, "pure reader boundary")
    require(negative["native_executed"] is False and negative["torch_executed"] is False
            and negative["comparator_source_changed"] is False
            and negative["original_evidence_unchanged"] is True, "private negative control boundary")
    build = native["build"]
    require(build == native["post_execution_build"] == replay["build"] == negative["build"], "complete build proof before and after every run")
    require(build["functions"] == 2394
            and build["source_sha256"] == "896cacbabece358c5d29f19b4e779f5ec45877cacedd846ca1c3dcbd419f00b3"
            and build["native_sha256"] == "7e9295ced3f48f46d6d7dcb6c18749dbc0b2904c9063403fac5d919aa3329b4c", "actual source and ELF identities")
    require(identity(root / "paired2394-draft-v2/report.json") == build["paired_build_report"], "same paired cold build report")
    require(native["reference"] == replay["reference"] == negative["reference"], "same complete actual reference readback")
    require(native["reference"]["counts"] == dict(backward_error=0, backward_success=8352, error=0, success=2088), "actual Torch success population")
    native_id = {k: reports[names[0]][k] for k in ("bytes", "sha256")}
    require(replay["original_report"] == negative["original_native_report"] == native_id, "unmodified original native report")
    require(identity(root / names[0] / "cases.jsonl.gz") == native["complete_cases"], "whole native observation stream")
    inventory = replay["original_inventory"]
    require(inventory == negative["original_inventory"], "negative and complete reader original inventories agree")
    require(len(inventory) == replay["complete_original_files"] == 113381, "whole original file count")
    require(sum(item["bytes"] for item in inventory.values()) == replay["complete_original_bytes"] == 189763668, "whole original physical byte count")
    require(replay["complete_owner_bytes_read"] == 59881191936, "all logical Owner bytes reconstructed")
    require(native["controls"] == replay["controls"], "all original lifetime and protocol controls replayed")
    totals = {"frames": 58635, "owner_observations": 85664, "rollback_frames": 22993}
    for key, value in totals.items():
        require(native[key] == replay[key] == value, "native and pure " + key)
        require(sum(session[key] for session in native["sessions"]) == value, "independent per-process " + key)
    require(len(native["sessions"]) == 132, "all native process sessions")
    for session in native["sessions"]:
        require(session["exit_code"] == 0 and session["stdout_EOF"] is True
                and session["stderr_EOF"] is True, "every native child terminates completely")
    controls = []
    specifications = [
        ("changed-case-observation", ["cases.jsonl.gz", "report.json"],
         "every original full Owner graph, numerical and identity observation replays exactly"),
        ("changed-report-count", ["report.json"],
         "complete fixed population and report counters before any raw replay"),
    ]
    require(len(negative["controls"]) == len(specifications), "exact two independent controls")
    for control, (name, changed, reason) in zip(negative["controls"], specifications):
        require(control["control"] == name and control["status"] == "PASS_CHANGED_EVIDENCE_REJECTED"
                and control["exit_code"] == 1 and control["expected_reason"] == reason
                and control["stdout_EOF"] is True and control["stderr_EOF"] is True, "expected original reader rejection " + name)
        private = control["private_inventory"]
        require(set(private) == set(inventory), "complete independent private file population " + name)
        changed_actual = sorted(key for key in inventory if private[key] != inventory[key])
        require(changed_actual == control["changed_files"] == changed, "only intended private mutations " + name)
        require(control["unchanged_files"] == len(inventory) - len(changed), "all other private original bytes unchanged " + name)
        controls.append({key: control[key] for key in ("control", "status", "exit_code", "expected_reason", "changed_files", "unchanged_files", "stdout", "stderr", "stdout_EOF", "stderr_EOF")})
    for path, expected_id in replay["reader_sources"].items():
        require(identity(path) == expected_id, "frozen complete pure reader source")
    for rel, expected_id in native["sources"].items():
        require(identity(root / names[0] / "producer" / rel) == expected_id, "original producer source snapshot " + rel)
    proof = build["complete_build_proof"]
    result = {
        "schema": "heptatorch.strided-autograd2394.local-qualification.v1",
        "status": "PASS_NATIVE_ACTUAL2088_COMPLETE_RAW_AND_TWO_NEGATIVE_CONTROLS",
        "producer": identity(__file__),
        "source": {"functions": 2394, "sha256": build["source_sha256"]},
        "native_sha256": build["native_sha256"],
        "population_sha256": native["population_sha256"],
        "counts": expected, **totals,
        "complete_original_files": len(inventory),
        "complete_original_physical_bytes": replay["complete_original_bytes"],
        "complete_owner_logical_bytes_read": replay["complete_owner_bytes_read"],
        "native_processes": len(native["sessions"]),
        "reports": reports, "process_captures": captures,
        "build": {"functions": 2394, "paired_report": build["paired_build_report"],
                  "status": proof["status"], "counts": proof["counts"],
                  "complete_files_rechecked": proof["complete_files_rechecked"],
                  "complete_reports_rechecked": proof["complete_reports_rechecked"],
                  "parent_mode": proof["parent_mode"],
                  "entire_before_after_proofs_equal": True},
        "reference": native["reference"],
        "lifetime_and_protocol_controls": native["controls"],
        "negative_controls": controls,
        "pinned_transitive_owner_transport": replay["pinned_transitive_owner_transport"],
        "qualification": {
            "dtype": "F32", "ranks": [5, 64],
            "direct_contiguous_leaf_to_real_graph_view": True,
            "canonical_contiguous_leaf_population": True,
            "positive_overlap_zero_stride_empty_and_outside_logical_span": True,
            "retained_and_repeated_backward_with_clear": True,
            "full_source_inverse_and_two_cold_builds": True,
            "host_tensor_arithmetic_used_as_native": False,
            "whole_pytorch_contract_qualified": False,
            "parent_2350_regression_transferred": False,
            "resource_and_mutated_version_controls": "separate root-owned gate; excluded here",
            "open": ["chained differentiable views and intermediate retained gradients",
                     "noncanonical contiguous leaf singleton-zero-stride gradient layout",
                     "other dtypes, ranks below 5 and larger admitted populations",
                     "create_graph and arbitrary upstream graph integration",
                     "default historical rebuild route not locally executed in this provided-parent run"],
        },
        "original_native_raw_preserved": True,
        "original_positive_and_negative_source_predicates_unchanged": True,
        "full_pytorch_rewrite_complete": False,
    }
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"status": result["status"], "counts": expected,
                      "output": str(args.output), **identity(args.output)}, sort_keys=True))


if __name__ == "__main__":
    main()
