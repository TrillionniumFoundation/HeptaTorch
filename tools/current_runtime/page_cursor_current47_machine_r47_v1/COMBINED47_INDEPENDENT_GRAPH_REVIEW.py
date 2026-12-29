"""Recompute every node, edge and per-function longest path from the actual complete proof.

The original REVIEW_PROOF.py graph algorithm is unchanged byte-for-byte.
Only pinned inputs, H execution binding and durable output handling are adapted.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import resource
import signal
import stat
import sys
import time
import zlib


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def unique(rows):
    result = {}
    for key, value in rows:
        assert key not in result, "duplicate JSON key"
        result[key] = value
    return result


def parse(raw):
    return json.loads(raw, object_pairs_hook=unique)


WATCH = {}


def read(row):
    path = Path(row["path"])
    assert path.is_absolute() and not any(p.is_symlink() for p in (path, *path.parents))
    with path.open("rb") as stream:
        before = os.fstat(stream.fileno())
        assert stat.S_ISREG(before.st_mode) and before.st_nlink == 1
        raw = stream.read()
        after = os.fstat(stream.fileno())
    current = path.lstat()
    assert all(getattr(before, key) == getattr(after, key) == getattr(current, key)
               for key in ("st_dev", "st_ino", "st_size", "st_mtime_ns", "st_ctime_ns"))
    assert identity(raw) == {key: row[key] for key in ("bytes", "sha256")}
    assert str(path) not in WATCH or WATCH[str(path)] == row
    WATCH[str(path)] = dict(row)
    return raw


def encode(value):
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode()


def put(root, name, raw):
    path = root / name
    with path.open("xb") as stream:
        stream.write(raw)
        stream.flush()
        os.fsync(stream.fileno())
    assert path.read_bytes() == raw
    return {"path": str(path), **identity(raw)}


def audit(event, arguments):
    if event == "subprocess.Popen" or event in ("os.system", "os.fork", "os.forkpty") or event.startswith(("socket.connect", "os.exec", "os.spawn")):
        raise AssertionError("independent graph review cannot execute another process or network operation")


def verify_adapter(q, actual):
    original = read(q["original_controller"])
    assert identity(original) == {"bytes": 6168, "sha256": "99bc2d11373065c764126b12a6d9c91f53f113cf8b66c09c435cb6a391408244"}
    change = parse(read(q["adaptation"]))
    assert change["schema"] == "r47.independent-complete-graph-review-adaptation.v1"
    assert change["before"] == identity(original) and change["after"] == identity(actual)
    rewritten = original
    for item in change["replacements"]:
        before, after = item["before_utf8"].encode(), item["after_utf8"].encode()
        assert rewritten.count(before) == 1
        rewritten = rewritten.replace(before, after, 1)
    assert rewritten == actual
    for item in reversed(change["replacements"]):
        before, after = item["before_utf8"].encode(), item["after_utf8"].encode()
        assert rewritten.count(after) == 1
        rewritten = rewritten.replace(after, before, 1)
    assert rewritten == original
    marker, length = change["core"]["start_utf8"].encode(), change["core"]["bytes"]
    blocks = []
    for raw in (original, actual):
        assert raw.count(marker) == 1
        start = raw.index(marker)
        blocks.append(raw[start:start + length])
    assert blocks[0] == blocks[1]
    assert identity(blocks[0]) == {"bytes": 3076, "sha256": "372230cf7f06e561642849dbfb4927b64cfe4407d05720249ebcf19b9804177d"}
    return {"status": "PASS_EXACT_ORIGINAL_INDEPENDENT_GRAPH_ALGORITHM",
            "original": identity(original), "adapted": identity(actual),
            "core": identity(blocks[0]), "whole_forward_and_inverse_equal": True}


def verify_machine_execution(q, report, handoff):
    execution = q["machine_execution"]
    launch = parse(read(execution["launch"]))
    started = parse(read(execution["start"]))
    terminal = parse(read(execution["status"]))
    streams = parse(read(execution["streams"]))
    request_raw = read(q["machine_request"])
    request = parse(request_raw)
    reader = read(q["machine_controller"])
    assert launch["host"] == "ai395" and launch["executable"] == "/usr/bin/python3"
    assert launch["args"] == ["-I", "-S", "-B", "-c", reader.decode()]
    assert launch["stdin"].encode() == request_raw
    assert launch["cwd"] == request["execution"]["cwd"] and launch["env"] == {}
    assert launch["timeout_seconds"] == 600 and launch["memory_max_bytes"] == 4294967296
    job = started["job"]
    assert started["reused"] is False and started["audit_recorded"] is True and started["local_record_pending"] is False
    for key in ("host", "executable", "args", "cwd", "idempotency_key"):
        assert job[key] == launch[key]
    assert job["env_keys"] == [] and job["launch_error"] is None and job["launch_state"] == "launched"
    assert started["launch"]["backend"] == "systemd" and started["launch"]["ok"] is True
    assert job["unit"] == started["launch"]["unit"] == "hepta-runtime-job-" + job["id"]
    assert terminal["job_id"] == streams["job_id"] == job["id"] == q["machine_job_id"]
    assert terminal["state"] == "succeeded" and type(terminal["exit_code"]) is int and terminal["exit_code"] == 0
    assert terminal["timed_out"] is False and terminal["cancelled"] is False and terminal["automatic_retry"] is False
    assert terminal["audit_recorded"] is True and streams["audit_recorded"] is True
    assert terminal["output_complete"] is True and terminal["output_durable"] is True and terminal["terminal_publication_confirmed"] is True
    assert 0 <= terminal["at_unix_ms"] - job["created_unix_ms"] <= 600000
    raw_streams = {}
    for name in ("stdout", "stderr"):
        stream = streams[name]
        raw = bytes.fromhex(stream["bytes_hex"])
        assert raw.decode() == stream["text"] and stream["eof"] is True
        assert stream["offset"] == 0 and stream["next_offset"] == stream["size"] == len(raw)
        assert terminal["log_synced"][name] is True and terminal["log_truncated"][name] is False
        assert terminal["log_errors"][name] is None
        assert terminal["log_bytes"][name]["seen"] == terminal["log_bytes"][name]["stored"] == len(raw)
        raw_streams[name] = raw
    assert raw_streams["stderr"] == b""
    lines = [parse(line) for line in raw_streams["stdout"].splitlines()]
    assert lines == [{"status": report["status"], "report": q["report"],
                      "handoff": q["handoff"], "units_decoded": 64,
                      "stack": report["stack"], "error": None}]
    assert request["native"] == q["native"] == report["native"]
    assert request["source_index"] == q["source_index"] == report["source_index"]
    assert request["readback_controller"] == q["machine_controller"]
    assert report["observed_execution"]["address_space_limit_bytes"] == [4294967296, 4294967296]
    assert report["observed_execution"]["cwd"] == request["execution"]["cwd"]
    assert report["observed_execution"]["environment"] == request["execution"]["environment"] == {"LC_ALL": "C", "PATH": ""}
    assert report["all_inputs_unchanged"] is True and report["all14_limits_unchanged"] is True
    assert report["full_SOURCE_admission"] is None and report["numerical_qualification"] is None
    return {"job_id": job["id"], "exit_code": 0, "timed_out": False,
            "complete_stdout": identity(raw_streams["stdout"]),
            "complete_stderr": identity(raw_streams["stderr"]),
            "request": q["machine_request"], "controller": q["machine_controller"],
            "entire_actual_H_launch_and_terminal_checked": True}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--request", type=Path, required=True)
    args = parser.parse_args()
    assert sys.flags.isolated and sys.flags.no_site and sys.flags.dont_write_bytecode and not sys.flags.optimize
    resource.setrlimit(resource.RLIMIT_AS, (4294967296, 4294967296))
    resource.setrlimit(resource.RLIMIT_CPU, (600, 600))
    signal.alarm(600)
    sys.addaudithook(audit)
    started = time.monotonic()
    request_raw = args.request.read_bytes()
    q = parse(request_raw)
    assert q["schema"] == "r47.actual-complete-machine-independent-graph-review-request.v1" and q["ready"] is True
    actual = read(q["controller"])
    assert actual == Path(__file__).read_bytes()
    adaptation = verify_adapter(q, actual)
    report_raw = read(q["report"])
    report = parse(report_raw)
    handoff = parse(read(q["handoff"]))
    assert handoff["report"] == q["report"]
    assert report["schema"] == "r47.combined47.h-original65-all64-diagnostic-machine-readback.v1"
    assert report["status"] == handoff["status"] == "PASS_ALL64_DIAGNOSTIC_MACHINE_READBACK_ONLY"
    assert report["native"] == handoff["native"] == q["native"]
    assert report["source_index"] == handoff["source_index"] == q["source_index"]
    for key in ("all110_files_fully_read", "all65_products_fully_read", "all64_call_matrices_recomputed",
                "all64_machine_frames_decoded", "whole_stack_longest_path_recomputed",
                "all14_limits_unchanged", "original65_process_records_fully_verified", "all_inputs_unchanged"):
        assert report[key] is True
    assert report["units_decoded"] == 64 and report["elapsed_seconds"] <= 600
    assert report["complete_machine_proof"] == handoff["complete_machine_proof"] == q["proof"]
    packed = read(q["proof"]["compressed"])
    decoder = zlib.decompressobj()
    raw = decoder.decompress(packed) + decoder.flush()
    assert decoder.eof and not decoder.unused_data and not decoder.unconsumed_tail
    assert identity(raw) == q["proof"]["decoded"]
    proof = parse(raw)
    assert proof["schema"] == "r47.combined47.h-original65-complete64-decoded-machine-stack.v1"
    assert proof["native"] == q["native"] and proof["source_index"] == q["source_index"]
    assert proof["original_build"] == report["original65"] == q["build"]
    build = parse(read(q["build"]))
    assert build["processes"] == proof["original_processes"]
    assert build["native_bytes"] == q["native"]["bytes"] and build["native_sha256"] == q["native"]["sha256"]
    assert proof["original_limits"] == report["original_limits"] == build["limits"]
    assert len(build["limits"]) == 14 and build["status"] == "PASS_NATIVE_BUILD_ONLY"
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
    execution = verify_machine_execution(q, report, handoff)
    limits = proof["original_limits"]
    assert budget["maximum_path_bytes"] <= limits["stack_path_bytes"]
    assert budget["required_stack_bytes"] <= limits["stack_bytes"]
    graph = {"schema": "r47.independently-recomputed-complete-machine-graph.v1",
             "native": q["native"], "source_index": q["source_index"], "input_proof": q["proof"],
             "nodes": {f"{obj}:{ordinal}": {
                 "weight_bytes": weights[(obj, ordinal)],
                 "targets": [f"{target[0]}:{target[1]}" for target in sorted(targets[(obj, ordinal)])],
                 "longest_path_bytes": values[(obj, ordinal)]}
                 for obj, ordinal in sorted(weights)},
             "all_per_function_path_bytes": all_paths, "dependency_rounds": rounds}
    graph_raw = encode(graph)
    graph_packed = zlib.compress(graph_raw, 9)
    assert zlib.decompress(graph_packed) == graph_raw
    for row in list(WATCH.values()):
        read(row)
    output = Path(q["output"])
    assert output.is_absolute() and not any(p.is_symlink() for p in (output, *output.parents))
    output.mkdir(parents=True, exist_ok=False)
    put(output, "REQUEST.json", request_raw)
    graph_pin = {"compressed": put(output, "COMPLETE_RECOMPUTED_GRAPH.json.zlib", graph_packed),
                 "decoded": identity(graph_raw)}
    result = {"schema": "r47.actual-complete-machine-independent-graph-review.v1",
              "status": "PASS_LOCAL_COMPLETE_DECODED_GRAPH_RECOMPUTATION",
              "native": q["native"], "source_index": q["source_index"],
              "input_report": q["report"], "input_proof": q["proof"], "decoded": identity(raw),
              "units": 64, "original_processes": 65, "counts": counts,
              "graph_nodes": len(values), "graph_edges": sum(map(len, targets.values())),
              "dependency_rounds": rounds, "all_per_function_paths_equal": True,
              "all65_record_bytes_checked": True, "all_stack_paths_recomputed": True,
              "maximum_path_bytes": budget["maximum_path_bytes"],
              "required_stack_bytes": budget["required_stack_bytes"],
              "sum_all_frames_bytes": budget["sum_all_frames_bytes"],
              "independently_recomputed_graph": graph_pin,
              "execution_receipt_and_full_logs_verified": True, "actual_machine_execution": execution,
              "raw_objects_redecoded_locally": False, "compiler_executed": False,
              "linker_executed": False, "native_executed": False, "torch_executed": False,
              "stack_inspector_executed": False, "all_inputs_unchanged": True,
              "controller_adaptation": adaptation, "controller": q["controller"],
              "request": {"path": str(args.request), **identity(request_raw)},
              "elapsed_seconds": time.monotonic() - started,
              "full_SOURCE_admission": None, "numerical_qualification": None,
              "full3043_qualification": False}
    final = put(output, "REPORT.json", encode(result))
    print(json.dumps({"status": result["status"], "report": final,
                      "graph": graph_pin, "graph_nodes": len(values),
                      "maximum_path_bytes": budget["maximum_path_bytes"]}, sort_keys=True))


if __name__ == "__main__":
    main()
