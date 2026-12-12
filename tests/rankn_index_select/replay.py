#!/usr/bin/env python3
"""Independently read original frames/Owner bytes; execute neither HIA nor Torch."""
import argparse
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]


def need(condition, message):
    if not condition:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def module(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def frames(raw, magic):
    at, result = 0, []
    while at < len(raw):
        need(at + 16 <= len(raw), "complete outer frame header")
        mark, size = struct.unpack_from("<8sQ", raw, at)
        need(mark == magic and 32 <= size <= 1 << 20 and at + 16 + size <= len(raw), "complete bounded frame")
        result.append(raw[at + 16:at + 16 + size])
        at += 16 + size
    return result


def request(raw):
    mark, count, size, reserved = struct.unpack_from("<8s3Q", raw)
    need(mark == b"HTORCH03" and size == len(raw) and reserved == 0 and 32 + 64 * count <= size,
         "complete request header and records")
    return [struct.unpack_from("<8Q", raw, 32 + 64 * i) for i in range(count)]


def response(raw):
    mark, version, count, status = struct.unpack_from("<8s3Q", raw)
    need(mark == b"HTORSP03" and version == 3, "response magic and version")
    if status:
        need(count == 0 and len(raw) == 32, "refusal publishes no partial records")
        return status, []
    at, result = 32, []
    for _ in range(count):
        need(at + 32 <= len(raw), "complete response record")
        op, error, handle, size = struct.unpack_from("<4Q", raw, at)
        at += 32
        need(error == 0 and at + size <= len(raw), "complete successful record payload")
        result.append(dict(opcode=op, value=handle, payload=raw[at:at + size]))
        at += size
    need(at == len(raw), "no unparsed response bytes")
    return 0, result


def metadata(query, read, handle, expected):
    dtype = {"torch.float32": 0, "torch.bool": 1, "torch.int64": 2,
             "torch.float64": 4, "torch.float16": 5, "torch.bfloat16": 6}[expected["dtype"]]
    rank, width = len(expected["shape"]), expected["width"]
    need(query["opcode"] == 147 and query["value"] == handle and len(query["payload"]) == (14 + 2 * rank) * 8,
         "exact rank-N metadata schema")
    q = struct.unpack("<" + "Q" * (14 + 2 * rank), query["payload"])
    need(q[:6] == (1, dtype, rank, expected["numel"], expected["offset"], expected["storage_bytes"] // width)
         and q[8:12] == (0, 0, 0, 0), "metadata equals independent reference")
    need(list(q[14:14 + rank]) == expected["shape"] and list(q[14 + rank:]) == expected["strides"], "literal shape and stride")
    need((handle >> 24 & 255) == 1 and (q[6] >> 24 & 255) == 2 and (q[7] >> 24 & 255) == 3, "typed owners")
    need((q[12:14] == (0, 0)) if rank <= 4 else ((q[12] >> 24 & 255) == 6 and q[13] == 64 + 16 * rank), "rank-N geometry owner")
    if read is not None:
        need(read["opcode"] == 147 and read["value"] == handle
             and read["payload"].hex() == expected["logical_hex"], "literal actual Torch output bytes")
    return q


def verify_creation(raw, commands, row):
    for command, operand in zip(commands[:2], (row["source"], row["index"])):
        need(command[:3] == (147, 1, 1) and command[7] == 0, "exact tensor construction command")
        dtype, rank = operand["dtype"], len(operand["shape"])
        geometry = struct.pack("<" + "Q" * (4 + 2 * rank), dtype, rank, operand["offset"],
                               operand["storage_elements"], *operand["shape"], *operand["strides"])
        for pointer, size, wanted in ((command[3], command[4], geometry),
                                      (command[5], command[6], bytes.fromhex(operand["physical_hex"]))):
            need(pointer >= 32 + 64 * len(commands) and pointer + size <= len(raw)
                 and size == len(wanted) and raw[pointer:pointer + size] == wanted,
                 "complete unchanged source physical data and geometry")


def verify(native, reference, case_set="main"):
    cases = module(HERE / ("cases.py" if case_set == "main" else "supplement_cases.py"), "replay_literal_cases")
    source_report = json.loads((reference / "report.json").read_text())
    raw_reference = (reference / "observations.jsonl.gz").read_bytes()
    need(sha(raw_reference) == source_report["observations_sha256"], "original reference stream digest")
    rows = [json.loads(line) for line in gzip.decompress(raw_reference).splitlines()]
    need([r["input"] for r in rows] == cases.cases(), "complete fixed input population")
    report = json.loads((native / "report.json").read_text())
    need(report["status"] in ("PASS_RANKN_INDEX_SELECT_NATIVE_MATRIX", "PASS_DIAGNOSTIC_SUBSET"), "native matrix completed")
    if report["case_filter"]:
        rows = [r for r in rows if report["case_filter"] in r["input"]["id"]]
    need(len(rows) == report["cases"] and report["reference_sha256"] == source_report["observations_sha256"], "exact matrix scope")
    by_id = {r["input"]["id"]: r for r in rows}
    observer = module(REPO / "tests/rankn_tensor/observer.py", "independent_index_select_physical_observer")
    complete, numerical, refusals, owner_bytes, physical = set(), 0, 0, 0, 0
    for process in report["processes"]:
        directory = native / process["directory"]
        observation = json.loads((directory / "observations.json").read_text())
        transport = json.loads((directory / "transport/transport.json").read_text())
        requests = frames((directory / "transport/requests.frames.bin").read_bytes(), b"HTOWNR01")
        responses = frames((directory / "transport/responses.frames.bin").read_bytes(), b"HTOWNS01")
        need(len(requests) == len(responses) == process["frames"] == transport["frames"]
             and transport["exit_code"] == 0 and transport["responses_before_stdin_eof"], "complete native process streams")
        need(transport["executable_sha256"] == report["build"]["native_sha256"], "each actual process image bound")
        owners = {}
        for entry in observation["owners"]:
            raw = gzip.decompress((directory / entry["file"]).read_bytes())
            need(len(raw) == entry["length"] and sha(raw) == entry["sha256"], "complete original Owner blob")
            owners[entry["label"]] = raw
            owner_bytes += len(raw)
        observed = {}
        for req, resp, record in zip(requests, responses, observation["frames"]):
            need(sha(req) == record["request_sha256"] and sha(resp) == record["response_sha256"], "unchanged original transaction bytes")
            commands, (status, values) = request(req), response(resp)
            need(status == record["expected_status"] == record["observed_status"] and len(commands) == record["commands"], "exact transaction status")
            if status or record.get("readonly"):
                before, after = owners[record["label"] + "-before"], owners[record["label"] + "-after"]
                need(before == after and len(before) == record["owner_length"], "full committed Owner byte rollback")
            if not status:
                need(len(values) == len(commands) and [x["opcode"] for x in values] == [c[0] for c in commands], "all response records present")
            observed[record["label"]] = (req, commands, status, values)
        for label in list(observed):
            if not label.endswith("-create"):
                continue
            key = label[:-7]
            need(key in by_id and key not in complete, "case executes exactly once")
            expected, row = by_id[key], by_id[key]["input"]
            raw, commands, status, values = observed[label]
            verify_creation(raw, commands, row)
            need(status == 0 and len(values) in (5, 6), "successful input creation")
            queries = [(147, 1, 2, 0xFE000001, 0, 0, 0, 0), (147, 1, 3, 0xFE000001, 0, 0, 0, 0),
                       (147, 1, 2, 0xFE000002, 0, 0, 0, 0)]
            if len(values) == 6:
                queries.append((147, 1, 3, 0xFE000002, 0, 0, 0, 0))
            need(commands[2:] == queries and all(not v["payload"] for v in values[:2]), "exact same-frame input query/read commands")
            handles = [v["value"] for v in values[:2]]
            original = [metadata(values[2], values[3], handles[0], cases.snapshot(row["source"])),
                        metadata(values[4], values[5] if len(values) == 6 else None, handles[1], cases.snapshot(row["index"]))]
            action = key + ("-refused" if expected["status"] == "error" else "-select")
            _, ops, status, result = observed[action]
            need(ops[0] == (154, 1, 1, *handles, row["dim"] & cases.MASK, 0, 0), "exact dispatched index_select input")
            output = None
            if expected["status"] == "error":
                need(status == 2 and len(ops) == 1 and not result, "same actual Torch refusal class")
                refusals += 1
            else:
                need(status == 0 and len(result) == 3 and result[0]["opcode"] == 154
                     and not result[0]["payload"], "complete successful selection")
                need(ops[1:] == [(147, 1, 2, 0xFE000001, 0, 0, 0, 0), (147, 1, 3, 0xFE000001, 0, 0, 0, 0)],
                     "exact result metadata and byte-read commands")
                output = result[0]["value"]
                q = metadata(result[1], result[2], output, expected["result"])
                need(output not in handles and q[6] not in [o[6] for o in original]
                     and q[7] not in [o[7] for o in original], "fresh output ownership")
                numerical += 1
            _, releases, status, _ = observed[key + "-release"]
            need(status == 0 and releases == [(147, 1, 5, h, 0, 0, 0, 0) for h in handles + ([output] if output is not None else [])], "all exact owners released")
            if key + "-before" in owners:
                before, after = observer.Memory(owners[key + "-before"]), observer.Memory(owners[key + "-after"])
                for name, handle in zip(("source", "index"), handles):
                    need(before.tensor(handle) == after.tensor(handle), "actual complete input Tensor and data unchanged")
                    need(before.tensor(handle)["physical_hex"] == row[name]["physical_hex"], "original backing bytes match input")
                if output is not None:
                    actual = after.tensor(output)
                    for field in ("shape", "strides", "numel", "storage_bytes", "logical_hex", "physical_hex"):
                        need(actual[field] == expected["result"][field], "physical result equals actual Torch " + field)
                    physical += 1
                released = observer.Memory(owners[key + "-released"])
                need(released.live_tensor_count() == 0 and not released.geometry_holds(), "all geometry and public ownership reclaimed")
            complete.add(key)
    need(complete == set(by_id), "no missing, duplicate or extra matrix cases")
    return dict(status="PASS_INDEPENDENT_INDEX_SELECT_FRAME_REPLAY", cases=len(complete), successes=numerical,
                errors=refusals, complete_owner_bytes=owner_bytes, physical_successes=physical,
                reference_sha256=source_report["observations_sha256"], native_sha256=report["build"]["native_sha256"],
                case_set=case_set, diagnostic_subset=bool(report["case_filter"]), native_executed=False, torch_executed=False)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--case-set", choices=("main", "supplement"), default="main")
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    result = verify(args.native, args.reference, args.case_set)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
