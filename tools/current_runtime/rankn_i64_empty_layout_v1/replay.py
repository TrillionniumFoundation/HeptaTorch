#!/usr/bin/env python3
"""Independently decode every native frame and physical Owner in the six-case gate."""
import argparse
import copy
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def need(value, message):
    if not value:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def load(path, name, digest):
    need(sha(path.read_bytes()) == digest, "unchanged independent decoder: " + name)
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def key(desc):
    return (desc["dtype"], tuple(desc["shape"]), tuple(desc["strides"]),
            desc["offset"], desc["storage_elements"], desc["physical"])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    raw_ref = (args.reference / "observations.jsonl").read_bytes()
    need(sha(raw_ref) == "e0c0dd3308384e244ba799e69bfe247ce59e767ea965ec45428d15e5482b395a",
         "complete independently pinned original Torch observations")
    refs = [json.loads(line) for line in raw_ref.splitlines()]
    by_key = {key(dict(row["input"], physical=bytes.fromhex(row["input"]["physical_hex"]))): row for row in refs}
    native_raw = (args.native / "report.json").read_bytes()
    native = json.loads(native_raw)
    parent = native["parent_control"]
    need(native["status"] == ("PASS_PARENT_HUGE_EMPTY_CONTROL" if parent else "PASS_NATIVE_HUGE_EMPTY_CORRECTION")
         and native["native_executed"] is True, "completed exact native gate")
    source = "1721b78b0d367c385bd8bcc3a95921eb8b71622d8c3e34f128be10be6f8acb90" if parent else "ace80b9cf3a390d0486a6092cbb149a6e8c9b946cca00eb163e13e2ccc08ddf8"
    image = "96e86769bc8df9bb3f1c8eac27246746759de1da549b1c7824ac6c34bb219c07" if parent else "480b1967b8710dbe2d17f1a7ffb2b597be4b4b909a6a0fe1db022320066dce0b"
    need(native["build"]["source_sha256"] == source and native["build"]["native_sha256"] == image,
         "exact independently pinned native candidate")
    wire = load(ROOT / "tests/rankn_i64_reduce/replay.py", "empty_independent_wire",
                "5de3a9369b4b5abe2d0c4b9e6eb29724be95adfa7247eb09a4b11bd65363fee4")
    observe = load(ROOT / "tests/rankn_tensor/observer.py", "empty_independent_physical_owner",
                   "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547")
    directory = args.native / "native"
    request_bytes = (directory / "transport/requests.frames.bin").read_bytes()
    response_bytes = (directory / "transport/responses.frames.bin").read_bytes()
    requests = wire.split(request_bytes, b"HTOWNR01")
    responses = wire.split(response_bytes, b"HTOWNS01")
    transport = json.loads((directory / "transport/transport.json").read_bytes())
    observations = json.loads((directory / "observations.json").read_bytes())
    need(len(requests) == len(responses) == len(observations["frames"]) == native["frames"] == transport["frames"]
         == (93 if parent else 111), "all complete original frames")
    need(transport["exit_code"] == 0 and transport["responses_before_stdin_eof"]
         and transport["executable_sha256"] == image and len(transport["rows"]) == len(requests),
         "actual native image with clean original process exit")
    need(all(row["frame"] == i+1 and row["stdin_open"] for i, row in enumerate(transport["rows"])),
         "each response arrived before stdin EOF")
    owners, by_frame, by_label = {}, {}, {}
    for row in observations["owners"]:
        raw = gzip.decompress((directory / row["archive"]).read_bytes())
        need(sha(raw) == row["sha256"] and len(raw) == row["bytes"], "complete original physical Owner content")
        owners[row["sha256"]] = raw
        by_frame.setdefault(row["frame"], []).append(row)
        by_label[row["label"]] = row
    reader = wire.Reader()
    seen, operations, rejected, physical = [], 0, 0, 0
    for index, (request, response, receipt) in enumerate(zip(requests, responses, observations["frames"]), 1):
        need(receipt["frame"] == index and receipt["request_sha256"] == sha(request)
             and receipt["response_sha256"] == sha(response), "recorded complete frame identities")
        commands, (status, records) = wire.request(request), wire.response(response)
        need(len(commands) == receipt["commands"] == 1 and status == receipt["expected_status"],
             "one exact observed protocol command")
        command = commands[0]
        if command[0] == 150:
            need(command[1] == 1 and command[2] in (1, 2, 3) and not any(command[5:]), "valid arithmetic request")
            left, right = reader.live[command[3]], reader.live[command[4]]
            ref = by_key[key(left)]
            need(key(right) == (2, (), (), 0, 1, (3).to_bytes(8, "little")), "exact original scalar right operand")
            if ref["construction_status"] == "error":
                need(ref["id"] == "F-trailing-zero-reverse", "one preserved constructor difference")
                wanted = dict(dtype=2, shape=left["shape"], strides=[2**54, 2**36, 2**18, 1, 1],
                              offset=0, storage_elements=0, physical=b"")
                expected_status = 0
            else:
                observed = ref["results"][command[2]-1]
                expected_status = 2 if observed["status"] == "error" or (parent and ref["id"][0] in "BC") else 0
                wanted = None if expected_status else dict(dtype=2, shape=observed["original"]["shape"],
                    strides=observed["original"]["strides"], offset=0, storage_elements=0, physical=b"")
            need(status == expected_status, "expected fixed-Torch outcome or explicit historical gap")
            if status:
                rejected += 1
                before, after = by_label[receipt["label"]+"-before"], by_label[receipt["label"]+"-after"]
                need(before["pointer"] == after["pointer"] and owners[before["sha256"]] == owners[after["sha256"]],
                     "all original committed Owner bytes preserved on refusal")
            else:
                code, handle, data = records[0]
                need(code == 150 and handle >> 24 & 255 == 1 and handle not in reader.live and data == b"",
                     "fresh actual arithmetic result handle")
                need(math.prod(wanted["shape"]) == 0 and all(0 <= value < 2**63 for value in wanted["strides"]),
                     "zero-element result with only nonnegative signed64 element strides")
                reader.live[handle] = reader.fresh(copy.deepcopy(wanted))
                operations += 1
            seen.append((ref["id"], command[2]))
        else:
            need(status == 0 and command[0] == 147, "only successful original Tensor operations otherwise")
            reader.success(request, commands, records)
        for row in by_frame.get(index, []):
            memory = observe.Memory(owners[row["sha256"]])
            need(memory.live_tensor_count() == len(reader.live), "physical public Tensor population")
            memory.geometry_holds()
            live_storages, live_versions = set(), set()
            for handle, desc in reader.live.items():
                tensor = memory.tensor(handle)
                need(all(tensor[field] == desc[field] for field in ("dtype", "shape", "strides", "offset"))
                     and tensor["physical_hex"] == desc["physical"].hex()
                     and tensor["numel"] == math.prod(desc["shape"])
                     and tensor["version"] == 0 and tensor["requires_grad"] is False,
                     "every archived live physical Tensor agrees with independently decoded requests/reference")
                need(tensor["storage"] not in live_storages and tensor["version_handle"] not in live_versions,
                     "every live object has independent Storage and Version")
                live_storages.add(tensor["storage"])
                live_versions.add(tensor["version_handle"])
                physical += 1
    need(seen == [(row["id"], action) for row in refs for action in (1, 2, 3)], "all six original fixtures, all three operations")
    need(not reader.live and operations == (9 if parent else 15) and rejected == (9 if parent else 3),
         "all operations and final releases accounted")
    result = dict(status="PASS_COMPLETE_HUGE_EMPTY_NATIVE_REPLAY", parent_control=parent,
                  frames=len(requests), operations=operations, rejected_transactions=rejected,
                  owner_observations=len(observations["owners"]), physical_tensor_observations=physical,
                  actual_source_sha256=source, actual_native_sha256=image,
                  native_report_sha256=sha(native_raw), reference_sha256=sha(raw_ref),
                  requests_sha256=sha(request_bytes), responses_sha256=sha(response_bytes),
                  replay_sha256=sha(Path(__file__).read_bytes()), runtime_executed_here=False,
                  original_native_execution_verified=True, all_frames_and_owners_replayed=True,
                  full_pytorch_rewrite_complete=False)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
