#!/usr/bin/env python3
"""Independent recorded-frame replay; never executes or interprets HIA."""
import argparse
import copy
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path
import struct

WIDTH = {0: 4, 1: 1, 2: 8, 4: 8, 5: 2, 6: 2}
MASK = (1 << 64)-1


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def split(raw, magic):
    result, offset = [], 0
    while offset < len(raw):
        need(offset+16 <= len(raw), "complete outer frame header")
        observed, size = struct.unpack_from("<8sQ", raw, offset)
        need(observed == magic and 32 <= size <= 1 << 20, "bounded native frame")
        offset += 16
        need(offset+size <= len(raw), "complete outer frame body")
        result.append(raw[offset:offset+size])
        offset += size
    need(offset == len(raw), "no trailing bytes")
    return result


def request(raw):
    magic, count, size, reserved = struct.unpack_from("<8s3Q", raw)
    need(magic == b"HTORCH03" and size == len(raw) and reserved == 0 and 32+64*count <= size,
         "complete v3 request table")
    return [struct.unpack_from("<8Q", raw, 32+64*i) for i in range(count)]


def response(raw):
    magic, version, count, status = struct.unpack_from("<8s3Q", raw)
    need(magic == b"HTORSP03" and version == 3, "v3 response identity")
    if status:
        need(count == 0 and len(raw) == 32, "failed transaction publishes no prefix")
        return status, []
    result, offset = [], 32
    for _ in range(count):
        need(offset+32 <= len(raw), "complete result header")
        code, error, value, size = struct.unpack_from("<4Q", raw, offset)
        offset += 32
        need(error == 0 and offset+size <= len(raw), "complete successful record")
        result.append((code, value, raw[offset:offset+size]))
        offset += size
    need(offset == len(raw), "exact response extent")
    return 0, result


def payload(raw, offset, length, count):
    need(offset % 8 == 0 and offset >= 32+64*count and 0 <= length <= len(raw)-offset,
         "bounded payload outside commands")
    return raw[offset:offset+length]


def geometry(raw, command, count, alias=False):
    offset, size = (command[4], command[5]) if alias else (command[3], command[4])
    data = payload(raw, offset, size, count)
    need(len(data) >= 32 and len(data) % 8 == 0, "complete geometry words")
    q = struct.unpack("<"+"Q"*(len(data)//8), data)
    dtype, rank, start, elements = q[:4]
    need(dtype in WIDTH and rank <= 64 and len(q) == 4+2*rank, "geometry extent")
    return dict(dtype=dtype, shape=list(q[4:4+rank]), strides=list(q[4+rank:]),
                offset=start, storage_elements=elements)


def logical(desc):
    raw, width = desc["physical"], WIDTH[desc["dtype"]]
    result = bytearray()
    for coordinate in itertools.product(*(range(n) for n in desc["shape"])):
        index = desc["offset"] + sum(a*b for a, b in zip(coordinate, desc["strides"]))
        offset = index*width
        need(0 <= offset <= len(raw)-width, "independent logical address inside Storage")
        result.extend(raw[offset:offset+width])
    return bytes(result)


def signed(word):
    return word - (1 << 64) if word & (1 << 63) else word


def c_strides(shape):
    result, step = [0] * len(shape), 1
    for axis in reversed(range(len(shape))):
        result[axis] = step
        step *= max(shape[axis], 1)
    return result


def reduced(desc, action, dimension, keepdim):
    """Independent Cartesian-coordinate arithmetic, not runtime indexing."""
    need(desc["dtype"] == 2 and action in (1, 2, 3, 4), "I64 domain")
    shape = desc["shape"]
    rank = len(shape)
    width = max(rank, 1)
    if dimension < -width or dimension >= width:
        return None
    axis = dimension % width
    extent = shape[axis] if rank else 1
    if extent == 0 and action in (3, 4):
        return None
    result_shape = list(shape)
    if rank:
        if keepdim:
            result_shape[axis] = 1
        else:
            del result_shape[axis]
    output = bytearray()
    for coordinate in itertools.product(*(range(n) for n in result_shape)):
        input_coordinate = list(coordinate)
        if rank and not keepdim:
            input_coordinate.insert(axis, 0)
        values = []
        for position in range(extent):
            if rank:
                input_coordinate[axis] = position
            address = desc["offset"] + sum(a*b for a, b in zip(input_coordinate, desc["strides"]))
            start = address * 8
            need(0 <= start <= len(desc["physical"]) - 8, "independent reduction address")
            values.append(int.from_bytes(desc["physical"][start:start+8], "little", signed=True))
        value = (sum(values) if action == 1 else math.prod(values) if action == 2
                 else min(values) if action == 3 else max(values))
        output.extend((value & MASK).to_bytes(8, "little"))
    return dict(dtype=2, shape=result_shape, strides=c_strides(result_shape), offset=0,
                storage_elements=math.prod(result_shape), physical=bytes(output))


def resolve(token, previous):
    if token >> 24 == 254:
        index = token & 0xffffff
        return previous[index-1] if 0 < index <= len(previous) else 0
    return token


class Reader:
    def __init__(self):
        self.live = {}
        self.groups = 0
        self.reductions = self.reads = self.creates = self.aliases = self.releases = 0

    def fresh(self, desc):
        self.groups += 1
        desc["group"] = self.groups
        return desc

    def failure_status(self, raw, commands):
        live, previous = copy.deepcopy(self.live), []
        for index, command in enumerate(commands):
            code, version, action = command[:3]
            if code == 151:
                if version != 1 or action not in (1, 2, 3, 4) or command[5] not in (0, 1) or any(command[6:]):
                    return 7
                handle = resolve(command[3], previous)
                if handle not in live:
                    return 1
                desc = live[handle]
                if desc["dtype"] != 2 or desc.get("requires_grad", False):
                    return 7
                value = reduced(desc, action, signed(command[4]), command[5])
                if value is None:
                    return 2
                temporary = -(index+1)
                live[temporary] = value
                previous.append(temporary)
            elif code == 147 and action in (1, 6):
                desc = geometry(raw, command, len(commands), alias=action == 6)
                if action == 1:
                    desc["physical"] = payload(raw, command[5], command[6], len(commands))
                else:
                    handle = resolve(command[3], previous)
                    need(handle in live, "valid alias prefix")
                    desc["physical"] = live[handle]["physical"]
                temporary = -(index+1)
                live[temporary] = desc
                previous.append(temporary)
            elif code == 147 and action == 5:
                handle = resolve(command[3], previous)
                need(handle in live, "valid release prefix")
                del live[handle]
                previous.append(1)
            elif code == 12:
                handle = resolve(command[1], previous)
                need(handle in live and live[handle]["dtype"] == 0, "valid legacy mutation prefix")
                previous.append(handle)
            else:
                raise AssertionError(("unrecognized failed-frame prefix", command))
        raise AssertionError("no independently identified failing command")

    def success(self, raw, commands, results):
        need(len(commands) == len(results), "one result per successful command")
        previous = []
        for command, (code, value, data) in zip(commands, results):
            need(code == command[0], "successful opcode order")
            if code == 147:
                action = command[2]
                need(command[1] == 1, "Tensor protocol version")
                if action in (1, 6):
                    desc = geometry(raw, command, len(commands), alias=action == 6)
                    if action == 1:
                        desc["physical"] = payload(raw, command[5], command[6], len(commands))
                        self.fresh(desc)
                        self.creates += 1
                    else:
                        source = self.live[resolve(command[3], previous)]
                        need(desc["dtype"] == source["dtype"] and desc["storage_elements"] == source["storage_elements"],
                             "alias physical dtype and extent")
                        desc.update(physical=source["physical"], group=source["group"])
                        self.aliases += 1
                    need(not data and value not in self.live and value >> 24 & 255 == 1,
                         "real fresh Tensor result")
                    need(len(desc["physical"]) == desc["storage_elements"]*WIDTH[desc["dtype"]], "physical byte length")
                    self.live[value] = desc
                elif action in (2, 3):
                    handle = resolve(command[3], previous)
                    desc = self.live[handle]
                    need(value == handle, "query/read input handle")
                    if action == 3:
                        need(data == logical(desc), "native bytes equal independent enumeration")
                        self.reads += 1
                    else:
                        rank = len(desc["shape"])
                        need(len(data) == (14+rank*2)*8, "query payload extent")
                        q = struct.unpack("<"+"Q"*(len(data)//8), data)
                        need(q[:6] == (1, desc["dtype"], rank, math.prod(desc["shape"]), desc["offset"], desc["storage_elements"])
                             and q[8:12] == (0, 0, 0, 0)
                             and list(q[14:14+rank]) == desc["shape"] and list(q[14+rank:]) == desc["strides"],
                             "public geometry and noAD/version fields")
                        need((q[12] == q[13] == 0) if rank <= 4 else q[12] >> 24 & 255 == 6 and q[13] == 64+16*rank,
                             "geometry ownership schema")
                        for other in self.live.values():
                            if "storage" in other:
                                need((q[6] == other["storage"]) == (desc["group"] == other["group"])
                                     and (q[7] == other["version"]) == (desc["group"] == other["group"]),
                                     "only aliases share Storage and Version")
                        desc.update(storage=q[6], version=q[7])
                elif action == 5:
                    handle = resolve(command[3], previous)
                    need(handle in self.live and value == 1 and not data, "public owner release")
                    del self.live[handle]
                    self.releases += 1
                else:
                    raise AssertionError(("unexpected 147 action", action))
            elif code == 151:
                handle = resolve(command[3], previous)
                need(command[1] == 1 and command[5] in (0, 1) and not any(command[6:]) and handle in self.live, "valid 151 input/schema")
                expected = reduced(self.live[handle], command[2], signed(command[4]), command[5])
                need(expected is not None and value not in self.live and value >> 24 & 255 == 1 and not data,
                     "independent dimension reduction result")
                self.live[value] = self.fresh(expected)
                self.reductions += 1
            elif code == 1:
                rank, requires = command[1:3]
                shape = list(command[3:3+rank])
                stride, step = [0]*rank, 1
                for i in reversed(range(rank)):
                    stride[i], step = step, step*shape[i]
                offset = command[7]
                physical = raw[offset:offset+4*math.prod(shape)]
                self.live[value] = self.fresh(dict(dtype=0, shape=shape, strides=stride, offset=0,
                    storage_elements=math.prod(shape), physical=physical, requires_grad=bool(requires)))
            else:
                raise AssertionError(("unexpected successful opcode", code))
            previous.append(value)


def owned_regions(memory, token):
    public = memory.row(1, token)
    node = memory.node(public[6])
    storage, data = memory.storage(node[27])
    answer = [public, node, storage, data, memory.row(3, node[28])]
    if node[0] > 4:
        hold = memory.row(6, node[13])
        geometry_storage, geometry_bytes = memory.storage(hold[2])
        answer += [hold, geometry_storage, geometry_bytes]
    return answer


def check_snapshot(desc, expected):
    need(desc["dtype"] == 2 and expected["dtype"] == "torch.int64"
         and desc["shape"] == expected["shape"] and desc["strides"] == expected["strides"]
         and desc["offset"] == expected["offset"]
         and desc["storage_elements"] * 8 == expected["storage_bytes"]
         and desc["physical"].hex() == expected["physical_hex"]
         and logical(desc).hex() == expected["logical_hex"],
         "independent math and metadata equal actual Torch")


def reference_rows(root):
    raw = (root / "observations.jsonl").read_bytes()
    report = json.loads((root / "report.json").read_text())
    process = json.loads((root / "process.json").read_text())
    stdout, stderr = (root / "process.stdout").read_bytes(), (root / "process.stderr").read_bytes()
    need(report["status"] == "PASS_RANKN_I64_DIM_REDUCE_PINNED_TORCH_REFERENCE"
         and report["observations_sha256"] == sha(raw) and report["cases"] == 1334
         and report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", "fixed actual Torch observations")
    need(process["exit_code"] == 0 and process["stdout_bytes"] == len(stdout)
         and process["stderr_bytes"] == len(stderr) == 0 and json.loads(stdout.splitlines()[-1]) == report,
         "original successful reference process")
    rows = [json.loads(line) for line in raw.splitlines()]
    counts = dict(successes=0, empty_axis_errors=0, invalid_axis_errors=0)
    for row in rows:
        desc = dict(row["input"], physical=bytes.fromhex(row["input"]["physical_hex"]))
        check_snapshot(desc, row["source"])
        for result in row["reductions"] + row["invalid_axes"]:
            expected = reduced(desc, result["action"], result["dim"], result["keepdim"])
            need(result["dim_bits"] == result["dim"] & MASK, "signed dim encoding")
            if expected is None:
                need(result["status"] == "error" and result["exception_type"] in ("RuntimeError", "IndexError"),
                     "actual Torch dimension/empty-axis exception")
                counts["invalid_axis_errors" if result["error_class"] == "invalid-axis" else "empty_axis_errors"] += 1
            else:
                need(result["status"] == "success", "successful actual Torch dimension reduction")
                check_snapshot(expected, result["result"])
                counts["successes"] += 1
    need(all(report[key] == value for key, value in counts.items())
         and counts == dict(successes=107776, empty_axis_errors=592, invalid_axis_errors=480),
         "all independently checked reference totals")
    return rows, report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    native = json.loads((args.native / "report.json").read_text())
    need(native["status"] == "PASS_RANKN_I64_DIM_REDUCE_NATIVE_TORCH_AND_LIFECYCLE"
         and native["full_matrix"] and native["cases"] == 1334 and native["native_executed"], "complete actual native result")
    refs, reference = reference_rows(args.reference)
    need(reference["observations_sha256"] == native["identity"]["reference"]["observations_sha256"], "native binds exact Torch output")
    ref_by_id = {row["input"]["id"]: row for row in refs}
    result_rows = [json.loads(line) for line in (args.native / "results.jsonl").read_text().splitlines()]
    need([row["id"] for row in result_rows] == [row["input"]["id"] for row in refs], "all native cases and order")
    for row in result_rows:
        case = ref_by_id[row["id"]]
        need(row["status"] == "PASS" and row["input_regions_before_sha256"] == row["input_regions_after_sha256"],
             "recorded complete input-region equality")
        expected = [r for r in case["reductions"] if r["status"] == "success"]
        need(len(row["outputs"]) == len(expected) == row["successful_calls"], "all result records")
        for out, target in zip(row["outputs"], expected):
            need(all(out[key] == target[key] for key in ("action", "dim", "keepdim"))
                 and out["logical_hex"] == target["result"]["logical_hex"], "all recorded output values and selections")
    observer_path = Path(__file__).resolve().parents[1] / "rankn_tensor/observer.py"
    need(sha(observer_path.read_bytes()) == native["identity"]["reused_sources"]["tests/rankn_tensor/observer.py"],
         "fixed physical Owner decoder")
    spec = importlib.util.spec_from_file_location("dim_replay_owner_decoder", observer_path)
    observer = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(observer)
    totals = dict(frames=0, successful_reductions=0, reads=0, rejected_transactions=0, readonly_transactions=0,
                  rollback_bytes=0, readonly_bytes=0, structural_numeric_batches=0,
                  structural_matrix_cases=0, structural_lifecycles=0, native_request_bytes=0, native_response_bytes=0)
    seen_ids = []
    seen_reductions = {row["input"]["id"]: [] for row in refs}
    seen_refusals = {row["input"]["id"]: [] for row in refs}
    for run in native["runs"]:
        directory = args.native / run["name"]
        raw_requests = (directory / "transport/requests.frames.bin").read_bytes()
        raw_responses = (directory / "transport/responses.frames.bin").read_bytes()
        totals["native_request_bytes"] += len(raw_requests)
        totals["native_response_bytes"] += len(raw_responses)
        requests, responses = split(raw_requests, b"HTOWNR01"), split(raw_responses, b"HTOWNS01")
        transport = json.loads((directory / "transport/transport.json").read_text())
        observations = json.loads((directory / "observations.json").read_text())
        need(len(requests) == len(responses) == len(observations["frames"]) == transport["frames"] == run["frames"],
             "all original request/response frames")
        need(transport["exit_code"] == run["exit_code"] == 0 and transport["responses_before_stdin_eof"]
             and transport["executable_sha256"] == native["identity"]["build"]["native_sha256"], "exact image and clean native process exit")
        need(len(transport["rows"]) == len(requests)
             and all(row["stdin_open"] and row["frame"] == i + 1 for i, row in enumerate(transport["rows"])),
             "responses occurred before stdin EOF")
        owner_by_label = {row["label"]: row for row in observations["owners"]}
        owner_by_hash = {row["sha256"]: row for row in observations["owners"]}
        cache = {}

        def owner(digest):
            if digest not in cache:
                record = owner_by_hash[digest]
                raw = gzip.decompress((directory / record["file"]).read_bytes())
                need(sha(raw) == digest and len(raw) == record["length"], "complete original physical Owner")
                cache[digest] = raw
            return cache[digest]

        for record in observations["owners"]:
            owner(record["sha256"])
        reader = Reader()
        for index, (req, res, row) in enumerate(zip(requests, responses, observations["frames"])):
            need(row["frame"] == index + 1 and sha(req) == row["request_sha256"] and sha(res) == row["response_sha256"],
                 "raw frame hashes and sequence")
            commands = request(req)
            status, records = response(res)
            need(status == row["observed_status"] == row["expected_status"] and len(commands) == row["commands"], "actual frame result")
            if status:
                need(reader.failure_status(req, commands) == status, "independently derived first failure status")
                totals["rejected_transactions"] += 1
            else:
                reader.success(req, commands, records)
                if run["name"].startswith("batch-") and row["label"].endswith("-create"):
                    case_id = row["label"][:-7]
                    expected = ref_by_id[case_id]["input"]
                    observed = reader.live[records[0][1]]
                    need(all(observed[field] == expected[field] for field in ("dtype", "shape", "strides", "offset", "storage_elements"))
                         and observed["physical"].hex() == expected["physical_hex"], "actual request equals exact Torch recipe")
                    seen_ids.append(case_id)
            if run["name"].startswith("batch-"):
                if "-reductions-" in row["label"] and not row["label"].endswith("-release"):
                    case_id = row["label"].rsplit("-reductions-", 1)[0]
                    seen_reductions[case_id] += [(c[2], signed(c[4]), bool(c[5])) for c in commands if c[0] == 151]
                elif "-refusal-" in row["label"]:
                    case_id = row["label"].rsplit("-refusal-", 1)[0]
                    need(len(commands) == 1 and commands[0][0] == 151 and status == 2, "matrix refusal selection")
                    c = commands[0]
                    seen_refusals[case_id].append((c[2], signed(c[4]), bool(c[5])))
            if row.get("rollback") or row.get("readonly"):
                before = owner_by_label[row["label"] + "-before"]
                after = owner_by_label[row["label"] + "-after"]
                need(owner(before["sha256"]) == owner(after["sha256"])
                     and before["length"] == after["length"] == row["owner_length"], "full committed Owner unchanged")
                if row.get("rollback"):
                    need(before["pointer"] == after["pointer"] and status != 0, "failure retains exact committed Owner")
                    totals["rollback_bytes"] += before["length"]
                else:
                    need(status == 0, "readonly request succeeded")
                    totals["readonly_transactions"] += 1
                    totals["readonly_bytes"] += before["length"]
        need(not reader.live, "every public Tensor released at native process end")
        totals["frames"] += len(requests)
        totals["successful_reductions"] += reader.reductions
        totals["reads"] += reader.reads
        for record in observations["structural"]:
            kind = record["kind"]
            if kind == "numeric-batch":
                case = ref_by_id[record["id"]]
                before = observer.Memory(owner(record["before_owner_sha256"]))
                after = observer.Memory(owner(record["after_owner_sha256"]))
                need(owned_regions(before, record["input_handle"]) == owned_regions(after, record["input_handle"]),
                     "archived input-owned bytes unchanged")
                need(after.tensor(record["input_handle"])["physical_hex"] == case["input"]["physical_hex"], "archived entire input data")
                targets = [r for r in case["reductions"] if r["status"] == "success"]
                offset, count = record["reduction_start"], record["reduction_count"]
                need(len(record["output_handles"]) == count, "structural batch extent")
                for handle, expected in zip(record["output_handles"], targets[offset:offset + count]):
                    tensor = after.tensor(handle)
                    need(all(tensor[key] == expected["result"][key] for key in ("shape", "strides", "physical_hex", "logical_hex")),
                         "archived output physical bytes and geometry")
                totals["structural_numeric_batches"] += 1
                continue
            elif kind == "numeric-cleanup":
                final = observer.Memory(owner(record["released_owner_sha256"]))
                totals["structural_matrix_cases"] += 1
            else:
                need(kind == "lifecycle", "recognized structural record")
                case = ref_by_id[record["id"][len("lifetime-"):]]
                before = observer.Memory(owner(record["before_owner_sha256"]))
                first = observer.Memory(owner(record["first_owner_sha256"]))
                for handle in record["input_handles"]:
                    need(owned_regions(before, handle) == owned_regions(first, handle), "aliased input owned regions unchanged")
                a, b = [before.tensor(h) for h in record["input_handles"]]
                need(a["storage"] == b["storage"] and a["version_handle"] == b["version_handle"], "actual input alias identity")
                if a["rank"] > 4:
                    need(a["geometry_hold"] != b["geometry_hold"], "separate alias geometry owners")
                alias_before = observer.Memory(owner(record["alias_before_owner_sha256"]))
                second = observer.Memory(owner(record["second_owner_sha256"]))
                alias = record["input_handles"][1]
                need(owned_regions(alias_before, alias) == owned_regions(second, alias), "last alias remains unchanged")
                targets = [r for r in case["reductions"] if r["status"] == "success"][:8]
                output_tensors = [second.tensor(h) for h in record["output_handles"]]
                need(len(output_tensors) == 16, "all lifecycle outputs")
                for index, tensor in enumerate(output_tensors):
                    need(all(tensor[key] == targets[index % 8]["result"][key]
                             for key in ("shape", "strides", "physical_hex", "logical_hex")), "all lifecycle result values and geometry")
                for field in ("token", "storage", "version_handle"):
                    need(len({tensor[field] for tensor in output_tensors}) == 16
                         and b[field] not in {tensor[field] for tensor in output_tensors}, "independent result ownership")
                final = observer.Memory(owner(record["released_owner_sha256"]))
                totals["structural_lifecycles"] += 1
            need(final.live_tensor_count() == 0 and not final.geometry_holds(), "all archived public and geometry owners released")
    need(seen_ids == [r["input"]["id"] for r in refs], "every reference input in original native streams")
    for case_id, row in ref_by_id.items():
        def requests_of(items):
            return [(r["action"], r["dim"], r["keepdim"]) for r in items]
        need(seen_reductions[case_id] == requests_of([r for r in row["reductions"] if r["status"] == "success"]),
             (case_id, "every original successful reference selection appears in native requests"))
        need(seen_refusals[case_id] == requests_of([r for r in row["reductions"] if r["status"] == "error"] + row["invalid_axes"]),
             (case_id, "every original refused reference selection appears in native requests"))
    need(totals["frames"] == native["frames"] and totals["successful_reductions"] == 107776 + 7 * 16
         and totals["rollback_bytes"] == native["rollback_bytes"] and totals["readonly_bytes"] == native["readonly_bytes"]
         and totals["structural_matrix_cases"] == totals["structural_lifecycles"] == 7, "complete independent totals")
    report = dict(status="PASS_INDEPENDENT_RANKN_I64_DIM_REDUCE_EVIDENCE_REPLAY", **totals,
                  native_processes=len(native["runs"]), native_cases=1334, torch_reduction_calls=108368,
                  torch_invalid_axis_calls=480, native_report_sha256=sha((args.native / "report.json").read_bytes()),
                  torch_observations_sha256=reference["observations_sha256"],
                  replay_source_sha256=sha(Path(__file__).read_bytes()), runtime_executed_here=False,
                  original_native_execution_verified=True, original_reference_execution_verified=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()


