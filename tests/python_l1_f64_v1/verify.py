#!/usr/bin/env python3
"""Verify archived L1 comparisons and complete native wire records without execution."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path, PurePosixPath
import struct
import sys
import tarfile
sys.path.insert(0, str(Path(__file__).resolve().parent))
from run import differences, ORACLE_COMMIT, ORACLE_VERSION


def require(ok, message):
    if not ok:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def file_pin(path):
    digest, size = hashlib.sha256(), 0
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1 << 20), b""):
            size += len(block)
            digest.update(block)
    return {"bytes": size, "sha256": digest.hexdigest()}


def frames(raw, magic):
    offset = 0
    while offset < len(raw):
        require(offset + 16 <= len(raw), "truncated frame header")
        marker, size = struct.unpack_from("<8sQ", raw, offset)
        end = offset + 16 + size
        require(marker == magic and 32 <= size <= 1 << 20 and end <= len(raw),
                "invalid frame envelope or extent")
        yield raw[offset:end]
        offset = end


def pair(request, response, event):
    require(pin(request) == event["request"] and pin(response) == event["response"],
            "frame digest mismatch")
    incoming, outgoing = request[16:], response[16:]
    magic, count, size, reserved = struct.unpack_from("<8s3Q", incoming)
    profiles = {b"HTORCH03": 0, b"HTOPT066": 1, b"HTINSP01": 1, b"HTSTOR01": 1}
    require(magic in profiles and size == len(incoming) and reserved == profiles[magic]
            and 32 + 64 * count <= size, "invalid application request")
    expected = [struct.unpack_from("<Q", incoming, 32 + 64 * i)[0] for i in range(count)]
    magic, version, completed, status = struct.unpack_from("<8s3Q", outgoing)
    require(magic == b"HTORSP03" and version == 3 and status == event["status"],
            "invalid response header")
    if status:
        require(completed == 0 and len(outgoing) == 32, "invalid atomic refusal")
        return
    require(completed == count, "response command count changed")
    actual, offset = [], 32
    for _ in range(completed):
        require(offset + 32 <= len(outgoing), "truncated response record")
        opcode, error, value, size = struct.unpack_from("<4Q", outgoing, offset)
        require(error == 0, "failed record in successful frame")
        actual.append(opcode)
        offset += 32 + size
        require(offset <= len(outgoing), "truncated response payload")
    require(offset == len(outgoing) and actual == expected, "response order or extent changed")


def trace(files, image):
    require(set(files) == {"requests.frames.bin", "responses.frames.bin", "frames.jsonl",
                          "stderr.bin", "stdout-after-responses.bin", "transport.json"},
            "incomplete or additional trace files")
    record = json.loads(files["transport.json"])
    require(record["process_stopped"] and record["clean_eof"] and record["exit_code"] == 0
            and record["error"] is None and not record["cleanup_errors"]
            and not record["automatic_request_retry"], "unclean or retried native session")
    require(record["binary_before"] == record["binary_after"]
            and record["binary_before"]["sha256"] == image, "native image changed")
    streams = [(name, name) for name in
               ("requests.frames.bin", "responses.frames.bin", "frames.jsonl")]
    streams += [("stderr.bin", "stderr"), ("stdout-after-responses.bin", "stdout_after_responses")]
    for name, key in streams:
        require(pin(files[name]) == record[key], "trace stream digest mismatch")
    require(not files["stderr.bin"] and not files["stdout-after-responses.bin"],
            "unexpected output outside native frames")
    requests = list(frames(files["requests.frames.bin"], b"HTOWNR01"))
    responses = list(frames(files["responses.frames.bin"], b"HTOWNS01"))
    events = [json.loads(row) for row in files["frames.jsonl"].splitlines()]
    require(len(requests) == len(responses) == len(events) == record["attempted_frames"]
            == record["completed_frames"], "incomplete native traffic")
    statuses = Counter()
    for index, (request, response, event) in enumerate(zip(requests, responses, events), 1):
        require(event["frame"] == index and "transport_error" not in event, "invalid event sequence")
        pair(request, response, event)
        statuses[str(event["status"])] += 1
    return {"sessions": 1, "frames": len(events), "status_counts": dict(statuses)}


def comparison(plan, records):
    reference_raw, native_raw = records[plan["reference"]], records[plan["native"]]
    reference, native = json.loads(reference_raw), json.loads(native_raw)
    matrix_raw = records[plan["manifest"]]
    matrix, digest = json.loads(matrix_raw), hashlib.sha256(matrix_raw).hexdigest()
    require(reference["backend"] == "torch" and native["backend"] == "native", "backends changed")
    require(reference["torch_version"] == ORACLE_VERSION
            and reference["torch_git_version"] == ORACLE_COMMIT, "oracle identity changed")
    require(reference["case_sha256"] == native["case_sha256"] == digest, "matrix identity changed")
    ids = [row["id"] for row in matrix["cases"]]
    require(ids == [row["id"] for row in reference["results"]]
            == [row["id"] for row in native["results"]], "case inventory or ordering changed")
    rows = []
    for expected, actual in zip(reference["results"], native["results"]):
        diff = differences(expected, actual, expected["dtype"])
        rows.append({"id": expected["id"], "passed": not diff, "differences": diff})
    report = {"schema": "heptatorch.l1-f64.comparison.v1", "case_sha256": digest,
              "cases": len(rows), "passed": sum(row["passed"] for row in rows),
              "reference": pin(reference_raw), "native": pin(native_raw),
              "policy": matrix["comparison_policy"], "rows": rows}
    require(report == json.loads(records[plan["report"]]), "saved comparison changed")
    require((report["cases"], report["passed"]) == (plan["cases"], plan["passed"]),
            "qualification or historical failure count changed")
    require(native["native_image"]["sha256"] == plan["native_sha256"], "capture image changed")
    return {key: report[key] for key in ("cases", "passed", "case_sha256")}


def verify(root):
    receipt = json.loads((root / "evidence/receipt.json").read_bytes())
    path = root / "evidence" / receipt["archive"]["file"]
    require(file_pin(path) == {key: receipt["archive"][key] for key in ("bytes", "sha256")},
            "archive identity changed")
    for name, expected in receipt["test_source"].items():
        require(file_pin(root / name) == expected, "frozen test source changed: " + name)
    needed = {plan[key] for plan in receipt["comparisons"]
              for key in ("reference", "native", "manifest", "report")}
    needed.update(receipt["boundaries"])
    needed.add("members.json")
    pins, records, totals = {}, {}, {}
    active_prefix, active_files = None, {}

    def flush():
        if active_prefix is None:
            return
        label = active_prefix.split("/traces/", 1)[0]
        require(label in receipt["native_records"], "unexpected native trace group")
        got = trace(active_files, receipt["native_records"][label]["native_sha256"])
        total = totals.setdefault(label, {"sessions": 0, "frames": 0, "status_counts": {}})
        total["sessions"] += got["sessions"]
        total["frames"] += got["frames"]
        for status, count in got["status_counts"].items():
            total["status_counts"][status] = total["status_counts"].get(status, 0) + count

    with tarfile.open(path, "r|xz") as archive:
        for entry in archive:
            name = entry.name
            require(entry.isfile() and not PurePosixPath(name).is_absolute()
                    and ".." not in PurePosixPath(name).parts and name not in pins,
                    "unsafe or duplicate archive entry")
            raw = archive.extractfile(entry).read()
            require(len(raw) == entry.size, "archive member truncated")
            pins[name] = pin(raw)
            if name in needed:
                records[name] = raw
            if "/traces/" in name:
                prefix, filename = name.rsplit("/", 1)
                if prefix != active_prefix:
                    flush()
                    active_prefix, active_files = prefix, {}
                active_files[filename] = raw
    flush()
    require(len(pins) == receipt["archive"]["regular_files"]
            and sum(row["bytes"] for row in pins.values()) == receipt["archive"]["uncompressed_bytes"],
            "archive inventory changed")
    require(needed <= records.keys(), "missing evidence records")
    require(json.loads(records["members.json"])["members"]
            == {key: value for key, value in pins.items() if key != "members.json"},
            "member identity manifest changed")
    require(set(totals) == set(receipt["native_records"]), "missing trace groups")
    for label, observed in totals.items():
        expected = {key: receipt["native_records"][label][key]
                    for key in ("sessions", "frames", "status_counts")}
        require(observed == expected, "native totals changed: " + label)
    comparisons = {plan["name"]: comparison(plan, records) for plan in receipt["comparisons"]}
    boundaries = {}
    for name, expected in receipt["boundaries"].items():
        row = json.loads(records[name])
        require(row["checks"] == row["passed"] == 7 and all(item["passed"] for item in row["rows"])
                and row["native_sha256"] == expected["native_sha256"], "boundary control failed")
        boundaries[name] = {"checks": 7, "passed": 7}
    return {"pass": True, "archive_files": len(pins), "comparisons": comparisons,
            "boundaries": boundaries, "native_records": totals, "new_native_execution": False,
            "scope": "Saved numerical comparisons and complete request/response integrity; "
                     "live semantic re-execution uses run.py and the pinned image."}


def main():
    parser = argparse.ArgumentParser(allow_abbrev=False)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    rendered = json.dumps(verify(Path(__file__).resolve().parent), indent=2, sort_keys=True) + "\n"
    if args.output:
        with args.output.open("x") as stream:
            stream.write(rendered)
    print(rendered, end="")


if __name__ == "__main__":
    main()
