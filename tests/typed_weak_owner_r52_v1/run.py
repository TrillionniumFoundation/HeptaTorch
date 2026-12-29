#!/usr/bin/env python3
"""Exercise typed WeakTensor/StrongHold ownership in a pinned HIA process."""
import argparse
import hashlib
import json
import math
from pathlib import Path
import struct
import sys
import traceback


def require(value, message):
    if not value:
        raise AssertionError(message)


def identity(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def population():
    names = ("float32", "bool", "int64", "float64", "float16", "bfloat16",
             "complex64", "complex128", "uint8", "int8", "int16", "int32",
             "complex32", "float8_e4m3fn", "float8_e4m3fnuz", "float8_e5m2",
             "float8_e5m2fnuz")
    result = [{"name": name + ("_empty" if empty else "_nonempty"),
               "dtype": name, "shape": [0, 2] if empty else [2]}
              for name in names for empty in (False, True)]
    result += [{"name": name + "_rank6_" + ("empty" if empty else "nonempty"),
                "dtype": name, "shape": [0 if empty else 1, 1, 1, 1, 1, 2]}
               for name in ("float32", "float64") for empty in (False, True)]
    return result


def record(session, handle):
    row = session.native.command(51, handle)
    require(row.value == handle and len(row.payload) == 64, "full Storage record")
    return list(struct.unpack("<8Q", row.payload))


def released(session, opcode, handle):
    row = session.native.command(opcode, handle)
    require(row.value == 1 and not row.payload, "one native reference released")


def run_case(ht, session, case, observation):
    dtype = getattr(ht, case["dtype"])
    shape = tuple(case["shape"])
    raw = bytes(math.prod(shape) * dtype.itemsize)
    observation["stage"] = "literal"
    tensor = session.from_bytes(raw, shape, dtype=dtype)
    meta = tensor.metadata()
    require(meta.dtype is dtype and tuple(meta.shape) == shape and tensor.to_bytes() == raw,
            "literal dtype, shape, and bytes")
    storage = meta.storage_id
    observation.update(dtype_code=dtype.value, storage=storage, tensor=tensor._handle,
                       literal=raw.hex(), storage_initial=record(session, storage))
    observation["stage"] = "audit_literal"
    require(session.audit(), "Owner audit before weak creation")
    observation["stage"] = "weak_create"
    weak = session.native.command(42, tensor._handle)
    require(weak.value and not weak.payload, "valid WeakTensor handle")
    observation["weak"] = weak.value
    observation["stage"] = "audit_live_weak"
    require(session.audit(), "Owner audit with typed WeakTensor")
    observation["stage"] = "first_lock"
    first = session.native.command(43, weak.value)
    require(first.value and not first.payload, "valid first StrongHold")
    observation["first_hold"] = first.value
    observation["stage"] = "audit_live_hold"
    require(session.audit(), "Owner audit with typed public StrongHold")
    observation["stage"] = "release_tensor"
    tensor.release()
    observation["storage_held"] = record(session, storage)
    require(observation["storage_held"][5] == 1 and observation["storage_held"][7] == 0,
            "StrongHold alone keeps Storage live")
    require(session.audit(), "Owner audit after Tensor and geometry release")
    observation["stage"] = "second_lock"
    second = session.native.command(43, weak.value)
    require(second.value and second.value != first.value and not second.payload,
            "independent second StrongHold")
    observation["second_hold"] = second.value
    require(session.audit(), "Owner audit with two typed StrongHolds")
    released(session, 45, first.value)
    require(session.audit(), "Owner audit after first StrongHold release")
    observation["storage_one_hold"] = record(session, storage)
    require(observation["storage_one_hold"][5] == 1, "one remaining native strong reference")
    released(session, 45, second.value)
    observation["storage_expired"] = record(session, storage)
    require(observation["storage_expired"][5] == 0 and observation["storage_expired"][7] == 1,
            "last StrongHold releases payload while WeakTensor remains")
    require(session.audit(), "Owner audit with expired Storage and live WeakTensor")
    observation["stage"] = "expired_lock"
    try:
        session.native.command(43, weak.value)
    except ht.NativeError as error:
        require(error.status == 6, "expired WeakTensor refuses lock with status 6")
    else:
        raise AssertionError("expired WeakTensor acquired Storage")
    released(session, 44, weak.value)
    observation["stage"] = "released_weak_lock"
    try:
        session.native.command(43, weak.value)
    except ht.NativeError as error:
        require(error.status == 1, "released WeakTensor handle is invalid")
    else:
        raise AssertionError("released WeakTensor acquired Storage")
    require(session.audit(), "complete final Owner audit")
    observation["stage"] = "complete"


def check_trace(directory, native):
    terminal = json.loads((directory / "transport.json").read_text())
    require(terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0
            and not terminal["cleanup_errors"], "clean native process exit")
    require(terminal["binary_before"] == terminal["binary_after"] == native, "unchanged executable")
    events = [json.loads(line) for line in (directory / "frames.jsonl").read_text().splitlines()]
    require(len(events) == terminal["completed_frames"], "complete frame index")
    for filename, magic, key in (("requests.frames.bin", b"HTOWNR01", "request"),
                                 ("responses.frames.bin", b"HTOWNS01", "response")):
        raw, offset = (directory / filename).read_bytes(), 0
        for index, event in enumerate(events, 1):
            require(raw[offset:offset + 8] == magic and offset + 16 <= len(raw), "complete envelope")
            end = offset + 16 + struct.unpack_from("<Q", raw, offset + 8)[0]
            require(end <= len(raw) and event["frame"] == index
                    and identity(raw[offset:end]) == event[key], "complete frame identity")
            offset = end
        require(offset == len(raw), "complete stream EOF")
    return len(events)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--client", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--expected-sha256", required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    client, binary = args.client.resolve(), args.binary.resolve()
    paths = sorted((client / "heptatorch").glob("*.py"))
    require(len(paths) == 14, "complete fourteen-file client")
    sources = {p.name: identity(p.read_bytes()) for p in paths}
    native = identity(binary.read_bytes())
    require(native["sha256"] == args.expected_sha256, "pinned native executable")
    sys.path.insert(0, str(client))
    import heptatorch as ht
    require(Path(ht.__file__).resolve() == client / "heptatorch/__init__.py", "selected client import")
    args.output.mkdir(parents=True, exist_ok=False)
    cases, rows = population(), []
    save(args.output / "plan.json", cases)
    for case in cases:
        row = {"case": case, "status": "FAIL", "observation": {}}
        trace = args.output / case["name"]
        try:
            with ht.TensorSession(binary, expected_sha256=args.expected_sha256,
                                  trace_directory=trace, timeout=120) as session:
                try:
                    run_case(ht, session, case, row["observation"])
                    row["status"] = "PASS"
                except BaseException:
                    row["error"] = traceback.format_exc()
            row["frames"] = check_trace(trace, native)
        except BaseException:
            row.update(status="FAIL", process_or_trace_error=traceback.format_exc())
        rows.append(row)
        save(args.output / (case["name"] + ".json"), row)
        print(json.dumps({"case": case["name"], "status": row["status"],
                          "stage": row["observation"].get("stage")}), flush=True)
    unchanged = sources == {p.name: identity(p.read_bytes()) for p in paths} and native == identity(binary.read_bytes())
    passed = sum(row["status"] == "PASS" for row in rows)
    report = {"schema": "heptatorch.typed-weak-owner.native.r52.v1",
              "status": "PASS" if unchanged and passed == len(rows) else "FAIL",
              "passed": passed, "total": len(rows), "cases": rows,
              "frames": sum(row.get("frames", 0) for row in rows),
              "native": native, "client": str(client), "sources": sources,
              "all_inputs_unchanged": unchanged, "runner": identity(Path(__file__).read_bytes()),
              "full_pytorch_rewrite_complete": False}
    save(args.output / "report.json", report)
    print(json.dumps({k: report[k] for k in ("status", "passed", "total", "frames")}), flush=True)
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
