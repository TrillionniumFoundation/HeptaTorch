#!/usr/bin/env python3
"""Read every archived SGD frame and independently bind Storage observations."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import struct
import tarfile


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def frames(raw, magic):
    result, offset = [], 0
    while offset < len(raw):
        need(offset + 16 <= len(raw) and raw[offset:offset + 8] == magic, "complete envelope")
        end = offset + 16 + struct.unpack_from("<Q", raw, offset + 8)[0]
        need(end <= len(raw), "complete frame payload")
        result.append(raw[offset:end])
        offset = end
    need(offset == len(raw), "transport EOF")
    return result


def responses(frame):
    body = frame[16:]
    need(len(body) >= 32, "complete response header")
    magic, version, count, status = struct.unpack_from("<8s3Q", body)
    need(magic == b"HTORSP03" and version == 3, "response schema")
    if status:
        need(count == 0 and len(body) == 32, "refusal exposes no trial results")
        return status, []
    rows, offset = [], 32
    for _ in range(count):
        need(offset + 32 <= len(body), "complete response record")
        opcode, error, value, size = struct.unpack_from("<4Q", body, offset)
        offset += 32
        need(error == 0 and offset + size <= len(body), "bounded successful record")
        rows.append((opcode, value, body[offset:offset + size]))
        offset += size
    need(offset == len(body), "complete response record consumption")
    return 0, rows


def inspect_session(files, prefix, case, native):
    terminal = json.loads(files[prefix + "/transport.json"])
    need(terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0
         and not terminal["cleanup_errors"], "clean process completion")
    need(terminal["binary_before"] == terminal["binary_after"] == native, "image custody")
    requests = frames(files[prefix + "/requests.frames.bin"], b"HTOWNR01")
    replies = frames(files[prefix + "/responses.frames.bin"], b"HTOWNS01")
    events = [json.loads(line) for line in files[prefix + "/frames.jsonl"].splitlines()]
    need(len(requests) == len(replies) == len(events) == terminal["completed_frames"], "complete pair census")
    storage, weak_status = [], []
    for number, (request, reply, event) in enumerate(zip(requests, replies, events), 1):
        need(event["frame"] == number and event["request"] == pin(request)
             and event["response"] == pin(reply), "whole indexed frame identity")
        status, rows = responses(reply)
        need(status == event["status"], "response status bound to wire")
        for opcode, _, payload in rows:
            if opcode == 51:
                need(len(payload) == 64, "complete Storage record")
                storage.append(list(struct.unpack("<8Q", payload)))
        body = request[16:]
        if len(body) >= 96 and body[:8] == b"HTORCH03":
            count, size, _ = struct.unpack_from("<3Q", body, 8)
            need(size == len(body) and 32 + 64 * count <= size, "complete ordinary request")
            if count == 1 and struct.unpack_from("<Q", body, 32)[0] == 43:
                weak_status.append(status)
    observation = case.get("observation", {})
    if "initial_storage" in observation:
        need(storage and storage[0] == observation["initial_storage"], "initial Storage wire binding")
    if "final_storage" in observation:
        need(len(storage) == 2 and storage[-1] == observation["final_storage"], "final Storage wire binding")
        need(weak_status and (weak_status[-1] == 6) == observation["storage_expired"],
             "actual weak-lock status binds expiration result")
    return len(events)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--evidence", type=Path, default=Path(__file__).resolve().parent / "evidence")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    manifest = json.loads((args.evidence / "MANIFEST.json").read_bytes())
    archive = (args.evidence / "COMPLETE_RECORDS.tar.xz").read_bytes()
    need(pin(archive) == manifest["archive"], "complete archive identity")
    files = {}
    with tarfile.open(args.evidence / "COMPLETE_RECORDS.tar.xz", mode="r:xz") as reader:
        for member in reader:
            name = PurePosixPath(member.name)
            need(member.isfile() and not member.sparse and not name.is_absolute()
                 and ".." not in name.parts and str(name) == member.name
                 and member.name not in files, "unique ordinary archive member")
            stream = reader.extractfile(member)
            need(stream is not None, "readable archive member")
            raw = stream.read()
            need(member.name in manifest["files"] and pin(raw) == manifest["files"][member.name],
                 "exact archived member")
            files[member.name] = raw
    need(set(files) == set(manifest["files"]), "complete member population")
    runs, total = [], 0
    for name, expected_passed in (("canonical-before-v1", 5), ("matching-before-v1", 20),
                                  ("canonical-after-v1", 20), ("matching-after-v1", 26),
                                  ("canonical-after-v2", 26)):
        prefix = "runs/" + name
        report = json.loads(files[prefix + "/report.json"])
        need(report["passed"] == expected_passed and report["total"] == len(report["cases"]) == 26
             and report["all_inputs_unchanged"], "unchanged actual case population")
        need(sum(case["status"] == "PASS" for case in report["cases"]) == expected_passed,
             "actual pass count")
        count = sum(inspect_session(files, prefix + "/" + case["case"]["name"], case, report["native"])
                    for case in report["cases"])
        need(count == report["frames"], "run-wide frame count")
        total += count
        runs.append({"name": name, "passed": expected_passed, "total": 26, "frames": count})
    result = {"status": "PASS_COMPLETE_ARCHIVE_READBACK", "files": len(files),
              "runs": runs, "native_processes": 130, "frame_pairs": total,
              "storage_observations_bound_to_wire": True, "archive": manifest["archive"]}
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
