#!/usr/bin/env python3
"""Independently bind complete WeakTensor/StrongHold reports to wire records."""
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


def envelopes(raw, magic):
    result, offset = [], 0
    while offset < len(raw):
        need(offset + 16 <= len(raw) and raw[offset:offset + 8] == magic, "complete envelope header")
        end = offset + 16 + struct.unpack_from("<Q", raw, offset + 8)[0]
        need(end <= len(raw), "complete bounded envelope")
        result.append(raw[offset:end])
        offset = end
    return result


def commands(frame):
    body = frame[16:]
    if body[:8] != b"HTORCH03":
        return []
    need(len(body) >= 32, "complete ordinary request")
    count, length, _ = struct.unpack_from("<3Q", body, 8)
    need(length == len(body) and 32 + count * 64 <= length, "bounded ordinary commands")
    return [struct.unpack_from("<8Q", body, 32 + 64 * i) for i in range(count)]


def response(frame):
    body = frame[16:]
    need(len(body) >= 32, "complete response header")
    magic, version, count, status = struct.unpack_from("<8s3Q", body)
    need(magic == b"HTORSP03" and version == 3, "response schema")
    if status:
        need(count == 0 and len(body) == 32, "atomic refusal contains no trial result")
        return status, []
    rows, offset = [], 32
    for _ in range(count):
        need(offset + 32 <= len(body), "complete response record")
        opcode, error, value, size = struct.unpack_from("<4Q", body, offset)
        offset += 32
        need(error == 0 and offset + size <= len(body), "bounded response payload")
        rows.append((opcode, value, body[offset:offset + size]))
        offset += size
    need(offset == len(body), "complete response consumption")
    return 0, rows


def inspect(files, prefix, case, native):
    terminal = json.loads(files[prefix + "/transport.json"])
    need(terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0
         and not terminal["cleanup_errors"], "clean native process completion")
    need(terminal["binary_before"] == terminal["binary_after"] == native, "unchanged selected image")
    requests = envelopes(files[prefix + "/requests.frames.bin"], b"HTOWNR01")
    replies = envelopes(files[prefix + "/responses.frames.bin"], b"HTOWNS01")
    events = [json.loads(line) for line in files[prefix + "/frames.jsonl"].splitlines()]
    need(len(requests) == len(replies) == len(events) == terminal["completed_frames"] == case["frames"],
         "complete request/response/process census")
    actual, storage, getters = [], [], set()
    for index, (request, reply, event) in enumerate(zip(requests, replies, events), 1):
        need(event["frame"] == index and event["request"] == pin(request)
             and event["response"] == pin(reply), "complete indexed frame identity")
        status, rows = response(reply)
        need(status == event["status"], "actual response status")
        cmds = commands(request)
        if cmds:
            need(status or [row[0] for row in rows] == [cmd[0] for cmd in cmds], "response opcode sequence")
            actual.extend((cmd, status, rows[i] if not status else None)
                          for i, cmd in enumerate(cmds))
            if not status:
                for cmd, row in zip(cmds, rows):
                    if cmd[:3] == (147, 1, 3):
                        getters.add(row[2].hex())
        for opcode, value, payload in rows:
            if opcode == 51:
                need(len(payload) == 64, "whole eight-word Storage record")
                storage.append((value, list(struct.unpack("<8Q", payload))))
            if opcode == 98:
                getters.add(payload.hex())
    observed = case["observation"]
    for key in ("storage_initial", "storage_held", "storage_one_hold", "storage_expired"):
        if key in observed:
            need((observed["storage"], observed[key]) in storage, "Storage bytes bound to raw reply: " + key)
    if "literal" in observed:
        need(observed["literal"] in getters, "literal bytes bound to actual native getter")
    for key, opcode in (("weak", 42), ("first_hold", 43), ("second_hold", 43)):
        if key in observed:
            need(any(cmd[0] == opcode and status == 0 and row == (opcode, observed[key], b"")
                     for cmd, status, row in actual), "observed handle bound to native allocation")
    audits = [(status, row) for cmd, status, row in actual if cmd[0] == 53]
    need(all(status or row == (53, 1, b"") for status, row in audits), "complete Owner acknowledgement")
    if case["status"] == "PASS":
        need(observed["stage"] == "complete" and len(audits) == 8
             and all(status == 0 for status, _ in audits), "all eight live and final Owner checks")
        locks = [(cmd, status, row) for cmd, status, row in actual if cmd[0] == 43]
        need([status for _, status, _ in locks] == [0, 0, 6, 1], "live/expired/released WeakTensor states")
        need(all(cmd[1] == observed["weak"] for cmd, _, _ in locks), "one WeakTensor throughout lifecycle")
        need([row[1] for _, status, row in locks if not status]
             == [observed["first_hold"], observed["second_hold"]], "StrongHold allocation order")
        releases = [(cmd[1], row) for cmd, status, row in actual if cmd[0] == 45 and not status]
        need(releases == [(observed["first_hold"], (45, 1, b"")),
                          (observed["second_hold"], (45, 1, b""))], "balanced StrongHold releases")
        tensor_releases = [cmd[1] if cmd[0] == 41 else cmd[3]
                           for cmd, status, row in actual
                           if not status and (cmd[0] == 41 or cmd[:3] == (147, 1, 5))]
        need(tensor_releases == [observed["tensor"]], "one actual Tensor release")
        weak_releases = [(cmd[1], row) for cmd, status, row in actual if cmd[0] == 44 and not status]
        need(weak_releases == [(observed["weak"], (44, 1, b""))], "balanced WeakTensor release")
        need(observed["storage_held"][5] == observed["storage_one_hold"][5] == 1
             and observed["storage_expired"][5] == 0 and observed["storage_expired"][7] == 1,
             "Storage expires after last strong owner")
    else:
        need(case.get("error") or case.get("process_or_trace_error"), "preserved failure explanation")
    return len(events)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--evidence", type=Path, default=Path(__file__).resolve().parent / "evidence")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    manifest = json.loads((args.evidence / "MANIFEST.json").read_bytes())
    archive = args.evidence / "COMPLETE_RECORDS.tar.xz"
    need(pin(archive.read_bytes()) == manifest["archive"], "complete archive identity")
    files = {}
    with tarfile.open(archive, "r:xz") as reader:
        for item in reader:
            path = PurePosixPath(item.name)
            need(item.isfile() and not item.sparse and not path.is_absolute() and ".." not in path.parts
                 and str(path) == item.name and item.name not in files, "unique ordinary archive member")
            raw = reader.extractfile(item).read()
            need(item.name in manifest["files"] and pin(raw) == manifest["files"][item.name], "whole archived member")
            files[item.name] = raw
    need(set(files) == set(manifest["files"]), "complete archived file population")
    results, plan, total_frames, processes = [], None, 0, 0
    for run in manifest["runs"]:
        prefix = "runs/" + run["name"]
        report = json.loads(files[prefix + "/report.json"])
        current_plan = json.loads(files[prefix + "/plan.json"])
        if plan is None:
            plan = current_plan
        need(current_plan == plan and len(plan) == 38, "same fixed thirty-eight-case population")
        need([row["case"] for row in report["cases"]] == plan, "complete ordered population")
        need(report["all_inputs_unchanged"], "source and executable custody")
        need(report["native"] == run["native"] and report["sources"] == run["sources"], "declared input identities")
        client_prefix = "inputs/clients/" + run["client_role"] + "/heptatorch/"
        client_sources = {name[len(client_prefix):]: pin(raw) for name, raw in files.items()
                          if name.startswith(client_prefix)}
        need(len(client_sources) == 14 and client_sources == report["sources"], "complete archived client")
        need(report["runner"] in [pin(raw) for name, raw in files.items()
                                   if name.startswith("controllers/run") and name.endswith(".py")],
             "actual runner source preserved")
        actual_frames = 0
        for row in report["cases"]:
            need(json.loads(files[prefix + "/" + row["case"]["name"] + ".json"]) == row,
                 "per-case record matches aggregate")
            actual_frames += inspect(files, prefix + "/" + row["case"]["name"], row, report["native"])
        actual_passed = sum(row["status"] == "PASS" for row in report["cases"])
        need(actual_passed == report["passed"] == run["passed"] and report["total"] == len(plan), "actual pass census")
        need(actual_frames == report["frames"] and report["status"] == run["status"], "actual frame and status census")
        need((report["status"] == "PASS") == (actual_passed == len(plan)), "failures cannot be promoted")
        results.append({"run": run["name"], "status": report["status"], "passed": actual_passed,
                        "total": len(plan), "frames": actual_frames})
        total_frames += actual_frames
        processes += len(plan)
    result = {"schema": "heptatorch.typed-weak-owner.readback.r52.v1", "status": "PASS_COMPLETE_READBACK",
              "runs": results, "processes": processes, "complete_frame_pairs": total_frames,
              "archive": manifest["archive"], "archived_files": len(files),
              "numerical_computation_executed": False, "native_tests_executed": False,
              "full_pytorch_rewrite_complete": False}
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
