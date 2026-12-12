#!/usr/bin/env python3
"""Independently decode stored native frames and physical owners; run no runtime."""
import argparse
import copy
import gzip
import hashlib
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def load(path, name, expected=None):
    if expected:
        need(sha(path.read_bytes()) == expected, "fixed reader dependency " + name)
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


wire = load(HERE.parent / "rankn_i64_reduce/replay.py", "unary_independent_frame_decoder",
            "5de3a9369b4b5abe2d0c4b9e6eb29724be95adfa7247eb09a4b11bd65363fee4")


def key(desc, action):
    return (desc["dtype"], tuple(desc["shape"]), tuple(desc["strides"]), desc["offset"],
            desc["storage_elements"], desc["physical"], action)


def mathematical(desc, action):
    need(desc["dtype"] == 2 and action in (1, 2, 3, 4), "independent integer unary domain")
    raw = wire.logical(desc) if math.prod(desc["shape"]) else b""
    result = bytearray()
    for at in range(0, len(raw), 8):
        value = int.from_bytes(raw[at:at+8], "little", signed=True)
        output = -value if action == 1 else abs(value) if action == 2 else (value > 0)-(value < 0) if action == 3 else ~value
        result.extend((output & wire.MASK).to_bytes(8, "little"))
    return bytes(result)


def oracle(rows):
    results = {}
    for row in rows:
        source = dict(row["input"], physical=bytes.fromhex(row["input"]["physical_hex"]))
        for record in row["results"]:
            observed = None
            if record["status"] == "success":
                value = record["result"]
                need(value["shape"] == source["shape"] and value["dtype"] == "torch.int64"
                     and value["width"] == 8 and value["offset"] == 0, "actual unary dtype and shape")
                observed = dict(dtype=2, shape=value["shape"], strides=value["strides"], offset=0,
                    storage_elements=value["storage_bytes"]//8, physical=bytes.fromhex(value["physical_hex"]))
                logical = wire.logical(observed) if math.prod(observed["shape"]) else b""
                need(logical == bytes.fromhex(value["logical_hex"]) == mathematical(source, record["action"]),
                     "actual Torch output agrees with separate full-width integer arithmetic")
            k = key(source, record["action"])
            need(k not in results or results[k] == observed, "consistent repeated actual Torch recipe")
            results[k] = observed
    return results


class Reader(wire.Reader):
    def __init__(self, expected):
        super().__init__()
        self.expected = expected
        self.operations = 0

    def success(self, raw, commands, records):
        need(len(commands) == len(records), "one native result per command")
        previous = []
        for command, record in zip(commands, records):
            code, value, payload = record
            need(code == command[0], "native opcode order")
            if code == 157:
                handle = wire.resolve(command[3], previous)
                need(command[1] == 1 and command[2] in (1, 2, 3, 4) and not any(command[4:])
                     and handle in self.live, "valid single-source unary schema")
                expected = copy.deepcopy(self.expected[key(self.live[handle], command[2])])
                need(expected is not None and not payload and value not in self.live and value >> 24 & 255 == 1,
                     "fresh unary output agrees with actual reference acceptance")
                self.live[value] = self.fresh(expected)
                self.operations += 1
            else:
                normalized = list(command)
                if code == 147:
                    if command[2] in (1, 6):
                        wire.geometry(raw, command, len(commands), alias=command[2] == 6)
                        if command[2] == 1:
                            wire.payload(raw, command[5], command[6], len(commands))
                    if command[2] in (2, 3, 5, 6):
                        normalized[3] = wire.resolve(command[3], previous)
                super().success(raw, [normalized], [record])
            previous.append(value)

    def failure_status(self, raw, commands, address_limit=None):
        live, previous = copy.deepcopy(self.live), []
        for index, command in enumerate(commands):
            code, version, action = command[:3]
            if code == 157:
                if version != 1 or action not in (1, 2, 3, 4) or any(command[4:]):
                    return 7
                handle = wire.resolve(command[3], previous)
                if handle not in live:
                    return 1
                desc = live[handle]
                if desc["dtype"] != 2 or desc.get("requires_grad"):
                    return 7
                if address_limit is not None and math.prod(desc["shape"])*8 > address_limit:
                    return 3
                result = self.expected[key(desc, action)]
                if result is None:
                    return 2
                temporary = -(index+1)
                live[temporary] = copy.deepcopy(result)
                previous.append(temporary)
            elif code == 147 and action in (1, 6):
                desc = wire.geometry(raw, command, len(commands), alias=action == 6)
                if action == 1:
                    desc["physical"] = wire.payload(raw, command[5], command[6], len(commands))
                else:
                    source = wire.resolve(command[3], previous)
                    need(source in live, "valid alias prefix")
                    desc["physical"] = live[source]["physical"]
                temporary = -(index+1)
                live[temporary] = desc
                previous.append(temporary)
            elif code == 147 and action == 5:
                handle = wire.resolve(command[3], previous)
                need(handle in live, "valid release prefix")
                del live[handle]
                previous.append(1)
            else:
                raise AssertionError(("unrecognized failed-frame prefix", command))
        raise AssertionError("no independent first error found")


def replay(native_path, reference_path):
    reference_binder = load(HERE / "run.py", "unary_reference_binding_only")
    reference, rows = reference_binder.read_reference(reference_path)
    expected = oracle(rows)
    native = json.loads((native_path / "report.json").read_text())
    need(native["status"] == "PASS_RANKN_I64_UNARY_NATIVE" and native["full_matrix"]
         and native["cases"] == len(rows) == 1295 and native["unary_calls"] == 5180,
         "complete native population")
    need(native["identity"]["reference_observations_sha256"] == reference["observations_sha256"],
         "exact real reference bound to native run")
    results = [json.loads(line) for line in (native_path / "results.jsonl").read_text().splitlines()]
    need([r["id"] for r in results] == [r["input"]["id"] for r in rows]
         and all(r["status"] == "PASS" for r in results), "complete ordered native results")
    refs = {r["input"]["id"]: r for r in rows}
    observer = load(HERE.parent / "rankn_tensor/observer.py", "unary_independent_owner_decoder",
                    "59ef9fee5d6cede4f5a42c3bba69fd017d80c208f7037fdd6b4e4933dc244547")
    total = dict(frames=0, successful_operations=0, logical_reads=0, rejected_transactions=0,
                 rollback_bytes=0, readonly_bytes=0, physical_matrix_cases=0)
    seen = []
    for run in native["runs"]:
        directory = native_path / run["name"]
        requests = wire.split((directory / "transport/requests.frames.bin").read_bytes(), b"HTOWNR01")
        responses = wire.split((directory / "transport/responses.frames.bin").read_bytes(), b"HTOWNS01")
        transport = json.loads((directory / "transport/transport.json").read_text())
        observation = json.loads((directory / "observations.json").read_text())
        need(len(requests) == len(responses) == len(observation["frames"]) == transport["frames"] == run["frames"],
             "complete raw transport")
        need(transport["exit_code"] == run["exit_code"] == 0 and transport["responses_before_stdin_eof"]
             and transport["executable_sha256"] == native["identity"]["build"]["native_sha256"],
             "same actual native image and clean process EOF")
        need(len(transport["rows"]) == len(requests) and all(r["frame"] == i+1 and r["stdin_open"]
             for i, r in enumerate(transport["rows"])), "all responses received before stdin EOF")
        owners = {r["sha256"]: r for r in observation["owners"]}
        labels = {r["label"]: r for r in observation["owners"]}
        cache = {}

        def owner(digest):
            if digest not in cache:
                record = owners[digest]
                raw = gzip.decompress((directory / record["file"]).read_bytes())
                need(sha(raw) == digest and len(raw) == record["length"], "complete immutable Owner snapshot")
                cache[digest] = raw
            return cache[digest]

        for digest in owners:
            owner(digest)
        reader = Reader(expected)
        limit = None
        if run["name"] == "resources":
            limit = native["address_limit_bytes"]
            line = next(l for l in (directory / "child-limits.txt").read_text().splitlines() if l.startswith("Max address space"))
            need(limit == 48 << 20 and line.split()[-3:-1] == [str(limit)]*2, "recorded actual address-space limit")
        for index, (request, response, record) in enumerate(zip(requests, responses, observation["frames"])):
            need(record["frame"] == index+1 and record["request_sha256"] == sha(request)
                 and record["response_sha256"] == sha(response), "original frame hashes")
            commands, (status, outputs) = wire.request(request), wire.response(response)
            need(status == record["observed_status"] == record["expected_status"]
                 and len(commands) == record["commands"], "original status and command count")
            if status:
                need(reader.failure_status(request, commands, limit) == status, "independent first failure semantics")
                total["rejected_transactions"] += 1
            else:
                reader.success(request, commands, outputs)
                if run["name"].startswith("batch-") and record["label"].endswith("-create"):
                    case_id = record["label"][:-7]
                    desc = reader.live[outputs[0][1]]
                    row = refs[case_id]["input"]
                    need(all(desc[k] == row[k] for k in ("dtype", "shape", "strides", "offset", "storage_elements"))
                         and desc["physical"].hex() == row["physical_hex"], "native request equals actual Torch input")
                    seen.append(case_id)
            if record.get("rollback") or record.get("readonly"):
                before, after = labels[record["label"]+"-before"], labels[record["label"]+"-after"]
                need(owner(before["sha256"]) == owner(after["sha256"])
                     and before["length"] == after["length"] == record["owner_length"], "complete Owner unchanged")
                if record.get("rollback"):
                    need(status != 0 and before["pointer"] == after["pointer"], "failed frame preserves committed mapping")
                    total["rollback_bytes"] += record["owner_length"]
                else:
                    need(status == 0, "successful read-only frame")
                    total["readonly_bytes"] += record["owner_length"]
        need(not reader.live, "all native public tensors released")
        total["frames"] += len(requests)
        total["successful_operations"] += reader.operations
        total["logical_reads"] += reader.reads
        for record in observation["structural"]:
            reference_row = refs[record["id"]]
            before = observer.Memory(owner(record["before_owner_sha256"]))
            after = observer.Memory(owner(record["after_owner_sha256"]))
            handle = record["input_handle"]
            need(wire.owned_regions(before, handle) == wire.owned_regions(after, handle),
                 "archived complete source owned bytes unchanged")
            success = [r for r in reference_row["results"] if r["status"] == "success"]
            need(len(record["output_handles"]) == len(success), "complete archived successful output population")
            for output, result in zip(record["output_handles"], success):
                tensor = after.tensor(output)
                for field in ("shape", "strides", "physical_hex", "logical_hex", "storage_bytes"):
                    need(tensor[field] == result["result"][field], "archived exact output " + field)
            final = observer.Memory(owner(record["released_owner_sha256"]))
            need(final.live_tensor_count() == 0 and not final.geometry_holds(), "archived complete cleanup")
            total["physical_matrix_cases"] += 1
    need(seen == [r["input"]["id"] for r in rows], "every actual reference input appears in original native frames")
    need(total["frames"] == native["frames"] and total["rollback_bytes"] == native["rollback_bytes"]
         and total["readonly_bytes"] == native["readonly_bytes"], "all original execution totals agree")
    need(total["successful_operations"] == reference["successes"] + 9, "main successes plus four alias, one same-frame and four recovery results")
    return dict(status="PASS_INDEPENDENT_RANKN_I64_UNARY_REPLAY", **total,
                reference_cases=len(rows), reference_calls=reference["calls"],
                native_report_sha256=sha((native_path / "report.json").read_bytes()),
                reference_observations_sha256=reference["observations_sha256"],
                replay_source_sha256=sha(Path(__file__).read_bytes()),
                runtime_executed_here=False, original_native_execution_verified=True,
                full_pytorch_rewrite_complete=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = replay(args.native, args.reference)
    args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
