#!/usr/bin/env python3
"""Independent physical replay of recovered signed32-to-Bool comparisons, with every original Owner predicate."""
import argparse
import copy
import gzip
import hashlib
import importlib.util
import itertools
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def load(path, name, digest):
    need(sha(path.read_bytes()) == digest, (name, "fixed independent reader dependency"))
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


wire = load(HERE.parent / "rankn_int32_binary_v1/wire.py", "independent_old_frame_decoder",
            "36c7c59dcd4dd5620e10564004a9642916bb5a1d0a4a128d0a5fdaadf70b3d6d")


def c_strides(shape):
    result, step = [0]*len(shape), 1
    for axis in reversed(range(len(shape))):
        result[axis] = step
        step *= max(shape[axis], 1)
    return result


def broadcast_shape(left, right):
    rank = max(len(left), len(right))
    left, right = [1]*(rank-len(left))+left, [1]*(rank-len(right))+right
    result = []
    for a, b in zip(left, right):
        if a == b:
            result.append(a)
        elif a == 1:
            result.append(b)
        elif b == 1:
            result.append(a)
        else:
            return None
    return result


def binary(left, right, action):
    need(left["dtype"] == right["dtype"] == 7 and action in (1, 2, 3, 4, 5, 6), "Int32 comparison domain")
    shape = broadcast_shape(left["shape"], right["shape"])
    if shape is None:
        return None
    raw = bytearray()
    for coordinates in itertools.product(*(range(n) for n in shape)):
        values = []
        for desc in (left, right):
            lead = len(shape)-len(desc["shape"])
            offset = desc["offset"]
            for axis, (size, stride) in enumerate(zip(desc["shape"], desc["strides"])):
                offset += (0 if size == 1 else coordinates[lead+axis])*stride
            at = offset*4
            need(0 <= at <= len(desc["physical"])-4, "independent broadcast address inside source Storage")
            values.append(int.from_bytes(desc["physical"][at:at+4], "little", signed=True))
        a, b = values
        value = (a == b, a != b, a < b, a <= b, a > b, a >= b)[action-1]
        raw.append(int(value))
    return dict(dtype=1, shape=shape, strides=c_strides(shape), offset=0,
                storage_elements=math.prod(shape), physical=bytes(raw))


def operand_key(desc):
    return (desc["dtype"], tuple(desc["shape"]), tuple(desc["strides"]),
            desc["offset"], desc["storage_elements"], desc["physical"])


def oracle_key(left, right, action):
    return operand_key(left), operand_key(right), action


def default_oracle(rows):
    values = {}
    for row in rows:
        left, right = [dict(row["input"][side], physical=bytes.fromhex(row["input"][side]["physical_hex"]))
                       for side in ("left", "right")]
        for record in row["results"]:
            if record["status"] != "success":
                continue
            observed = record["default"]
            physical = bytes.fromhex(observed["physical_hex"])
            desc = dict(dtype=1, shape=observed["shape"], strides=observed["strides"],
                        offset=observed["offset"], storage_elements=len(physical), physical=physical)
            key = oracle_key(left, right, record["action"])
            need(key not in values or values[key] == desc, "identical real Torch input pairs have identical default results")
            values[key] = desc
    return values


class Reader(wire.Reader):
    def __init__(self, oracle):
        super().__init__()
        self.operations = 0
        self.oracle = oracle

    def success(self, raw, commands, records):
        need(len(commands) == len(records), "one result per native command")
        previous = []
        for command, record in zip(commands, records):
            code, value, data = record
            need(code == command[0], "exact result opcode order")
            if code == 153:
                left, right = [wire.resolve(token, previous) for token in command[3:5]]
                need(command[1] == 1 and not any(command[5:]) and left in self.live and right in self.live,
                     "valid binary command schema and handles")
                mathematical = binary(self.live[left], self.live[right], command[2])
                expected = copy.deepcopy(self.oracle[oracle_key(self.live[left], self.live[right], command[2])])
                need(wire.logical(expected) == mathematical["physical"], "actual Torch default output agrees with independent arithmetic")
                need(expected is not None and value not in self.live and value >> 24 & 255 == 1 and not data,
                     "fresh actual binary Tensor result")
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
            if code == 153:
                if version != 1 or action not in (1, 2, 3, 4, 5, 6) or any(command[5:]):
                    return 7
                left, right = [wire.resolve(token, previous) for token in command[3:5]]
                if left not in live or right not in live:
                    return 1
                a, b = live[left], live[right]
                if a["dtype"] != 7 or b["dtype"] != 7 or a.get("requires_grad") or b.get("requires_grad"):
                    return 7
                shape = broadcast_shape(a["shape"], b["shape"])
                if shape is None:
                    return 2
                if address_limit is not None and math.prod(shape) > address_limit:
                    return 3
                temporary = -(index+1)
                live[temporary] = binary(a, b, action)
                previous.append(temporary)
            elif code == 147 and action in (1, 6):
                desc = wire.geometry(raw, command, len(commands), alias=action == 6)
                if action == 1:
                    desc["physical"] = wire.payload(raw, command[5], command[6], len(commands))
                else:
                    handle = wire.resolve(command[3], previous)
                    need(handle in live, "valid alias transaction prefix")
                    desc["physical"] = live[handle]["physical"]
                temporary = -(index+1)
                live[temporary] = desc
                previous.append(temporary)
            elif code == 147 and action == 5:
                handle = wire.resolve(command[3], previous)
                need(handle in live, "valid release transaction prefix")
                del live[handle]
                previous.append(1)
            elif code == 12:
                handle = wire.resolve(command[1], previous)
                need(handle in live and live[handle]["dtype"] == 0, "valid legacy mutation prefix")
                previous.append(handle)
            else:
                raise AssertionError(("unrecognized failed transaction prefix", command))
        raise AssertionError("no independent failing command identified")


def reference_rows(root):
    raw = (root / "observations.jsonl").read_bytes()
    report = json.loads((root / "report.json").read_text())
    process = json.loads((root / "process.json").read_text())
    stdout, stderr = (root / "process.stdout").read_bytes(), (root / "process.stderr").read_bytes()
    need(report["status"] == "PASS_RANKN_INT32_COMPARE_PINNED_TORCH_REFERENCE"
         and report["observations_sha256"] == sha(raw) and report["cases"] == 2569
         and report["torch_version"] == "2.15.0+cpu"
         and report["torch_git"] == "d0f2af8b66b20da4baa50644c0cd3f887a2eae2e", "fixed actual Torch observations")
    need(process["exit_code"] == 0 and process["stdout_bytes"] == len(stdout)
         and process["stderr_bytes"] == len(stderr) == 0 and json.loads(stdout.splitlines()[-1]) == report,
         "original successful Torch process and complete streams")
    for name, digest in report["sources"].items():
        need(sha((HERE / name).read_bytes()) == digest, (name, "actual reference source identity"))
    need(process["collector_sha256"] == sha((HERE / "collect_reference.py").read_bytes()), "actual reference collector")
    provenance = json.loads((root / "provenance.json").read_text())
    need(provenance["observations_sha256"] == sha(raw)
         and provenance["process_sha256"] == sha((root / "process.json").read_bytes()), "original reference transfer binding")
    recipes = load(HERE / "cases.py", "independent_comparison_recipes", report["sources"]["cases.py"])
    rows = [json.loads(line) for line in raw.splitlines()]
    need([r["input"] for r in rows] == recipes.cases()
         and recipes.digest(recipes.cases()) == report["cases_sha256"], "every original input recipe, exactly once in order")
    differences = successes = errors = 0
    for row in rows:
        left, right = [dict(row["input"][side], physical=bytes.fromhex(row["input"][side]["physical_hex"]))
                       for side in ("left", "right")]
        for side, desc in (("left", left), ("right", right)):
            need(wire.logical(desc).hex() == row[side]["logical_hex"], "independent reference source addresses")
        need([r["action"] for r in row["results"]] == list(range(1, 7)), "every comparison in fixed order")
        for result in row["results"]:
            expected = binary(left, right, result["action"])
            if expected is None:
                need(result["status"] == "error" and result["exception_type"] == "RuntimeError", "actual broadcast exception")
                errors += 1
                continue
            need(result["status"] == "success", "actual successful comparison result")
            observed = result["default"]
            original = dict(observed, dtype=1, physical=bytes.fromhex(observed["physical_hex"]))
            need(observed["dtype"] == "torch.bool" and observed["width"] == 1
                 and observed["storage_bytes"] == observed["numel"] == math.prod(expected["shape"])
                 and observed["offset"] == 0 and observed["shape"] == expected["shape"], "fresh Bool result extent")
            need(wire.logical(original) == expected["physical"] == bytes.fromhex(observed["logical_hex"]),
                 "actual default-layout Bool values agree with independent signed Cartesian comparison")
            differs = observed["strides"] != expected["strides"]
            need(differs == result["default_strides_differ_from_contract"], "default-versus-contiguous stride observation")
            differences += int(differs)
            successes += 1
    need((successes, errors) == (15030, 384) and differences == report["default_stride_differences"],
         "all original2566 plus three complete signed32 Cartesian inputs; exact actual Torch layout totals")
    return rows, report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    native = json.loads((args.native / "report.json").read_text())
    need(native["status"] == "PASS_RANKN_INT32_COMPARE_NATIVE_TORCH_AND_LIFECYCLE" and native["cases"] == 2569
         and native["full_matrix"] and native["native_executed"], "complete actual native result")
    refs, reference = reference_rows(args.reference)
    need(reference["observations_sha256"] == native["identity"]["reference"]["observations_sha256"], "native binds original reference")
    ref_by_id = {row["input"]["id"]: row for row in refs}
    oracle = default_oracle(refs)
    results = [json.loads(line) for line in (args.native / "results.jsonl").read_text().splitlines()]
    need([r["id"] for r in results] == [r["input"]["id"] for r in refs], "complete case order")
    need(all(r["status"] == "PASS" and r["input_regions_before_sha256"] == r["input_regions_after_sha256"] for r in results),
         "recorded live comparisons of every input-owned region")
    observer = load(HERE.parent / "rankn_int32_logical_v1/observer.py", "independent_physical_owner_decoder",
                    "b3c2e3b6467041e9dd5985f0a469ba040efdbbdec19388a62fc0f6ddea6a3024")
    totals = dict(frames=0, successful_operations=0, logical_reads=0, rejected_transactions=0,
                  readonly_transactions=0, rollback_bytes=0, readonly_bytes=0,
                  physical_matrix_cases=0, physical_lifecycles=0)
    seen_ids = []
    for run in native["runs"]:
        directory = args.native / run["name"]
        requests = wire.split((directory / "transport/requests.frames.bin").read_bytes(), b"HTOWNR01")
        responses = wire.split((directory / "transport/responses.frames.bin").read_bytes(), b"HTOWNS01")
        transport = json.loads((directory / "transport/transport.json").read_text())
        observations = json.loads((directory / "observations.json").read_text())
        need(len(requests) == len(responses) == len(observations["frames"]) == transport["frames"] == run["frames"], "all raw frames present")
        need(transport["exit_code"] == run["exit_code"] == 0 and transport["responses_before_stdin_eof"]
             and transport["executable_sha256"] == native["identity"]["build"]["native_sha256"], "exact executed ELF and clean EOF/exit")
        need(len(transport["rows"]) == len(requests)
             and all(r["frame"] == i+1 and r["stdin_open"] for i, r in enumerate(transport["rows"])), "responses before stdin EOF")
        by_label = {r["label"]: r for r in observations["owners"]}
        by_hash = {r["sha256"]: r for r in observations["owners"]}
        cache = {}

        def owner(digest):
            if digest not in cache:
                row = by_hash[digest]
                raw = gzip.decompress((directory / row["file"]).read_bytes())
                need(sha(raw) == digest and len(raw) == row["length"], "complete original Owner bytes")
                cache[digest] = raw
            return cache[digest]

        for row in observations["owners"]:
            owner(row["sha256"])
        reader = Reader(oracle)
        address_limit = None
        if run["name"] == "resource-failure":
            address_limit = native["resource_address_limit_bytes"]
            limits = (directory / "child-limits.txt").read_text()
            line = next(line for line in limits.splitlines() if line.startswith("Max address space"))
            need(line.split()[-3:-1] == [str(address_limit)]*2 and address_limit == 56 << 20, "actual child address-space limit")
        for index, (req, res, row) in enumerate(zip(requests, responses, observations["frames"])):
            need(row["frame"] == index+1 and row["request_sha256"] == sha(req) and row["response_sha256"] == sha(res), "original frame identity")
            commands, (status, records) = wire.request(req), wire.response(res)
            need(status == row["observed_status"] == row["expected_status"] and len(commands) == row["commands"], "frame status and count")
            if status:
                need(reader.failure_status(req, commands, address_limit) == status, "independently derived first error")
                totals["rejected_transactions"] += 1
            else:
                reader.success(req, commands, records)
                if run["name"].startswith("batch-") and row["label"].endswith("-create"):
                    case_id = row["label"][:-7]
                    expected = ref_by_id[case_id]["input"]
                    right_index = 0 if expected["relation"] == "same-handle" else 1
                    for side, ordinal in (("left", 0), ("right", right_index)):
                        desc = reader.live[records[ordinal][1]]
                        need(all(desc[k] == expected[side][k] for k in ("dtype", "shape", "strides", "offset", "storage_elements"))
                             and desc["physical"].hex() == expected[side]["physical_hex"], "native operand equals original Torch recipe")
                    seen_ids.append(case_id)
            if row.get("rollback") or row.get("readonly"):
                before, after = by_label[row["label"]+"-before"], by_label[row["label"]+"-after"]
                need(owner(before["sha256"]) == owner(after["sha256"])
                     and before["length"] == after["length"] == row["owner_length"], "complete Owner unchanged")
                if row.get("rollback"):
                    need(status and before["pointer"] == after["pointer"], "failed frame retains committed Owner mapping")
                    totals["rollback_bytes"] += before["length"]
                else:
                    need(status == 0, "successful read-only frame")
                    totals["readonly_transactions"] += 1
                    totals["readonly_bytes"] += before["length"]
        need(not reader.live, "all public native Tensors released")
        totals["frames"] += len(requests)
        totals["successful_operations"] += reader.operations
        totals["logical_reads"] += reader.reads
        for record in observations["structural"]:
            case_id = record["id"]
            lifecycle = case_id.startswith("lifetime-")
            if lifecycle:
                case_id = case_id[len("lifetime-"):]
            reference_case = ref_by_id[case_id]
            before = observer.Memory(owner(record["before_owner_sha256"]))
            after = observer.Memory(owner(record["after_owner_sha256"]))
            sources = []
            for side, handle in zip(("left", "right"), record["input_handles"]):
                need(wire.owned_regions(before, handle) == wire.owned_regions(after, handle), "archived complete owned input regions unchanged")
                tensor = after.tensor(handle)
                need(tensor["physical_hex"] == reference_case["input"][side]["physical_hex"], "archived exact physical input")
                sources.append(tensor)
            outputs = []
            for handle, expected in zip(record["output_handles"], [r for r in reference_case["results"] if r["status"] == "success"]):
                tensor = after.tensor(handle)
                canonical = expected["default"]
                need(tensor["shape"] == canonical["shape"] and tensor["strides"] == canonical["strides"]
                     and tensor["physical_hex"] == canonical["physical_hex"] and tensor["logical_hex"] == canonical["logical_hex"]
                     and tensor["offset"] == tensor["version"] == 0, "archived physical default-layout result")
                outputs.append(tensor)
            for field in ("token", "storage", "version_handle"):
                need(len({t[field] for t in outputs}) == 6
                     and not {t[field] for t in outputs}.intersection(t[field] for t in sources), "fresh output ownership")
            final = observer.Memory(owner(record["released_owner_sha256"]))
            need(final.live_tensor_count() == 0 and not final.geometry_holds(), "all output/alias ownership reclaimed")
            totals["physical_lifecycles" if lifecycle else "physical_matrix_cases"] += 1
    need(seen_ids == [r["input"]["id"] for r in refs], "all exact reference pairs appear in native requests")
    need(totals["frames"] == native["frames"] == 8539 and totals["successful_operations"] == 15108
         and totals["rejected_transactions"] == 764 and totals["readonly_transactions"] == 25, "complete exact replay totals")
    need(totals["rollback_bytes"] == native["rollback_bytes"] and totals["readonly_bytes"] == native["readonly_bytes"]
         and totals["physical_matrix_cases"] == 182 and totals["physical_lifecycles"] == 12, "complete physical evidence totals")
    report = dict(status="PASS_INDEPENDENT_RANKN_INT32_COMPARE_EVIDENCE_REPLAY", **totals,
                  native_cases=2569, native_processes=len(native["runs"]), torch_calls=15414,
                  default_stride_differences=reference["default_stride_differences"], default_torch_stride_identity_claimed=True,
                  native_report_sha256=sha((args.native / "report.json").read_bytes()),
                  torch_observations_sha256=reference["observations_sha256"], replay_source_sha256=sha(Path(__file__).read_bytes()),
                  runtime_executed_here=False, recovered_previous_execution=True, original_native_execution_verified=True,
                  allocation_pressure_gate_complete=False, full_pytorch_rewrite_complete=False,
                  original_reference_execution_verified=True)
    args.output.write_text(json.dumps(report, indent=2, sort_keys=True)+"\n")
    print(json.dumps(report, sort_keys=True))


if __name__ == "__main__":
    main()
