#!/usr/bin/env python3
"""Recheck saved comparisons and complete native framing without execution."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import struct
import sys
import tarfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from observe import compare


def require(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def frames(raw, magic):
    result, offset = [], 0
    while offset < len(raw):
        require(offset + 16 <= len(raw), "truncated frame header")
        marker, length = struct.unpack_from("<8sQ", raw, offset)
        require(marker == magic and 32 <= length <= 1 << 20, "invalid frame envelope")
        end = offset + 16 + length
        require(end <= len(raw), "truncated frame body")
        result.append(raw[offset:end])
        offset = end
    return result


def pair(request, response, event, profiles=None):
    require(pin(request) == event["request"] and pin(response) == event["response"], "frame digest mismatch")
    incoming, outgoing = request[16:], response[16:]
    magic, count, length, reserved = struct.unpack_from("<8sQQQ", incoming)
    profiles = {b"HTORCH03": 0} if profiles is None else profiles
    require(magic in profiles and length == len(incoming) and reserved == profiles[magic]
            and 32 + 64 * count <= length, "invalid application request")
    expected = [struct.unpack_from("<Q", incoming, 32 + 64 * i)[0] for i in range(count)]
    magic, version, completed, status = struct.unpack_from("<8sQQQ", outgoing)
    require(magic == b"HTORSP03" and version == 3 and status == event["status"], "invalid response")
    if status:
        require(completed == 0 and len(outgoing) == 32, "invalid refusal")
        return
    require(completed == count, "response command count mismatch")
    actual, offset = [], 32
    for _ in range(completed):
        require(offset + 32 <= len(outgoing), "truncated response record")
        opcode, record_status, value, size = struct.unpack_from("<4Q", outgoing, offset)
        require(record_status == 0, "failed record in successful frame")
        actual.append(opcode)
        offset += 32 + size
        require(offset <= len(outgoing), "truncated response payload")
    require(offset == len(outgoing) and actual == expected, "response order or extent mismatch")


def verify(root):
    receipt = json.loads((root / "evidence/receipt.json").read_text())
    raw = (root / "evidence" / receipt["archive"]["file"]).read_bytes()
    require(pin(raw) == {k: receipt["archive"][k] for k in ("bytes", "sha256")}, "archive identity changed")
    members = {}
    with tarfile.open(fileobj=io.BytesIO(raw), mode="r:gz") as archive:
        for entry in archive:
            require(entry.isfile() and not entry.name.startswith("/") and ".." not in Path(entry.name).parts
                    and entry.name not in members, "unsafe or duplicate archive entry")
            members[entry.name] = archive.extractfile(entry).read()
    require(len(members) == receipt["archive"]["regular_files"], "archive inventory mismatch")
    def record(name):
        return json.loads(members[name])
    comparisons = {}
    plans = [
        ("control_baseline", "actual_reference", "same_python_baseline", "same_python_comparison_baseline"),
        ("control_candidate", "actual_reference", "same_python_candidate", "same_python_comparison_candidate"),
        ("mixed_python_history", "actual_reference", "actual_candidate", "comparison_candidate"),
        ("native_baseline", "native_reference", "native_baseline", "native_comparison_baseline"),
        ("native_candidate", "native_reference", "native_candidate", "native_comparison_candidate")]
    for name, reference, candidate, saved in plans:
        result = compare(record(reference + ".json"), record(candidate + ".json"))
        require(result == record(saved + ".json"), name + " comparison changed")
        comparisons[name] = {k: result[k] for k in ("cases", "passed", "pass")}
    require(comparisons["control_candidate"]["pass"] and comparisons["control_candidate"]["passed"] == 41,
            "control qualification failed")
    require(comparisons["native_candidate"]["pass"] and comparisons["native_candidate"]["passed"] == 14,
            "native qualification failed")
    source = record("source_manifest.json")
    for name in ("observe.py", "observe_native.py"):
        require(pin((root / name).read_bytes()) == source["observer/" + name], "frozen observer changed")
    provenance = record("oracle_provenance.json")
    require(all(provenance[k] == receipt["oracle"][k] for k in ("torch", "torch_git_version")), "oracle changed")
    totals = {}
    for label in ("baseline", "candidate"):
        names = sorted(n for n in members if n.startswith("native_" + label + "_traces/")
                       and n.endswith("/transport.json"))
        count = clean = 0
        for name in names:
            prefix, transport = name.rsplit("/", 1)[0] + "/", record(name)
            require(transport["process_stopped"] and not transport["automatic_request_retry"]
                    and not transport["cleanup_errors"], "unfinished or retried native session")
            for filename, field in ([(n, n) for n in ("requests.frames.bin", "responses.frames.bin", "frames.jsonl")]
                                    + [("stderr.bin", "stderr"), ("stdout-after-responses.bin", "stdout_after_responses")]):
                require(pin(members[prefix + filename]) == transport[field], "trace bytes changed")
            requests = frames(members[prefix + "requests.frames.bin"], b"HTOWNR01")
            responses = frames(members[prefix + "responses.frames.bin"], b"HTOWNS01")
            events = [json.loads(line) for line in members[prefix + "frames.jsonl"].splitlines()]
            require(len(requests) == len(responses) == len(events) == transport["attempted_frames"]
                    == transport["completed_frames"], "incomplete native traffic")
            require(transport["binary_before"]["sha256"] == receipt["native_image_sha256"], "image changed")
            for index, (request, response, event) in enumerate(zip(requests, responses, events), 1):
                require(event["frame"] == index and "transport_error" not in event, "invalid event sequence")
                pair(request, response, event)
            if label == "candidate":
                require(transport["clean_eof"] and transport["exit_code"] == 0 and transport["error"] is None
                        and transport["binary_before"] == transport["binary_after"], "unclean native session")
                require(not members[prefix + "stderr.bin"] and not members[prefix + "stdout-after-responses.bin"],
                        "unclean native streams")
            count += len(events)
            clean += int(transport["clean_eof"])
        totals[label] = {"sessions": len(names), "frames": count, "clean_sessions": clean}
    require(totals["baseline"] == {"sessions": 14, "frames": 218, "clean_sessions": 0}, "baseline totals changed")
    require(totals["candidate"] == {"sessions": 14, "frames": 636, "clean_sessions": 14}, "candidate totals changed")
    return {"pass": True, "archive_files": len(members), "comparisons": comparisons,
            "native_records": totals, "new_native_execution": False}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    rendered = json.dumps(verify(Path(__file__).resolve().parent), indent=2) + "\n"
    if args.output:
        with args.output.open("x") as stream:
            stream.write(rendered)
    print(rendered, end="")


if __name__ == "__main__":
    main()
