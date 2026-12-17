#!/usr/bin/env python3
"""Execute every original frame against a parent ELF and the combined ELF.

Compare complete response bytes and complete live Owner bytes in memory.
Every recorded Owner witness is reconstructed losslessly and compared in full.
Successful runs retain compact frame identities; failures retain both raw Owners.
"""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def need(value, message):
    if not value:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def load(path, name):
    before = path.read_bytes()
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    need(path.read_bytes() == before, "complete imported source unchanged")
    return module


def frames(path, magic):
    raw = path.read_bytes()
    result, offset = [], 0
    while offset < len(raw):
        need(offset + 16 <= len(raw), "complete frame header")
        seen, size = struct.unpack_from("<8sQ", raw, offset)
        need(seen == magic and 32 <= size <= (1 << 20), "original bounded frame")
        end = offset + 16 + size
        need(end <= len(raw), "complete frame body")
        result.append(raw[offset + 16:end])
        offset = end
    need(offset == len(raw) and result, "complete nonempty frame stream at EOF")
    return result


def save(path, value):
    path.write_text(json.dumps(value, sort_keys=True, indent=2) + "\n")


def session(source, parent, candidate, output, wire, cas):
    output.mkdir(parents=True, exist_ok=False)
    requests_path = source / "transport/requests.frames.bin"
    responses_path = source / "transport/responses.frames.bin"
    requests = frames(requests_path, b"HTOWNR01")
    responses = frames(responses_path, b"HTOWNS01")
    need(len(requests) == len(responses), "entire original request/response population")
    witnesses = [json.loads(line) for line in (source / "owner-witnesses.jsonl").read_text().splitlines()]
    by_frame = {}
    for witness in witnesses:
        need(1 <= witness["frame"] <= len(requests), "original Owner bound to a completed frame")
        by_frame.setdefault(witness["frame"], []).append(witness)
    reader = cas.Reader(source / "owner-cas")
    metadata = json.loads((source / "transport/transport.json").read_bytes())
    need(metadata["frames"] == len(requests) and metadata["exit_code"] == 0
         and metadata["responses_before_stdin_eof"] is True, "complete original child transport")
    a, b = wire.OwnerSession(parent), wire.OwnerSession(candidate)
    records, matched, logical, previous_a, previous_b = [], 0, 0, None, None
    current = {}
    try:
        with (output / "frames.jsonl").open("x") as stream:
            for index, (request, expected_response) in enumerate(zip(requests, responses), 1):
                observed_a, observed_b = a.exchange(request), b.exchange(request)
                state_a, state_b = a.owner(), b.owner()
                current = {"frame": index, "request": request, "response_parent": observed_a,
                           "response_candidate": observed_b, "owner_parent": state_a["bytes"],
                           "owner_candidate": state_b["bytes"]}
                need(observed_a == expected_response == observed_b,
                     ("every complete original/parent/combined response byte", source.name, index,
                      pin(expected_response), pin(observed_a), pin(observed_b)))
                status, unused = wire.response(observed_a)
                need(state_a["live"] == state_b["live"] == 1
                     and state_a["length"] == state_b["length"]
                     and state_a["bytes"] == state_b["bytes"],
                     ("every complete parent/combined Owner byte", source.name, index,
                      pin(state_a["bytes"]), pin(state_b["bytes"])))
                if status and previous_a is not None:
                    need(state_a == previous_a and state_b == previous_b,
                         ("complete committed Owner and pointer rollback", source.name, index))
                for witness in by_frame.get(index, ()):
                    expected = reader.get(witness["sha256"], witness["length"])
                    need(expected == state_a["bytes"] == state_b["bytes"],
                         ("every original full Owner witness", source.name, index, witness.get("label"),
                          pin(expected), pin(state_b["bytes"])))
                    matched += 1
                logical += len(state_a["bytes"]) + len(state_b["bytes"])
                row = {"frame": index, "request": pin(request), "response": pin(observed_b),
                       "status": status, "owner": pin(state_b["bytes"]),
                       "original_witnesses": len(by_frame.get(index, ())),
                       "full_bytes_compared": True}
                stream.write(json.dumps(row, sort_keys=True) + "\n")
                stream.flush()
                records.append(row)
                previous_a, previous_b = state_a, state_b
        need(matched == len(witnesses), "all original Owner witnesses consumed")
        a.finish()
        b.finish()
        report = {"status": "PASS_COMPLETE_PARENT_AND_COMBINED_NATIVE_SESSION",
                  "source": str(source), "parent": pin(parent.read_bytes()),
                  "candidate": pin(candidate.read_bytes()), "frames_per_image": len(requests),
                  "original_owner_witnesses": matched, "compared_owner_bytes": logical,
                  "native_processes": 2, "parent_pid": a.pid, "candidate_pid": b.pid,
                  "parent_exit": a.exit_code, "candidate_exit": b.exit_code,
                  "complete_stdout_stderr_EOF": True, "all_response_bytes_equal": True,
                  "all_live_owner_bytes_equal": True, "all_original_owner_bytes_equal": True,
                  "inputs": {"requests": pin(requests_path.read_bytes()),
                             "responses": pin(responses_path.read_bytes())}}
        save(output / "report.json", report)
        return report
    except BaseException:
        save(output / "failure.json", {"status": "FAIL_NATIVE_PARENT_COMBINED_DIFFERENTIAL",
                                      "frame": current.get("frame"), "traceback": traceback.format_exc(),
                                      "completed_frames": len(records)})
        for key, raw in current.items():
            if isinstance(raw, bytes):
                (output / (key + ".bin")).write_bytes(raw)
        for child in (a, b):
            try:
                child.finish()
            except BaseException:
                pass
        raise


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for name in ("source", "parent-binary", "candidate-binary", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    parser.add_argument("--expected-sessions", type=int, required=True)
    parser.add_argument("--expected-frames", type=int)
    parser.add_argument("--expected-witnesses", type=int)
    args = parser.parse_args()
    wire = load(ROOT / "tests/differentiable_view_native_review/owner_client.py",
                "combined2748_original_own_child_transport")
    cas = load(ROOT / "tests/rankn_views/owner_cas.py", "combined2748_original_lossless_owner_reader")
    source = args.source.resolve(strict=True)
    parent, candidate = args.parent_binary.resolve(strict=True), args.candidate_binary.resolve(strict=True)
    paths = sorted(source.glob("*/transport/requests.frames.bin"))
    need(len(paths) == args.expected_sessions, "entire fixed original session population")
    args.output.mkdir(parents=True, exist_ok=False)
    binaries = {"parent": pin(parent.read_bytes()), "candidate": pin(candidate.read_bytes())}
    results = []
    for request in paths:
        original = request.parent.parent
        results.append(session(original, parent, candidate, args.output / original.name, wire, cas))
    frame_count = sum(row["frames_per_image"] for row in results)
    witness_count = sum(row["original_owner_witnesses"] for row in results)
    if args.expected_frames is not None:
        need(frame_count == args.expected_frames, "entire predeclared original frame population")
    if args.expected_witnesses is not None:
        need(witness_count == args.expected_witnesses, "entire predeclared original Owner population")
    need(binaries == {"parent": pin(parent.read_bytes()), "candidate": pin(candidate.read_bytes())},
         "complete parent and combined executable unchanged")
    report = {"status": "PASS_ALL_ORIGINAL_FRAMES_AND_OWNERS_ON_PARENT_AND_COMBINED_ELFS",
              "sessions_per_image": len(results), "frames_per_image": frame_count,
              "original_owner_witnesses": witness_count, "native_processes": len(results) * 2,
              "native_executed": True, "new_Torch_executed_by_this_reader": False,
              "full_owner_bytes_compared": sum(row["compared_owner_bytes"] for row in results),
              "binaries": binaries, "results": results,
              "parent_qualification_assumed_without_execution": False,
              "full_pytorch_rewrite_complete": False}
    save(args.output / "report.json", report)
    print(json.dumps({key: report[key] for key in ("status", "sessions_per_image", "frames_per_image",
                                                  "original_owner_witnesses", "native_processes")}))


if __name__ == "__main__":
    main()
