#!/usr/bin/env python3
"""Read complete Parameter records and bind alias, data, and Owner checks to wire."""
import argparse
import hashlib
import json
import math
from pathlib import Path, PurePosixPath
import struct
import tarfile


def need(condition, message):
    if not condition:
        raise ValueError(message)


def pin(raw):
    return {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}


def frames(raw, magic):
    result, offset = [], 0
    while offset < len(raw):
        need(offset + 16 <= len(raw) and raw[offset:offset + 8] == magic, "complete envelope")
        end = offset + 16 + struct.unpack_from("<Q", raw, offset + 8)[0]
        need(end <= len(raw), "bounded frame")
        result.append(raw[offset:end])
        offset = end
    return result


def response(frame):
    body = frame[16:]
    need(len(body) >= 32, "complete response header")
    magic, version, count, status = struct.unpack_from("<8s3Q", body)
    need(magic == b"HTORSP03" and version == 3, "response schema")
    if status:
        need(count == 0 and len(body) == 32, "atomic refusal exposes no trial records")
        return status, []
    rows, offset = [], 32
    for _ in range(count):
        need(offset + 32 <= len(body), "complete response record")
        opcode, error, value, size = struct.unpack_from("<4Q", body, offset)
        offset += 32
        need(error == 0 and offset + size <= len(body), "bounded successful response")
        rows.append((opcode, value, body[offset:offset + size]))
        offset += size
    need(offset == len(body), "complete response consumption")
    return 0, rows


def ordinary_commands(frame):
    body = frame[16:]
    if len(body) < 32 or body[:8] not in (b"HTORCH03", b"HTINSP01"):
        return []
    count, length, _ = struct.unpack_from("<3Q", body, 8)
    need(length == len(body) and 32 + 64 * count <= length, "complete ordinary request")
    return [struct.unpack_from("<8Q", body, 32 + 64 * index) for index in range(count)]


def exact_bytes(dtype, values):
    if dtype == "bfloat16":
        return b"".join(struct.pack("<f", float(value))[2:] for value in values).hex()
    code = {"float16": "e", "float32": "f", "float64": "d"}[dtype]
    return b"".join(struct.pack("<" + code, float(value)) for value in values).hex()


def inspect_contract(case):
    """Recompute the independent exact oracle instead of trusting PASS text."""
    spec, observed = case["case"], case["observation"]
    if spec["kind"] == "rejections":
        need(observed["rejections"] == ["int64", "int32", "uint8", "bool", "complex64",
                                          "non_tensor", "invalid_flag"], "complete rejection population")
        return
    source, parameter = observed["source_before"], observed["parameter_created"]
    count, dtype = math.prod(spec["shape"]), spec["dtype"]
    values = [1, 3] if spec["kind"] == "strided" else list(range(1, count + 1))
    need(source["data"] == parameter["data"] == exact_bytes(dtype, values), "exact initial logical data")
    need(source["handle"] != parameter["handle"] and parameter["is_leaf"]
         and source["requires_grad"] == spec["source_tracked"]
         and parameter["requires_grad"] == (spec["kind"] != "disabled"), "independent native Parameter leaf")
    for key in ("shape", "strides", "dtype", "storage_id", "version_id", "version", "offset_bytes"):
        need(source[key] == parameter[key], "exact Parameter alias metadata: " + key)
    need(parameter["shape"] == spec["shape"] and parameter["dtype"] == dtype, "planned dtype and shape")
    if spec["kind"] != "disabled":
        need(observed["parameter_gradient"] == exact_bytes(dtype, range(2, count + 2))
             and observed["source_gradient_after_parameter_backward"] is None, "exact independent cast adjoint")
        if spec["source_tracked"]:
            need(observed["independent_source_gradient"] == exact_bytes(dtype, [7] * count),
                 "source has its separately specified gradient")
    mutation = observed["parameter_after_alias_mutation"]
    need(mutation["data"] == exact_bytes(dtype, [4] * count)
         and mutation["version"] == source["version"] + 1
         and mutation["version_id"] == source["version_id"]
         and mutation["storage_id"] == source["storage_id"], "exact alias mutation and shared Version")
    need(observed["version_after_mutation"][2] == observed["version_before"][2] + 1,
         "one complete shared Version increment")
    if spec["kind"] == "strided":
        need(observed["base_after_mutation"] == exact_bytes(dtype, [0, 4, 2, 4, 4, 5]),
             "only logical strided elements are mutated")
    if spec["kind"] == "containers":
        need(observed["registered_paths"] == ["list.0", "mapping.weight"], "both container registration paths")


def inspect_session(files, prefix, case, native):
    terminal = json.loads(files[prefix + "/transport.json"])
    need(terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0
         and not terminal["cleanup_errors"], "clean native process completion")
    need(terminal["binary_before"] == terminal["binary_after"] == native, "native executable custody")
    requests = frames(files[prefix + "/requests.frames.bin"], b"HTOWNR01")
    replies = frames(files[prefix + "/responses.frames.bin"], b"HTOWNS01")
    events = [json.loads(line) for line in files[prefix + "/frames.jsonl"].splitlines()]
    need(len(requests) == len(replies) == len(events) == terminal["completed_frames"] == case["frames"],
         "complete request/response census")
    storage, versions, getters, weak_status, audits, creations, tensor_rows = [], [], set(), [], [], [], []
    getters_by_handle, gradient_queries, backwards, typed_rows = {}, [], [], []
    for index, (request, reply, event) in enumerate(zip(requests, replies, events), 1):
        need(event["frame"] == index and event["request"] == pin(request)
             and event["response"] == pin(reply), "every complete indexed frame")
        status, rows = response(reply)
        need(status == event["status"], "actual native status")
        commands = ordinary_commands(request)
        if commands and not status:
            need(len(commands) == len(rows), "complete command/response association")
            for command, row in zip(commands, rows):
                opcode, value, payload = row
                need(opcode == command[0], "actual response belongs to its request opcode")
                if opcode == 98:
                    getters_by_handle.setdefault(command[1], set()).add(payload.hex())
                elif opcode == 91:
                    gradient_queries.append((index, command[1], value))
                elif opcode == 57:
                    need(value == 1 and not payload, "actual successful native backward")
                    backwards.append(index)
                elif opcode == 58:
                    need(len(payload) == 32, "complete native partial-backward report")
                    semantic, nodes, leaves, operation = struct.unpack("<4Q", payload)
                    need(value == semantic, "actual native partial-backward semantic status")
                    if semantic == 0:
                        need(nodes > 0 and leaves > 0, "native cast adjoint traversed its edge and leaf")
                        backwards.append(index)
                elif opcode == 96 and command[2] in (0, 6):
                    need(len(payload) in (32, 40), "complete typed Tensor metadata")
                    typed_rows.append((command[1], struct.unpack("<" + "Q" * (len(payload) // 8), payload)))
        if len(commands) == 1 and commands[0][0] == 43:
            weak_status.append(status)
        if len(commands) == 1 and commands[0][0] == 53:
            need(status or rows == [(53, 1, b"")], "complete owner acknowledgement")
            audits.append(status)
        if commands and commands[0][0] == 19 and not status:
            need(rows and rows[0][0] == 19 and not rows[0][2], "detach response")
            creations.append((commands, rows))
        for opcode, value, payload in rows:
            if opcode in (51, 52):
                need(len(payload) == 64, "whole Storage/Version record")
                (storage if opcode == 51 else versions).append((value, list(struct.unpack("<8Q", payload))))
            if opcode == 98:
                getters.add(payload.hex())
            if opcode == 13:
                need(len(payload) == 128, "complete low-rank Tensor metadata")
                tensor_rows.append((value, struct.unpack("<16Q", payload)))
    observed = case["observation"]
    for key in ("source_before", "parameter_created", "parameter_after_alias_mutation"):
        if key not in observed:
            continue
        meta = observed[key]
        matches = [words for handle, words in tensor_rows if handle == meta["handle"]
                   and words[0] == len(meta["shape"]) and bool(words[2]) == meta["requires_grad"]
                   and list(words[3:3 + words[0]]) == meta["shape"]
                   and list(words[7:7 + words[0]]) == meta["strides"]
                   and words[11:15] == (meta["storage_id"], meta["version_id"],
                                       meta["version"], meta["offset_bytes"])]
        need(matches, "Tensor alias metadata bound to actual native reply: " + key)
        need(meta["data"] in getters_by_handle.get(meta["handle"], set()),
             "logical bytes belong to the observed Tensor handle: " + key)
        dtype = {"float32": 0, "float64": 4, "float16": 5, "bfloat16": 6}[meta["dtype"]]
        need(any(handle == meta["handle"] and words[0] == dtype and bool(words[3]) == meta["is_leaf"]
                 for handle, words in typed_rows), "actual dtype and leaf metadata: " + key)
    if "source_before" in observed:
        source = observed["source_before"]
        need(source["data"] in getters, "original source bytes bound to raw getter")
        if "storage_before" in observed:
            need((source["storage_id"], observed["storage_before"]) in storage, "original Storage wire binding")
        if "version_before" in observed:
            need((source["version_id"], observed["version_before"]) in versions, "original Version wire binding")
    if "parameter_created" in observed:
        parameter = observed["parameter_created"]
        need(parameter["data"] in getters, "Parameter bytes bound to raw getter")
        matching = [(commands, rows) for commands, rows in creations
                    if commands[0][1] == observed["source_before"]["handle"]
                    and rows[0][1] == parameter["handle"]]
        need(len(matching) == 1, "unique actual Parameter detach transaction")
        commands, rows = matching[0]
        if parameter["requires_grad"]:
            need(len(commands) == len(rows) == 2 and commands[1][0:3] == (90, 0xFE000001, 1)
                 and rows[1] == (90, parameter["handle"], b""), "atomic detach and leaf-enable transaction")
        else:
            need(len(commands) == len(rows) == 1, "disabled Parameter detach-only transaction")
    for key in ("parameter_gradient", "independent_source_gradient", "base_after_mutation"):
        if key in observed:
            need(observed[key] in getters, "observed numerical bytes bound to native getter: " + key)
    if "parameter_after_alias_mutation" in observed:
        mutation = observed["parameter_after_alias_mutation"]
        need(mutation["data"] in getters, "mutated alias bytes bound to wire")
        need((mutation["version_id"], observed["version_after_mutation"]) in versions,
             "mutated shared Version bound to wire")
    if "storage_final" in observed:
        need((observed["source_before"]["storage_id"], observed["storage_final"]) == storage[-1],
             "complete final Storage record")
        need(weak_status and (weak_status[-1] == 6) == observed["storage_expired"],
             "expiration matches actual final weak-lock status")
    if case["status"] == "PASS":
        inspect_contract(case)
        need(observed["final_owner_audit"] and audits and audits[-1] == 0, "successful final Owner audit")
        if case["case"]["kind"] != "rejections":
            need(len(audits) >= 4 and all(status == 0 for status in audits), "all four live/final Owner audits")
            need(observed["storage_expired"] and observed["storage_final"][5] == 0
                 and observed["storage_final"][7] == 1, "zero retained alias obligations")
            if case["case"]["kind"] != "disabled":
                need(backwards, "native backward occurred for the observed gradient")
                parameter = observed["parameter_created"]["handle"]
                source = observed["source_before"]["handle"]
                expected = observed["parameter_gradient"]
                need(any(frame > backwards[0] and target == parameter and gradient
                         and expected in getters_by_handle.get(gradient, set())
                         for frame, target, gradient in gradient_queries),
                     "Parameter gradient binding and bytes belong to actual native handles")
                second = backwards[1] if len(backwards) > 1 else len(events) + 1
                need(any(backwards[0] < frame < second and target == source and gradient == 0
                         for frame, target, gradient in gradient_queries),
                     "actual source gradient remains absent after Parameter backward")
                if case["case"]["source_tracked"]:
                    expected = observed["independent_source_gradient"]
                    need(len(backwards) == 2 and any(frame > second and target == source and gradient
                         and expected in getters_by_handle.get(gradient, set())
                         for frame, target, gradient in gradient_queries),
                         "source independent gradient binding and bytes belong to native handles")
    elif "owner_audit_after_failure" in case:
        need(audits and (audits[-1] == 0) == case["owner_audit_after_failure"], "preserved failure Owner status")
    return len(events)


def inspect_optimizer_session(files, prefix, case, native):
    """Read the unchanged SGD suite's complete wire and lifecycle observations."""
    terminal = json.loads(files[prefix + "/transport.json"])
    need(terminal["clean_eof"] and terminal["process_stopped"] and terminal["exit_code"] == 0
         and not terminal["cleanup_errors"] and terminal["binary_before"] == terminal["binary_after"] == native,
         "clean same-image SGD process completion")
    requests = frames(files[prefix + "/requests.frames.bin"], b"HTOWNR01")
    replies = frames(files[prefix + "/responses.frames.bin"], b"HTOWNS01")
    events = [json.loads(line) for line in files[prefix + "/frames.jsonl"].splitlines()]
    need(len(requests) == len(replies) == len(events) == terminal["completed_frames"] == case["frames"],
         "complete SGD request/response census")
    storage, weak_status = [], []
    for index, (request, reply, event) in enumerate(zip(requests, replies, events), 1):
        need(event["frame"] == index and event["request"] == pin(request)
             and event["response"] == pin(reply), "every complete indexed SGD frame")
        status, rows = response(reply)
        need(status == event["status"], "actual native SGD status")
        commands = ordinary_commands(request)
        if len(commands) == 1 and commands[0][0] == 43:
            weak_status.append(status)
        for opcode, _, payload in rows:
            if opcode == 51:
                need(len(payload) == 64, "whole SGD gradient Storage record")
                storage.append(list(struct.unpack("<8Q", payload)))
            elif opcode == 53:
                need(not payload, "whole native SGD Owner response")
    observation = case.get("observation", {})
    if "initial_storage" in observation:
        need(storage and storage[0] == observation["initial_storage"], "initial SGD Storage wire binding")
    if "final_storage" in observation:
        need(len(storage) == 2 and storage[-1] == observation["final_storage"], "final SGD Storage wire binding")
        need(weak_status and (weak_status[-1] == 6) == observation["storage_expired"],
             "SGD gradient expiration matches actual weak-lock status")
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
            name = PurePosixPath(item.name)
            need(item.isfile() and not item.sparse and not name.is_absolute() and ".." not in name.parts
                 and str(name) == item.name and item.name not in files, "unique ordinary archive member")
            stream = reader.extractfile(item)
            need(stream is not None, "readable archive member")
            raw = stream.read()
            need(item.name in manifest["files"] and pin(raw) == manifest["files"][item.name], "whole archived member")
            files[item.name] = raw
    need(set(files) == set(manifest["files"]), "complete archive population")
    results, total_frames, processes, common_plan = [], 0, 0, None
    for run in manifest["runs"]:
        prefix = "runs/" + run["name"]
        report = json.loads(files[prefix + "/report.json"])
        plan = json.loads(files[prefix + "/plan.json"])
        if common_plan is None:
            common_plan = plan
        need(plan == common_plan and len(plan) == 33 and [c["case"] for c in report["cases"]] == plan,
             "identical fixed complete case plan")
        passed = sum(c["status"] == "PASS" for c in report["cases"])
        need(passed == report["passed"] == run["passed"] and report["total"] == 33
             and report["native"]["sha256"] == run["native_sha256"] and report["all_inputs_unchanged"],
             "actual report counts, image, and custody")
        need(report["runner"] == pin(files["tools/run.py"]), "exact unchanged executed runner")
        need(len(report["sources"]) == 14, "complete fourteen-file executed client")
        for filename, identity in report["sources"].items():
            need(pin(files["clients/" + run["client"] + "/heptatorch/" + filename]) == identity,
                 "complete executed client source")
        count = sum(inspect_session(files, prefix + "/" + c["case"]["name"], c, report["native"])
                    for c in report["cases"])
        need(count == report["frames"], "run frame census")
        total_frames += count
        processes += 33
        results.append({"name": run["name"], "suite": "Parameter", "passed": passed, "total": 33, "frames": count})
    optimizer_plan = None
    for run in manifest.get("sgd_runs", []):
        prefix = "sgd-runs/" + run["name"]
        report = json.loads(files[prefix + "/report.json"])
        plan = json.loads(files[prefix + "/plan.json"])
        if optimizer_plan is None:
            optimizer_plan = plan
        need(plan == optimizer_plan and len(plan) == 26 and [c["case"] for c in report["cases"]] == plan,
             "identical fixed complete SGD case plan")
        passed = sum(c["status"] == "PASS" for c in report["cases"])
        need(passed == report["passed"] == run["passed"] and report["total"] == 26
             and report["native"]["sha256"] == run["native_sha256"] and report["all_inputs_unchanged"],
             "actual same-image SGD counts and input custody")
        need(report["runner"] == pin(files["tools/sgd_run.py"]) and len(report["sources"]) == 14,
             "exact unchanged SGD runner and complete client")
        for filename, identity in report["sources"].items():
            need(pin(files["clients/" + run["client"] + "/heptatorch/" + filename]) == identity,
                 "complete executed combined SGD client")
        count = sum(inspect_optimizer_session(files, prefix + "/" + c["case"]["name"], c, report["native"])
                    for c in report["cases"])
        need(count == report["frames"], "SGD run frame census")
        total_frames += count
        processes += 26
        results.append({"name": run["name"], "suite": "SGD", "passed": passed, "total": 26, "frames": count})
    result = {"status": "PASS_COMPLETE_ARCHIVE_READBACK", "files": len(files), "runs": results,
              "native_processes": processes, "frame_pairs": total_frames,
              "parameter_transactions_bound_to_wire": True, "storage_version_and_owner_bound_to_wire": True,
              "numerical_observations_bound_to_wire": True, "archive": manifest["archive"]}
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
