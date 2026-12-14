#!/usr/bin/env python3
"""Targeted tamper checks for physical identity, process and rollback evidence."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path
import shutil
import struct
import tempfile

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("join_control_negative_reader", HERE / "replay_controls_recovered.py")
c = importlib.util.module_from_spec(spec); spec.loader.exec_module(c)
s, r = c.s, c.r


def edit_json(path, function):
    value = json.loads(path.read_text()); function(value)
    path.write_text(json.dumps(value))


def edit_response(path, session, index, function, new_status=None):
    target = path / session / "transport/responses.frames.bin"
    raw = target.read_bytes(); frames = s.frame_parts(raw, b"HTOWNS01")
    frame = bytearray(frames[index]); function(frame); frames[index] = bytes(frame)
    target.write_bytes(b"".join(struct.pack("<8sQ", b"HTOWNS01", len(x)) + x for x in frames))
    def update(obj):
        row = obj["frames"][index]; row["response_sha256"] = s.sha(frame)
        if new_status is not None:row.update(expected_status=new_status, observed_status=new_status)
    edit_json(path / session / "observations.json", update)


def wrong_storage(path):
    archive = r.Archive(path / "controls")
    label = "lifetime-d0-r05-a1-dense"
    first = archive.frames[label + "-same-frame"]
    memory = archive.memory(label + "-all-live", archive.frames[label + "-alias"]["number"])
    input_storage = memory.tensor(first["values"][0]["value"])["storage"]
    # Four empty-payload result records precede the output query record.
    edit_response(path, "controls", first["number"] - 1,
                  lambda frame: struct.pack_into("<Q", frame, 32 + 4 * 32 + 32 + 6 * 8, input_storage))


def wrong_pid(path):
    def update(obj):obj["rows"][0]["pid"] += 1
    edit_json(path / "controls/transport/transport.json", update)


def wrong_status(path):
    edit_response(path, "resources", 2, lambda frame: struct.pack_into("<Q", frame, 24, 7), 7)


def wrong_owner(path):
    target = path / "controls/observations.json"; obj = json.loads(target.read_text())
    entry = next(x for x in obj["owners"] if x["label"].endswith("-survive-after"))
    raw = bytearray(gzip.decompress((path / "controls" / entry["file"]).read_bytes())); raw[-1] ^= 1
    digest = s.sha(raw); entry.update(sha256=digest, file="owners/" + digest + ".bin.gz")
    (path / "controls" / entry["file"]).write_bytes(gzip.compress(raw, mtime=0))
    target.write_text(json.dumps(obj))


def wrong_limit(path):
    target = path / "resources/child-limits.txt"
    target.write_text(target.read_text().replace(str(24 << 20), str(28 << 20)))


def wrong_summary(path):
    edit_json(path / "report.json", lambda obj: obj.update(actual_allocation_failures=11))


def inventory(path):
    return {str(p.relative_to(path)): s.sha(p.read_bytes()) for p in path.rglob("*") if p.is_file()}


def main():
    parser = argparse.ArgumentParser()
    for name in ("native", "reference", "output"):parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    original = inventory(args.native); positive = c.verify(args.native, args.reference)
    results = []
    checks = (
        ("query_storage_rebound_to_valid_input_storage", wrong_storage, "public metadata names actual physical"),
        ("individual_transport_frame_pid_changed", wrong_pid, "each actual frame belongs to same live child"),
        ("raw_OOM_status_changed_and_rehashed", wrong_status, "literal complete transaction and independently specified outcome"),
        ("readonly_Owner_byte_changed_and_rehashed", wrong_owner, "whole same-transaction Owner byte equality"),
        ("observed_address_limit_changed", wrong_limit, "actual child soft/hard24 MiB address-space limit"),
        ("reported_OOM_count_changed", wrong_summary, "all dtype/action lifetime and resource pairs present"),
    )
    with tempfile.TemporaryDirectory(prefix="join-reader-negative-", dir=args.output.parent) as temp:
        for name, mutate, expected in checks:
            destination = Path(temp) / name; shutil.copytree(args.native, destination); mutate(destination)
            try:c.verify(destination, args.reference)
            except AssertionError as error:
                s.need(expected in str(error), "specific expected rejection")
                results.append(dict(case=name, status="REJECTED", reason=str(error)))
            else:raise AssertionError("tampered archive was accepted: " + name)
    s.need(inventory(args.native) == original, "all original native evidence unchanged")
    report = dict(status="PASS_RECOVERED_JOIN_READER_REJECTION_CHECKS", positive=positive, negative_cases=results,
                  original_native_evidence_unchanged=True, native_executed=False, full_pytorch_rewrite_complete=False)
    with args.output.open("x") as stream:stream.write(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":main()
