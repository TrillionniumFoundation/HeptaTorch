"""Independently recompute every path from an archived complete decoded graph."""
import argparse
import hashlib
import json
from pathlib import Path
import zlib


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("validation", type=Path)
    args = parser.parse_args()
    root = args.validation
    report_raw = (root / "actual-v1/REPORT.json").read_bytes()
    report = json.loads(report_raw)
    handoff = json.loads((root / "actual-v1/HANDOFF.json").read_bytes())
    assert identity(report_raw) == {key: handoff["report"][key] for key in ("bytes", "sha256")}
    packed = (root / "actual-v1/COMPLETE64_MACHINE_STACK_PROOF.json.zlib").read_bytes()
    raw = zlib.decompress(packed)
    assert identity(packed) == {key: handoff["complete_machine_proof"]["compressed"][key] for key in ("bytes", "sha256")}
    assert identity(raw) == handoff["complete_machine_proof"]["decoded"]
    proof = json.loads(raw)
    assert len(proof["units"]) == 64 and len(proof["original_processes"]) == 65
    assert all(type(row["exit_code"]) is int and row["exit_code"] == 0 and row["started"] is True
               and row["stdout_EOF"] is True and row["stderr_EOF"] is True
               and not row.get("timed_out", False) for row in proof["original_processes"])
    counts = {key: sum(unit["counts"][key] for unit in proof["units"])
              for key in ("functions", "blocks", "instructions")}
    assert counts == report["whole_machine_counts"]
    assert sum(unit["imported_call_occurrences"] for unit in proof["units"]) == report["imported_call_occurrences"]
    exports = {}
    for obj, unit in enumerate(proof["units"]):
        decoded = unit["decoded"]
        assert decoded["source_sha256"] == unit["original_source"]["sha256"] == unit["cold_source"]["sha256"]
        assert decoded["object_sha256"] == unit["object"]["sha256"]
        assert decoded["function_count"] == len(decoded["records"])
        assert sum(not row["imported"] for row in decoded["records"]) == unit["counts"]["functions"]
        for name, ordinal in decoded["exports"].items():
            assert name not in exports
            assert decoded["records"][ordinal]["name"] == name and not decoded["records"][ordinal]["imported"]
            exports[name] = (obj, ordinal)
    weights, targets = {}, {}
    for obj, unit in enumerate(proof["units"]):
        records = unit["decoded"]["records"]
        for ordinal, row in enumerate(records):
            key = obj, ordinal
            assert row["ordinal"] == ordinal and type(row["imported"]) is bool
            if row["imported"]:
                assert row["decoded_frame"] == 0 and row["name"] in exports
                weights[key] = 0
                targets[key] = {exports[row["name"]]}
            else:
                assert type(row["decoded_frame"]) is int and row["decoded_frame"] > 0
                assert all(type(target) is int and 0 <= target < len(records) for target in row["calls_from_source"])
                weights[key] = row["decoded_frame"] + 16
                targets[key] = {(obj, target) for target in row["calls_from_source"]}
    remaining, values, rounds = set(targets), {}, 0
    while remaining:
        ready = {key for key in remaining if targets[key] <= values.keys()}
        assert ready, "unresolved or cyclic complete graph"
        for key in ready:
            values[key] = weights[key] + max((values[target] for target in targets[key]), default=0)
        remaining -= ready
        rounds += 1
    all_paths = {f"{obj}:{ordinal}": value for (obj, ordinal), value in values.items()}
    budget = proof["complete_stack"]
    assert all_paths == budget["per_function_path_bytes"]
    assert max(values.values()) == budget["maximum_path_bytes"]
    assert sum(weights.values()) == budget["sum_all_frames_bytes"]
    assert budget["required_stack_bytes"] == budget["maximum_path_bytes"] + 4096
    assert {key: value for key, value in budget.items() if key != "per_function_path_bytes"} == report["stack"]
    execution = json.loads((root / "execution-v1/RECEIPT.json").read_bytes())
    assert execution["status"] == "PASS_READONLY_MACHINE_EXECUTION_POSIX_AS"
    assert execution["exit_code"] == 0 and execution["timed_out"] is False
    assert execution["elapsed_seconds"] <= 600 and execution["all_controller_inputs_unchanged"] is True
    reader = (root / "actual-v1/CONTROLLER.py").read_bytes()
    assert identity(reader) == execution["reader"]
    assert execution["command"] == ["/usr/bin/python3", "-I", "-S", "-B", "-c", reader.decode()]
    for stream in ("stdout", "stderr"):
        assert identity((root / "execution-v1" / (stream + ".bin")).read_bytes()) == execution[stream]
    assert identity((root / "actual-v1/REQUEST.raw.json").read_bytes()) == execution["request"]
    assert (root / "execution-v1/stdin.bin").read_bytes() == (root / "actual-v1/REQUEST.raw.json").read_bytes()
    assert report["observed_execution"] == execution["observed_execution"]
    assert report["observed_execution"]["address_space_limit_bytes"] == [4294967296, 4294967296]
    assert report["status"] == "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY" and report["all_inputs_unchanged"] is True
    assert report["full_SOURCE_admission"] is None and report["numerical_qualification"] is None
    result = {"status": "PASS_LOCAL_COMPLETE_DECODED_GRAPH_RECOMPUTATION",
              "decoded": identity(raw), "units": 64, "original_processes": 65, "counts": counts,
              "graph_nodes": len(values), "dependency_rounds": rounds,
              "all_per_function_paths_equal": True,
              "maximum_path_bytes": budget["maximum_path_bytes"], "required_stack_bytes": budget["required_stack_bytes"],
              "sum_all_frames_bytes": budget["sum_all_frames_bytes"],
              "execution_receipt_and_full_logs_verified": True,
              "raw_objects_redecoded_locally": False,
              "full_SOURCE_admission": None, "numerical_qualification": None}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
