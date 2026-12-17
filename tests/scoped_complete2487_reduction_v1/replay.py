#!/usr/bin/env python3
"""Pure replay of every actual 60016 frame and every retained full Owner snapshot."""
import argparse
from collections import OrderedDict
import copy
import gzip
import hashlib
import importlib.util
import json
from pathlib import Path
import struct

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


source = load(HERE / "sources.py", "reduction_replay_sources")
raw_reader = load(HERE / "raw_reader.py", "reduction_independent_frames")
wire, inputs, need = raw_reader.wire, raw_reader.inputs, source.need


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def inventory(root):
    result = {}
    for path in sorted(Path(root).rglob("*")):
        need(not path.is_symlink(), "ordinary immutable retained evidence")
        if path.is_file():
            digest = hashlib.sha256()
            with path.open("rb") as stream:
                for part in iter(lambda: stream.read(1 << 20), b""):
                    digest.update(part)
            result[str(path.relative_to(root))] = dict(bytes=path.stat().st_size,
                sha256=digest.hexdigest(), mode=path.stat().st_mode & 0o7777)
    return result


class Owners:
    def __init__(self, directory, rows, frames):
        self.directory, self.rows = directory, rows
        self.by_label, self.by_hash, self.cache = {}, {}, OrderedDict()
        for row in rows:
            need(row["label"] not in self.by_label and 0 <= row["frame"] <= frames
                 and row["pointer"] > 0 and row["length"] > 0, "unique snapshot label and actual frame boundary")
            need(row["file"] == "owners/" + row["sha256"] + ".bin.gz", "canonical whole-Owner archive path")
            self.by_label[row["label"]] = row
            if row["sha256"] in self.by_hash:
                need(self.by_hash[row["sha256"]]["length"] == row["length"], "same complete snapshot length")
            self.by_hash[row["sha256"]] = row
        expected = {row["file"] for row in rows}
        actual = {str(path.relative_to(directory)) for path in (directory / "owners").glob("*")}
        need(actual == expected, "every archived Owner member is accounted for")
        for digest in self.by_hash:
            self.read(digest)

    def read(self, digest):
        if digest in self.cache:
            result = self.cache.pop(digest)
            self.cache[digest] = result
            return result
        row = self.by_hash[digest]
        result = gzip.decompress((self.directory / row["file"]).read_bytes())
        need(len(result) == row["length"] and sha(result) == digest, "complete original Owner bytes and hash")
        self.cache[digest] = result
        while len(self.cache) > 8:
            self.cache.popitem(last=False)
        return result

    def at(self, label, frame=None):
        row = self.by_label[label]
        if frame is not None:
            need(row["frame"] == frame, "snapshot belongs to the exact original before/after boundary")
        return row, self.read(row["sha256"])


def clone(reader):
    result = raw_reader.Reader(reader.oracle, reader.address_limit)
    for key, value in reader.__dict__.items():
        if key != "oracle":
            setattr(result, key, copy.deepcopy(value))
    return result


def semantic_controls(reader, request, response):
    commands = wire.request(request)
    status, results = wire.response(response)
    if status or not commands or commands[0][0] != 60016 or len(results) < 3 or not results[2][2]:
        return None
    need(results[1][0] == results[2][0] == 147, "complete native result/query/read negative-control baseline")
    clone(reader).transaction(request, response)
    starts, offset = [], 32
    for _, _, data in results:
        starts.append(offset)
        offset += 32 + len(data)
    query = starts[1] + 32
    mutants = []
    raw = bytearray(response)
    raw[0] ^= 1
    mutants.append(("response-magic", bytes(raw)))
    for label, at in (
        ("record-count", 16), ("status", 24), ("opcode", starts[0]),
        ("result-handle", starts[0] + 16), ("query-length", starts[1] + 24),
        ("dtype", query + 8), ("rank", query + 16), ("numel", query + 24),
        ("offset", query + 32), ("Version", query + 56)):
        raw = bytearray(response)
        value = struct.unpack_from("<Q", raw, at)[0]
        struct.pack_into("<Q", raw, at, value ^ ((1 << 24) if label == "Version" else 1))
        mutants.append((label, bytes(raw)))
    raw = bytearray(response)
    raw[starts[2] + 32] ^= 1
    mutants.append(("logical-byte", bytes(raw)))
    need(len(mutants) == 12 and all(changed != response for _, changed in mutants), "twelve actual semantic mutations")
    rejected = []
    for label, changed in mutants:
        try:
            clone(reader).transaction(request, changed)
        except (AssertionError, ValueError, KeyError, IndexError, struct.error):
            rejected.append(label)
        else:
            raise AssertionError(("altered semantic result accepted", label))
    return dict(status="PASS_ALL_12_ACTUAL_FRAME_SEMANTIC_CONTROLS", rejected=rejected,
                original_request_sha256=sha(request), original_response_sha256=sha(response),
                native_executed=False)


def inspect_matrix(record, reference, owners, records_by_frame, requests_by_output, observer):
    row = reference["input"]
    need(record["id"] == row["id"] and record["lifetime"] == inputs.selected_lifetime(row),
         "exact full physical case and lifetime selection")
    handle = record["input_handle"]
    before = observer.Memory(owners.read(record["input_before_sha256"]))
    after = observer.Memory(owners.read(record["input_after_sha256"]))
    original_regions = wire.owned_regions(before, handle)
    need(original_regions == wire.owned_regions(after, handle), "all original input-owned regions unchanged")
    physical = before.tensor(handle)
    for key in ("dtype", "shape", "strides", "offset", "physical_hex"):
        need(physical[key] == row[key], "original input physical bytes and geometry: " + key)
    successes = [item for item in reference["reductions"] if item["status"] == "success"]
    need([item["request"] for item in record["outputs"]] == successes, "every actual Torch success in original request order")
    simultaneous = {}
    for item, expected in zip(record["outputs"], successes):
        frame, token, digest = item["frame"], item["handle"], item["owner_sha256"]
        need((60016, token, b"") in records_by_frame[frame]
             and requests_by_output[(frame, token)] == {key: expected[key] for key in (
                 "action", "name", "dtype", "dims", "keepdim")},
             "physical output binds the exact native response and original request")
        need(any(row["frame"] == frame and row["sha256"] == digest for row in owners.rows),
             "full Owner capture at the actual output frame")
        memory = observer.Memory(owners.read(digest))
        need(original_regions == wire.owned_regions(memory, handle), "all input bytes stable across every output batch")
        actual = memory.tensor(token)
        need(actual["dtype"] == {"torch.int64": 2, "torch.int32": 7}[expected["result"]["dtype"]]
             and not actual["requires_grad"], "actual output dtype and noAD ownership")
        for key in ("shape", "strides", "offset", "physical_hex", "logical_hex", "storage_bytes", "version"):
            need(actual[key] == expected["result"][key], "entire actual physical result: " + key)
        for key in ("token", "storage", "version_handle"):
            need(actual[key] != physical[key], "output has fresh independent " + key)
        simultaneous.setdefault((frame, digest), []).append(actual)
    for group in simultaneous.values():
        for key in ("token", "storage", "version_handle"):
            need(len({item[key] for item in group}) == len(group), "all simultaneously live outputs are independent")
    final = observer.Memory(owners.read(record["released_sha256"]))
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "all public and geometry owners reclaimed")
    return len(successes)


def replay_run(directory, run, native, references, oracle, observer, resource=False, run_semantics=False):
    transport = json.loads((directory / "transport/transport.json").read_text())
    observations = json.loads((directory / "observations.json").read_text())
    requests = wire.split((directory / "transport/requests.frames.bin").read_bytes(), b"HTOWNR01")
    responses = wire.split((directory / "transport/responses.frames.bin").read_bytes(), b"HTOWNS01")
    count = len(requests)
    need(count == len(responses) == len(observations["frames"]) == run["frames"] == transport["frames"]
         and len(observations["owners"]) == run["owner_records"], "all exact original frames and Owner records")
    need(transport["exit_code"] == run["exit_code"] == 0 and transport["responses_before_stdin_eof"]
         and transport["executable_sha256"] == native["identity"]["build"]["native_sha256"],
         "original successful process executed the exact admitted image")
    need(len(transport["rows"]) == count and all(
        item["frame"] == index + 1 and item["pid"] == transport["pid"] and item["stdin_open"]
        and item["response_bytes"] == len(responses[index])
        for index, item in enumerate(transport["rows"])), "every response while original stdin remained open")
    owners = Owners(directory, observations["owners"], count)
    reader = raw_reader.Reader(oracle, 56 << 20 if resource else None)
    totals = dict(frames=count, operations=0, reads=0, refusals=0, physical_outputs=0,
                  rollback_bytes=0, readonly_bytes=0, actual_allocation_refusals=0, late_transactions=0)
    records_by_frame, requests_by_output, failures, seen, controls = {}, {}, {}, set(), None
    for index, (request, response, row) in enumerate(zip(requests, responses, observations["frames"])):
        frame = index + 1
        need(row["frame"] == frame and row["request_sha256"] == sha(request)
             and row["response_sha256"] == sha(response), "complete original request and response bytes")
        commands = wire.request(request)
        status, result = wire.response(response)
        need(status == row["observed_status"] == row["expected_status"]
             and len(commands) == row["commands"], "original frame status and full command count")
        if run_semantics and not status and controls is None:
            controls = semantic_controls(reader, request, response)
        if status:
            need(reader.failure_status(request, commands) == status, "independent first failure and unchanged committed model")
            totals["refusals"] += 1
            totals["actual_allocation_refusals"] += status == 3
            totals["late_transactions"] += len(commands) > 1
            if len(commands) == 1 and commands[0][0] == 60016:
                try:
                    failures[row["label"]] = raw_reader.parsed(request, commands[0], 1)
                except raw_reader.arithmetic.Refusal:
                    pass
        else:
            for command, (code, token, payload) in zip(commands, result):
                if code == 60016:
                    requests_by_output[(frame, token)] = raw_reader.parsed(request, command, len(commands))
            reader.success(request, commands, result)
            records_by_frame[frame] = result
        if status or row.get("readonly"):
            before, a = owners.at(row["label"] + "-before", frame - 1)
            after, b = owners.at(row["label"] + "-after", frame)
            need(a == b and before["length"] == after["length"] == row["owner_length"]
                 and row["owner_before_sha256"] == before["sha256"]
                 and row["owner_after_sha256"] == after["sha256"], "whole committed Owner bytes preserved")
            if status:
                need(row["rollback"] and before["pointer"] == after["pointer"] and not result,
                     "late failure retains exact committed mapping and publishes no prefix")
                totals["rollback_bytes"] += len(a)
            else:
                need(row["readonly"] and not row["rollback"], "read-only successful frame")
                totals["readonly_bytes"] += len(a)
    need(not reader.live, "all actual native objects released")
    totals.update(operations=reader.reductions, reads=reader.reads)
    for record in observations["structural"]:
        if "id" not in record:
            continue
        reference = references[record["id"]]
        need(record["id"] not in seen, "one complete structural record per case")
        seen.add(record["id"])
        totals["physical_outputs"] += inspect_matrix(record, reference, owners,
            records_by_frame, requests_by_output, observer)
        expected = [(index, item) for index, item in enumerate(reference["reductions"] + reference["invalid_axes"])
                    if item["status"] == "error"]
        actual = [(label, request) for label, request in failures.items()
                  if label.startswith(record["id"] + "-refusal-")]
        need(actual == [(record["id"] + f"-refusal-{index}", {key: item[key] for key in (
            "action", "name", "dtype", "dims", "keepdim")}) for index, item in expected],
            "every selected-empty and invalid-axis refusal in its actual original order")
    need(totals["rollback_bytes"] == run["rollback_bytes"] == observations["rollback_bytes"]
         and totals["readonly_bytes"] == run["readonly_bytes"] == observations["readonly_bytes"],
         "complete Owner byte comparison census")
    return totals, seen, controls, owners, observations, requests, responses


def exact_value(value, expected):
    need(value["dtype"] == {"torch.int64": 2, "torch.int32": 7}[expected["dtype"]]
         and not value["requires_grad"], "full physical dtype and noAD state")
    for key in ("shape", "strides", "offset", "physical_hex", "logical_hex", "storage_bytes", "version"):
        need(value[key] == expected[key], "whole actual Torch physical value: " + key)


def released_public(memory, handle):
    try:
        memory.row(1, handle)
    except AssertionError:
        return
    raise AssertionError("released original public handle remains live")


def inspect_controls(owners, observations, requests, responses, references, observer, totals):
    records = [record for record in observations["structural"] if record.get("kind") == "protocol-controls"]
    need(len(records) == 1 and len(observations["structural"]) == 1, "complete protocol ownership witness")
    record = records[0]
    need(record["population"] == dict(frames=255, refusals=215, late_transactions=9, wrong_dtype_inputs=18,
        wrong_dtype_requests=72, actual_unsupported_overloads=39, successful_outputs=2), "all controls preserved")
    by_label = {row["label"]: row for row in observations["frames"]}
    need(len(by_label) == 255 and totals["refusals"] == 215 and totals["late_transactions"] == 9
         and totals["operations"] == 2, "entire actual protocol denominator")
    before = observer.Memory(owners.read(record["input_before_sha256"]))
    after = observer.Memory(owners.read(record["input_after_sha256"]))
    source_handle = record["input_handle"]
    need(wire.owned_regions(before, source_handle) == wire.owned_regions(after, source_handle),
         "all control input ownership bytes unchanged")
    sample = references["all-r05-dense-mixed"]
    exact_value(before.tensor(source_handle), sample["source"])
    first = by_label["control-source-create"]["frame"]
    original = wire.response(responses[first - 1])[1][0][1]
    released_public(before, original)
    for dtype in (2, 7):
        frame = by_label[f"positive-local-result-{dtype}"]["frame"]
        token = wire.response(responses[frame - 1])[1][1][1]
        request = raw_reader.parsed(requests[frame - 1], wire.request(requests[frame - 1])[1], 4)
        expected = next(item for item in sample["reductions"]
                        if all(item[key] == request[key] for key in ("action", "name", "dtype", "dims", "keepdim")))
        _, raw = owners.at(f"positive-output-physical-{dtype}", frame)
        value = observer.Memory(raw).tensor(token)
        exact_value(value, expected["result"])
        alias_frame = by_label[f"positive-output-alias-survives-{dtype}"]["frame"]
        alias = wire.response(responses[alias_frame - 1])[1][0][1]
        _, raw = owners.at(f"positive-output-alias-survives-{dtype}-after", alias_frame)
        memory = observer.Memory(raw)
        actual = memory.tensor(alias)
        exact_value(actual, expected["result"])
        need(actual["storage"] == value["storage"] and actual["version_handle"] == value["version_handle"],
             "output alias keeps its original physical Storage and Version after base release")
        released_public(memory, token)
    final = observer.Memory(owners.at("control-released")[1])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "all protocol ownership reclaimed")


def inspect_resources(owners, observations, requests, responses, native, observer, rank, totals):
    by_label = {row["label"]: row for row in observations["frames"]}
    expected_rows = []
    for empty in (False, True):
        expected_rows.append((f"rank-{rank}-{int(empty)}", [0 if empty else 1, 4096, 4096] + [1] * (rank - 3)))
    expected_rows.extend((
        (f"rank-{rank}-output-count", [0, 4097, 4096] + [1] * (rank - 3)),
        (f"rank-{rank}-canonical-stride",
         [0, 262144, 262144, 262144, 262144] + [1] * ((6 if rank == 3 else rank) - 5))))
    failures = []
    for label, shape in expected_rows:
        frame = by_label[label + "-create"]["frame"]
        token = wire.response(responses[frame - 1])[1][0][1]
        before_row, before_bytes = owners.at(label + "-physical-before", frame + 1)
        before, after = observer.Memory(before_bytes), observer.Memory(owners.at(label + "-physical-after")[1])
        actual = raw_reader.physical(before, token)
        need(actual["dtype"] == 7 and actual["shape"] == shape and actual["strides"] == [0] * len(shape)
             and actual["offset"] == 0 and actual["storage_elements"] == 1
             and actual["physical_hex"] == "01000000" and actual["version"] == 0,
             "complete physical huge input uses exactly one real Int32 data word")
        need(wire.owned_regions(before, token) == wire.owned_regions(after, token),
             "all huge input regions survive real failure without enumeration")
        axis = [-1] if label.endswith("canonical-stride") else [0]
        wanted = []
        for action in (1, 2, 3, 4):
            if label.endswith("output-count") and action in (3, 4):
                continue
            for dtype in ((0, 2, 7) if action in (1, 2) else (0,)):
                for keep in (False, True):
                    wanted.append(dict(action=action, name=inputs.ACTIONS[action], dtype=dtype, dims=axis, keepdim=keep))
        observed = []
        for row in observations["frames"]:
            if row["label"].startswith(label + "-allocation-") or row["label"].startswith(label + "-refusal-"):
                raw = requests[row["frame"] - 1]
                commands = wire.request(raw)
                need(len(commands) == 1 and commands[0][3] == token, "actual bounded request uses the original live input")
                request = raw_reader.parsed(raw, commands[0], 1)
                observed.append(request)
                failures.append(row["observed_status"])
        need(observed == wanted, "all default/I64/I32 output widths and keepdim choices executed")
    for empty in (False, True):
        prefix = f"rank-{rank}-{int(empty)}"
        limits = (owners.directory / (prefix + "-child-limits.txt")).read_text()
        line = next(line for line in limits.splitlines() if line.startswith("Max address space"))
        need(line.split()[-3:-1] == [str(56 << 20)] * 2, "actual original hard and soft 56 MiB limit")
        binary = str(Path(native["identity"]["build"]["report_path"]).with_name("heptatorch"))
        need(binary in (owners.directory / (prefix + "-child-maps.txt")).read_text(),
             "actual admitted executable mapped in the limited native process")
    need(failures.count(3) == 28 and failures.count(2) == 32 and totals["frames"] == 83
         and totals["operations"] == totals["physical_outputs"] == 128 and totals["refusals"] == 60,
         "complete real allocation failures and full same-process small recovery")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--mode", choices=("native", "resources"), required=True)
    for key in ("native", "reference", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    root = args.native.resolve(strict=True)
    proof = source.check()
    source.live_code(raw_reader, HERE / "raw_reader.py")
    before = inventory(root)
    native = json.loads((root / "report.json").read_text())
    status = ("PASS_COMPLETE_INT32_REDUCTION_NATIVE_LEGACY_SESSION2487" if args.mode == "native"
              else "PASS_COMPLETE_INT32_REDUCTION_ACTUAL_RESOURCES_LEGACY_SESSION2487")
    need(native["status"] == status and native["native_executed"] and not native["model_execution_used"]
         and native["identity"] == json.loads((root / "inputs.json").read_text())
         and native["identity"]["source_proof"] == proof, "entire actual native source and execution admission")
    expected_producer = "native.py" if args.mode == "native" else "resources.py"
    need(native["identity"]["active_producer"] == source.fact(HERE / expected_producer),
         "exact full active native producer")
    binder = load(HERE / "build_binding.py", "reduction_replay_complete-legacy-session2487_binding")
    build_path = Path(native["identity"]["build"]["report_path"]).resolve(strict=True)
    binary = build_path.with_name("heptatorch")
    context = binder.context(binary.parent.parent)
    need(binder.bind_build(build_path, binary) == native["identity"]["build"]
         and context["current"] == native["identity"]["complete_receiving_source"]
         and context["inverse"] == native["identity"]["complete_source_inverse"]
         and context["cold"] == native["identity"]["complete_cold_pair"], "all complete current source/cold inverses and exact image")
    historical_physical = native["identity"]["complete_receiving_physical_admissions"]
    current_physical = context["complete_physical_admissions"]
    need(type(historical_physical) is list and len(historical_physical) == 1
         and type(current_physical) is list and len(current_physical) == 1
         and native["identity"]["complete_physical_admissions_retained"] is True
         and native["identity"]["physical_stat_fields_are_host_local"] is True
         and all(context["paired_content_receipt"](value) ==
                 context["inverse"]["complete_paired_build_admission_content"]
                 for value in historical_physical + current_physical),
         "complete original and fresh host-local physical receipts have the same exact admitted content and modes")
    reference = load(HERE / "reference_reader.py", "reduction_replay_actual_reference")
    refs, reference_report, oracle, custody = reference.read(args.reference)
    need(reference_report == native["identity"]["reference"]
         and custody == native["identity"]["reference_custody"], "entire actual private reference custody unchanged")
    references = {row["input"]["id"]: row for row in refs}
    observer = load(ROOT / "tests/rankn_int32_logical_v1/observer.py", "reduction_pure_complete_owner")
    source.live_code(observer, ROOT / "tests/rankn_int32_logical_v1/observer.py")
    for absolute, expected in proof["complete_inputs"].items():
        retained = root / "producer/sources" / Path(absolute).relative_to(ROOT)
        need(source.fact(retained) == expected, "complete retained original producer body")
    need(json.loads((root / "producer/source-proof.json").read_text()) == proof, "entire retained source proof")
    for key in proof["original_I64_virtual_entries"]:
        raw, item = source.virtual(key)
        need((root / "producer/derived-I64" / (key + ".py")).read_bytes() == raw,
             "complete retained original I64 executed entry and inverse")
    expected_dirs = ([f"batch-{index:03d}" for index in range(97)] + ["controls"] if args.mode == "native"
                     else ["rank-3", "rank-64"])
    need([run["directory"] for run in native["runs"]] == expected_dirs, "all actual native session directories in order")
    expected_root = set(expected_dirs) | {"producer", "inputs.json", "report.json"}
    if args.mode == "native":
        expected_root.add("results.jsonl")
    need({path.name for path in root.iterdir()} == expected_root, "no omitted or unaccounted native evidence")
    results = [json.loads(line) for line in (root / "results.jsonl").read_text().splitlines()] if args.mode == "native" else []
    if results:
        need([row["id"] for row in results] == [row["input"]["id"] for row in refs]
             and all(row["status"] == "PASS" for row in results), "every actual matrix result in original fixture order")
    totals, seen, mutations, process_rows = {}, [], None, []
    for index, run in enumerate(native["runs"]):
        result = replay_run(root / run["directory"], run, native, references, oracle, observer,
                            resource=args.mode == "resources", run_semantics=index == 0)
        measured, case_ids, controls, owners, observations, requests, responses = result
        if args.mode == "native" and run["directory"] == "controls":
            inspect_controls(owners, observations, requests, responses, references, observer, measured)
            need(not case_ids, "protocol cases are additional to the complete regular matrix")
        elif args.mode == "native":
            selected = results[index * 32:index * 32 + 32]
            need(case_ids == {row["id"] for row in selected} and all(
                row["directory"] == run["directory"] for row in selected), "full original batch membership")
            by_label = {row["label"]: row for row in observations["frames"]}
            for row in selected:
                need(row["frame_start"] == by_label[row["id"] + "-create"]["frame"]
                     and row["frame_end"] == row["frames"] == by_label[row["id"] + "-release-source"]["frame"],
                     "each complete case has its actual original frame interval")
            need(sum(row["successes"] for row in selected) == measured["operations"]
                 and sum(row["refusals"] for row in selected) == measured["refusals"], "all case success/refusal counts")
        else:
            inspect_resources(owners, observations, requests, responses, native, observer,
                              (3, 64)[index], measured)
            need(case_ids == {"dim-r05-gapped-wrap"}, "complete real same-process recovery case")
        seen.extend(sorted(case_ids))
        if controls is not None:
            need(mutations is None, "one complete actual-frame semantic control set")
            mutations = controls
        for key, value in measured.items():
            totals[key] = totals.get(key, 0) + value
        process_rows.append(dict(directory=run["directory"], **measured))
        if (index + 1) % 10 == 0:
            print(json.dumps(dict(stage="pure-int32-reduction-replay", completed=index + 1,
                                  total=len(native["runs"]))), flush=True)
    need(mutations is not None and len(mutations["rejected"]) == 12, "all twelve actual semantic negative controls")
    if args.mode == "native":
        need(len(seen) == len(set(seen)) == 3086 and set(seen) == set(references)
             and totals["operations"] == native["successful_outputs"] == 321813
             and totals["physical_outputs"] == 321811 and totals["refusals"] == 5739
             and totals["late_transactions"] == 9 and totals["actual_allocation_refusals"] == 0,
             "complete unchanged regular matrix and additional controls")
    else:
        need(len(seen) == 2 and totals["operations"] == totals["physical_outputs"] == 256
             and totals["refusals"] == 120 and totals["actual_allocation_refusals"] == 56
             and totals["frames"] == 166, "all real bounded resource failures and recovery outputs")
    need(totals["frames"] == native["frames"]
         and totals["rollback_bytes"] == native["rollback_bytes"]
         and totals["readonly_bytes"] == native["readonly_bytes"], "all original observed byte denominators")
    need(inventory(root) == before and source.check() == proof, "pure replay changes no native evidence or source")
    context["inputs"].recheck()
    source.live_code(raw_reader, HERE / "raw_reader.py")
    output = args.output.resolve()
    output.mkdir(parents=True, exist_ok=False)
    physical_sidecar = dict(schema="heptatorch.scoped-complete2487.reduction-pure-physical-admission.v1",
        complete_historical_native_physical_admissions=historical_physical,
        complete_current_pure_physical_admissions=current_physical,
        complete_paired_build_admission_content=context["inverse"]["complete_paired_build_admission_content"],
        all_original_physical_admissions_retained=True, physical_stat_fields_are_host_local=True,
        projected_field="complete_input_bindings.<absolute-path>.stat",
        original_numeric_report_fields_unchanged=True, original_numerical_qualification_transferred=False)
    with (output / "current-physical-admission.json").open("x") as stream:
        stream.write(json.dumps(physical_sidecar, indent=2, sort_keys=True) + "\n")
    source.retain(output, proof)
    (output / "original-inventory.json").write_text(json.dumps(before, indent=2, sort_keys=True) + "\n")
    report = dict(status="PASS_COMPLETE_INT32_REDUCTION_PURE_REPLAY_LEGACY_SESSION2487", mode=args.mode,
        build=native["identity"]["build"], cases=3086 if args.mode == "native" else 2,
        native_processes=len(process_rows), runs=process_rows, **totals,
        semantic_controls=mutations, complete_source_proof=proof,
        native_report=source.fact(root / "report.json"),
        original_inventory=source.fact(output / "original-inventory.json"),
        original_evidence_unchanged=True, original_native_execution_verified=True,
        original_reference_execution_verified=True, runtime_executed_here=False,
        model_execution_used=False)
    (output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({key: value for key, value in report.items()
                      if key not in ("complete_source_proof", "runs")}, sort_keys=True))


if __name__ == "__main__":
    main()
