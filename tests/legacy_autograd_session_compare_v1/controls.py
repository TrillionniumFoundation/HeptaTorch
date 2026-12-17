#!/usr/bin/env python3
"""Reject mutations of actual recovered comparison frames without executing HIA."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    replay = load(HERE / "replay.py", "comparison_independent_replay")
    rows, _ = replay.reference_rows(args.reference)
    oracle = replay.default_oracle(rows)
    native = json.loads((args.native / "report.json").read_text())
    observed = []

    def refused(name, state, request, commands, records):
        try:
            copy.deepcopy(state).success(request, commands, records)
        except AssertionError as exc:
            observed.append(dict(name=name, rejected=True, reason=str(exc)))
        else:
            raise AssertionError((name, "mutated actual native frame was accepted"))

    for run in native["runs"]:
        if not run["name"].startswith("batch-"):
            continue
        root = args.native / run["name"] / "transport"
        requests = replay.wire.split((root / "requests.frames.bin").read_bytes(), b"HTOWNR01")
        responses = replay.wire.split((root / "responses.frames.bin").read_bytes(), b"HTOWNS01")
        state = replay.Reader(oracle)
        for request, response in zip(requests, responses):
            commands = replay.wire.request(request)
            status, records = replay.wire.response(response)
            if status:
                continue
            outputs = [i for i,c in enumerate(commands) if c[0] == 153]
            queries = [i for i,c in enumerate(commands) if c[0] == 147 and c[2] == 2 and len(records[i][2]) > 112]
            reads = [i for i,c in enumerate(commands) if c[0] == 147 and c[2] == 3 and records[i][2]]
            if outputs and queries and reads:
                before = copy.deepcopy(state)
                before.success(request, commands, records)
                observed.append(dict(name="original_actual_frame", accepted=True))
                i = reads[0]
                changed = list(records)
                code, token, data = changed[i]
                changed[i] = code, token, bytes([data[0] ^ 1]) + data[1:]
                refused("Bool_value_bit", state, request, commands, changed)
                i = queries[0]
                for name, offset, value in [("output_dtype", 8, 2), ("output_stride", len(records[i][2])-8, 999)]:
                    changed = list(records)
                    code, token, data = changed[i]
                    data = bytearray(data)
                    struct.pack_into("<Q", data, offset, value)
                    changed[i] = code, token, bytes(data)
                    refused(name, state, request, commands, changed)
                first, second = outputs[:2]
                changed = list(records)
                changed[first] = (153, commands[first][3], b"")
                refused("output_aliases_input", state, request, commands, changed)
                changed = list(records)
                changed[second] = (153, records[first][1], b"")
                refused("outputs_alias_each_other", state, request, commands, changed)
                changed = list(records)
                changed[first] = (150, records[first][1], b"")
                refused("wrong_response_opcode", state, request, commands, changed)
                changed_commands = list(commands)
                command = list(changed_commands[first]); command[2] = 7
                changed_commands[first] = tuple(command)
                refused("unknown_comparison_action", state, request, changed_commands, records)
                changed_commands = list(commands)
                command = list(changed_commands[first]); command[5] = 1
                changed_commands[first] = tuple(command)
                refused("nonzero_reserved_word", state, request, changed_commands, records)
                replay.need(len(observed) == 9, "one positive and eight distinct actual-frame refusals")
                report = dict(schema="heptatorch.rankn-int32-compare.replay-controls.v1",
                    status="PASS_ACTUAL_FRAME_REPLAY_CONTROLS", original_frame_sha256=replay.sha(response),
                    native_report_sha256=replay.sha((args.native / "report.json").read_bytes()),
                    replay_sha256=replay.sha((HERE / "replay.py").read_bytes()),
                    controls=observed, runtime_executed_here=False, recovered_previous_execution=True)
                args.output.write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
                print(json.dumps(report, sort_keys=True))
                return
            state.success(request, commands, records)
    raise AssertionError("no original nonempty rank-N comparison frame found")


if __name__ == "__main__":
    main()
