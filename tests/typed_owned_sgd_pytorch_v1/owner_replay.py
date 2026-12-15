"""Read every complete recorded Owner and independently census the new gate."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import struct


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def identity(path):
    raw = path.read_bytes()
    return dict(bytes=len(raw), sha256=hashlib.sha256(raw).hexdigest())


def frames(path, magic):
    raw = path.read_bytes()
    at, result = 0, []
    while at < len(raw):
        need(at + 16 <= len(raw), "complete outer frame header")
        tag, length = struct.unpack_from("<8sQ", raw, at)
        need(tag == magic and 32 <= length <= 1048576 and at + 16 + length <= len(raw),
             "complete outer native frame")
        result.append(raw[at + 16:at + 16 + length])
        at += 16 + length
    need(at == len(raw), "exact outer frame EOF")
    return result


def replay(directory, cas_path):
    native_path = directory / "native-execution.json"
    native_pin = identity(native_path)
    native = json.loads(native_path.read_text())
    need(native["status"] == "PASS_COMPLETE_PUBLIC56_NATIVE_EXECUTION"
         and len(native["cases"]) == 56, "complete new native population")
    need(identity(cas_path)["sha256"] == "7399f07c393af45599670e59d6aa2aaa755743a489f36e022e65157c20dcb68b",
         "complete frozen lossless Owner reader")
    spec = importlib.util.spec_from_file_location("pytorch_step_complete_owner_cas", cas_path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    reader = module.Reader(directory / "owner-cas")
    inputs, seen = {str(native_path): native_pin}, set()
    observations = logical_bytes = public_calls = errors = 0
    for case in native["cases"]:
        key = (case["population"], case["id"])
        need(key not in seen, "unique complete public-case identity")
        seen.add(key)
        root = directory / key[0] / key[1]
        files = {name: root / name for name in ("owners.json", "calls.json", "events.json",
            "namespace-differences.json", "public-steps.json", "actual-state-comparisons.json",
            "transport/requests.frames.bin", "transport/responses.frames.bin", "transport/transport.json")}
        inputs.update({str(path): identity(path) for path in files.values()})
        owners = json.loads(files["owners.json"].read_text())
        calls = json.loads(files["calls.json"].read_text())
        steps = json.loads(files["public-steps.json"].read_text())
        states = json.loads(files["actual-state-comparisons.json"].read_text())
        events = json.loads(files["events.json"].read_text())
        process = json.loads(files["transport/transport.json"].read_text())
        request = frames(files["transport/requests.frames.bin"], b"HTOWNR01")
        response = frames(files["transport/responses.frames.bin"], b"HTOWNS01")
        need(process["exit_code"] == 0 and process["responses_before_stdin_eof"] is True
             and process["executable_sha256"] == native["binary"]["sha256"]
             and len(request) == len(response) == len(calls) == case["frames"] == process["frames"],
             "every actual request, response and call accounted through normal process EOF")
        need(len(owners) == case["owner_observations"] == (61 if case["caught_runtime_errors"] else 59),
             "independently counted original controls plus three public-call snapshots")
        need([row["label"] for row in events] == ["initial", "initial-none-step", "bound-0", "after-first-attempt"]
             and all(row["actual_torch_images_equal"] is True for row in events)
             and len(states) == 4 and all(row["observed"] == row["expected_actual_torch"] for row in states)
             and json.loads(files["namespace-differences.json"].read_text()) == [],
             "every original actual event and exact empty/absent/populated state map compared")
        need([row["label"] for row in steps] == ["initial-none-step", "first-attempt", "none-after-clear-native-control"],
             "complete public-call schedule")
        required = ["initial", "initial-none-step", "bound-0", "after-first-attempt", "all-reclaimed"]
        bylabel = {row["label"]: row for row in owners}
        need(len(bylabel) == len(owners), "unique Owner checkpoint labels")
        for number, call in enumerate(calls, 1):
            need(call["frame"] == number and call["request_sha256"] == hashlib.sha256(request[number - 1]).hexdigest()
                 and call["response_sha256"] == hashlib.sha256(response[number - 1]).hexdigest(),
                 "every complete inner request and response bound to the recorded call")
            if "whole_owner_unchanged" in call:
                suffix = "-public" if call.get("public_frontend_invoked") else ""
                before_name, after_name = call["label"] + suffix + "-before", call["label"] + suffix + "-after"
                required += [before_name, after_name]
                before, after = bylabel[before_name], bylabel[after_name]
                equal = before["length"] == after["length"] and before["sha256"] == after["sha256"]
                need(equal == call["whole_owner_unchanged"], "recorded whole-Owner equality checked independently")
                if call["expected_status"]:
                    need(equal and before["pointer"] == after["pointer"], "all atomic error controls preserved exact Owner and address")
            if call.get("public_frontend_invoked"):
                raw = request[number - 1]
                need(len(raw) == 96 and raw[:8] == b"HTORCH03"
                     and struct.unpack_from("<3Q", raw, 8) == (1, 96, 0), "one native v3 step per public call")
                command = struct.unpack_from("<8Q", raw, 32)
                need(command[0] == 72 and command[1] > 0 and command[2:] == (1, 0, 0, 0, 0, 0),
                     "the executed public wire selects captured mode 1 with canonical reserved words")
                public_calls += 1
        need(sorted(bylabel) == sorted(required), "all readonly/refusal/public before-and-after snapshots retained")
        previous = 0
        for value in owners:
            need(previous <= value["frame"] <= case["frames"] and value["pid"] == process["pid"],
                 "ordered snapshots belong to their actual native child")
            raw = reader.get(value["sha256"], value["length"])
            need(len(raw) == value["length"] and hashlib.sha256(raw).hexdigest() == value["sha256"],
                 "complete physical Owner extent and digest")
            observations += 1
            logical_bytes += len(raw)
            previous = value["frame"]
        errors += case["caught_runtime_errors"]
    need({group: sum(key[0] == group for key in seen) for group in ("domain24", "wd16", "lr16")} ==
         dict(domain24=24, wd16=16, lr16=16) and public_calls == 168 and errors == 40,
         "complete new API population, actual caught errors and all public calls")
    owners = list((directory / "owner-cas/owners").iterdir())
    blocks = list((directory / "owner-cas/blocks").iterdir())
    need(all(path.is_file() and path.suffix == ".json" for path in owners)
         and all(path.is_file() and path.suffix == ".gz" for path in blocks)
         and {path.stem for path in owners} == reader.used_owners
         and {path.stem for path in blocks} == reader.used_blocks, "exact complete Owner manifest and block census")
    storage = native["owner_storage"]
    need(observations == 3384 == storage["actual_observations"]
         and logical_bytes == storage["cumulative_raw_bytes"]
         and len(owners) == storage["unique_owners"] and len(blocks) == storage["unique_blocks"]
         and sum(path.stat().st_size for path in blocks) == storage["stored_compressed_block_bytes"],
         "complete original raw-byte and compressed-storage denominators")
    need(all(identity(Path(path)) == pin for path, pin in inputs.items()), "all evidence bytes unchanged during full readback")
    return dict(schema="heptatorch.pytorch-step.owner-readback.v1", status="PASS_COMPLETE_PUBLIC56_OWNER_READBACK",
        native_execution=native_pin, actual_native_executed_this_replay=False,
        actual_torch_executed_this_replay=False, cases=56, public_step_calls=public_calls,
        complete_owner_observations=observations, cumulative_raw_bytes=logical_bytes,
        unique_owners=len(owners), unique_blocks=len(blocks), exact_member_census=True,
        all_evidence_unchanged=True, inputs=inputs)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--cas-source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    need(not args.output.exists(), "fresh readback output")
    report = replay(args.native.resolve(strict=True), args.cas_source.resolve(strict=True))
    args.output.write_text(json.dumps(report, sort_keys=True, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("status", "cases", "complete_owner_observations", "cumulative_raw_bytes")}, sort_keys=True))
