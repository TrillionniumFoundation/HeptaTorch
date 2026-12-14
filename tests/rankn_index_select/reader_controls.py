#!/usr/bin/env python3
"""Reject semantic damage to real captured responses, without native execution."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("index_reader_under_test", HERE / "replay.py")
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    expected = next(row for row in (json.loads(line) for line in gzip.open(args.reference / "observations.jsonl.gz", "rt"))
                    if row["input"]["id"] == "d0-r01-dense")
    located = None
    for directory in sorted(args.native.glob("session-*")):
        observations = json.loads((directory / "observations.json").read_text())
        labels = [row["label"] for row in observations["frames"]]
        label = expected["input"]["id"] + "-select"
        if label not in labels:
            continue
        records = reader.frames((directory / "transport/responses.frames.bin").read_bytes(), b"HTOWNS01")
        _, located = reader.response(records[labels.index(label)])
        break
    reader.need(located is not None, "actual matrix response selected")
    value, query, read = located
    reader.metadata(query, read, value["value"], expected["result"])
    refusals = []

    def reject(name, operation):
        try:
            operation()
        except (AssertionError, ValueError, struct.error):
            refusals.append(name)
        else:
            raise AssertionError("damaged actual observation accepted: " + name)

    damaged = dict(read, payload=bytes([read["payload"][0] ^ 1]) + read["payload"][1:])
    reject("numerical-byte", lambda: reader.metadata(query, damaged, value["value"], expected["result"]))
    rank = len(expected["result"]["shape"])
    for name, index, replacement in (("dtype", 1, 1), ("numel", 3, 99), ("shape", 14, 99),
                                      ("stride", 14 + rank, 99), ("storage-kind", 6, value["value"]),
                                      ("version-counter", 8, 1)):
        payload = bytearray(query["payload"])
        struct.pack_into("<Q", payload, index * 8, replacement)
        altered = dict(query, payload=bytes(payload))
        reject(name, lambda altered=altered: reader.metadata(altered, read, value["value"], expected["result"]))
    reject("read-handle", lambda: reader.metadata(query, dict(read, value=0), value["value"], expected["result"]))
    reject("read-opcode", lambda: reader.metadata(query, dict(read, opcode=154), value["value"], expected["result"]))
    valid_error = b"HTORSP03" + struct.pack("<3Q", 3, 0, 2)
    reader.response(valid_error)
    reject("partial-error-output", lambda: reader.response(valid_error + b"\x00"))
    report = dict(status="PASS_INDEX_SELECT_READER_SEMANTIC_CONTROLS", rejected=len(refusals), controls=refusals,
                  actual_source_case=expected["input"]["id"], native_executed=False, torch_executed=False,
                  scope="mutated actual response records; complete corpus replay is separate")
    if args.output:
        args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
