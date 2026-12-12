#!/usr/bin/env python3
"""Independently read complete actual allocation-failure and recovery streams."""
import argparse
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("dim_resource_independent_reader", HERE / "replay.py")
    replay = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(replay)
    need, sha = replay.need, replay.sha
    report = json.loads((args.native / "report.json").read_text())
    need(report["status"] == "PASS_RANKN_I64_DIM_REDUCE_ACTUAL_OOM_RECOVERY"
         and report["native_executed"] and report["native_process_exit_code"] == 0
         and report["address_limit_bytes"] == 56 << 20, "actual complete bounded native process")
    root = args.native / "native"
    observations = json.loads((root / "observations.json").read_text())
    transport = json.loads((root / "transport/transport.json").read_text())
    requests = replay.split((root / "transport/requests.frames.bin").read_bytes(), b"HTOWNR01")
    responses = replay.split((root / "transport/responses.frames.bin").read_bytes(), b"HTOWNS01")
    need(len(requests) == len(responses) == len(observations["frames"]) == report["frames"] == transport["frames"],
         "complete resource framing")
    need(transport["exit_code"] == 0 and transport["responses_before_stdin_eof"]
         and transport["executable_sha256"] == report["identity"]["build"]["native_sha256"], "actual candidate image and terminal result")
    for rank in (3, 64):
        limits = (root / f"rank-{rank}-child-limits.txt").read_text()
        line = next(line for line in limits.splitlines() if line.startswith("Max address space"))
        need(line.split()[-3:-1] == [str(56 << 20)] * 2, "recorded actual child soft and hard RLIMIT_AS")
    owner_rows = {row["label"]: row for row in observations["owners"]}

    def owner(label):
        row = owner_rows[label]
        raw = gzip.decompress((root / row["file"]).read_bytes())
        need(len(raw) == row["length"] and sha(raw) == row["sha256"], "complete original committed Owner")
        return row, raw

    for label in owner_rows:
        owner(label)
    reader = replay.Reader()
    failures, rollback_bytes = [], 0
    for index, (raw, result, row) in enumerate(zip(requests, responses, observations["frames"])):
        need(index + 1 == row["frame"] and sha(raw) == row["request_sha256"]
             and sha(result) == row["response_sha256"], "original exact resource frame")
        commands = replay.request(raw)
        status, records = replay.response(result)
        need(status == row["observed_status"] == row["expected_status"]
             and len(commands) == row["commands"], "actual resource frame result")
        if status:
            need(status == 3 and len(commands) == 1 and not records, "actual allocation error publishes no result")
            command = commands[0]
            need(command[:3] in [(151, 1, a) for a in (1, 2, 3, 4)]
                 and command[4] == 0 and command[5] in (0, 1) and not any(command[6:]), "valid dimension reduction resource request")
            desc = reader.live[command[3]]
            need(desc["dtype"] == 2 and desc["shape"][0] == 1
                 and len(desc["shape"]) in (3, 64) and desc["strides"] == [0] * len(desc["shape"])
                 and desc["physical"] == (1).to_bytes(8, "little"), "tiny valid broadcast input storage")
            output_shape = list(desc["shape"])
            if command[5]:
                output_shape[0] = 1
            else:
                del output_shape[0]
            required = math.prod(output_shape) * 8
            need(required == 134217728 and required > report["address_limit_bytes"], "output allocation alone exceeds observed process limit")
            before, before_raw = owner(row["label"] + "-before")
            after, after_raw = owner(row["label"] + "-after")
            need(before_raw == after_raw and before["pointer"] == after["pointer"]
                 and before["length"] == after["length"] == row["owner_length"], "actual resource failure rolls back complete Owner")
            rollback_bytes += before["length"]
            failures.append((len(desc["shape"]), command[2], command[5]))
        else:
            reader.success(raw, commands, records)
    need(not reader.live and failures == [(rank, action, keep) for rank in (3, 64)
         for action in (1, 2, 3, 4) for keep in (0, 1)], "all actual failures followed by complete numeric recovery and cleanup")
    need(len(failures) == report["actual_allocation_refusals"] == 16
         and rollback_bytes == report["rollback_bytes"], "resource refusal and byte totals")
    result = dict(status="PASS_INDEPENDENT_RANKN_DIM_RESOURCE_REPLAY", frames=len(requests),
                  actual_allocation_refusals=len(failures), successful_recovery_reductions=reader.reductions,
                  rollback_bytes=rollback_bytes, native_report_sha256=sha((args.native / "report.json").read_bytes()),
                  replay_source_sha256=sha(Path(__file__).read_bytes()),
                  dimension_reader_sha256=sha((HERE / "replay.py").read_bytes()),
                  runtime_executed_here=False, original_native_execution_verified=True)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
