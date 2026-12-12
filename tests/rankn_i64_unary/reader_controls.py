#!/usr/bin/env python3
"""Require semantic replay to reject mutations of actual native response records."""
import argparse
import copy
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
    replay = load(HERE / "replay.py", "unary_reader_under_test")
    runner = load(HERE / "run.py", "unary_reference_binding")
    _, rows = runner.read_reference(args.reference)
    oracle = replay.oracle(rows)
    transport = args.native / "batch-000/transport"
    requests = replay.wire.split((transport / "requests.frames.bin").read_bytes(), b"HTOWNR01")
    responses = replay.wire.split((transport / "responses.frames.bin").read_bytes(), b"HTOWNS01")
    first, operation = [replay.wire.request(r) for r in requests[:2]]
    _, initial_records = replay.wire.response(responses[0])
    _, records = replay.wire.response(responses[1])
    source_handle = initial_records[0][1]
    original = replay.Reader(oracle)
    original.success(requests[0], first, initial_records)
    replay.Reader.success(copy.deepcopy(original), requests[1], operation, records)
    mutations = []

    def response_change(name, ordinal, *, opcode=None, value=None, payload=None):
        changed = list(records)
        code, result, data = changed[ordinal]
        changed[ordinal] = (code if opcode is None else opcode, result if value is None else value,
                            data if payload is None else payload)
        mutations.append((name, operation, changed))

    response_change("logical-result-bit", 2, payload=bytes([records[2][2][0] ^ 1])+records[2][2][1:])
    response_change("result-reuses-input-handle", 0, value=source_handle)
    response_change("result-wrong-opcode", 0, opcode=148)
    response_change("unary-unexpected-payload", 0, payload=b"x")
    response_change("logical-read-wrong-handle", 2, value=source_handle)
    q = list(struct.unpack("<14Q", records[1][2]))
    for name, field, changed in (("query-dtype", 1, 1), ("query-count", 3, 2),
                                  ("query-offset", 4, 1), ("query-storage-size", 5, 2),
                                  ("query-version", 8, 1)):
        words = list(q)
        words[field] = changed
        response_change(name, 1, payload=struct.pack("<14Q", *words))
    invalid = [list(c) for c in operation]
    invalid[0][2] = 0
    mutations.append(("request-invalid-action", invalid, records))
    rejected = []
    for name, commands, changed in mutations:
        try:
            copy.deepcopy(original).success(requests[1], commands, changed)
        except (AssertionError, KeyError):
            rejected.append(name)
        else:
            raise AssertionError("semantic reader accepted mutation: " + name)
    report = dict(status="PASS_UNARY_SEMANTIC_READER_CONTROLS", original_record_accepted=True,
                  rejected=len(rejected), mutations=rejected,
                  original_request_sha256=replay.sha(requests[1]), original_response_sha256=replay.sha(responses[1]),
                  reader_sha256=replay.sha((HERE / "replay.py").read_bytes()), runtime_executed_here=False)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
