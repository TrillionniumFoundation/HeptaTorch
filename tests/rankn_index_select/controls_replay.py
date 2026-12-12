#!/usr/bin/env python3
"""Pure readback of actual index_select refusal, lifetime and resource records."""
import argparse
import gzip
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


reader = load(HERE / "replay.py", "index_select_controls_reader")
need, sha = reader.need, reader.sha


def session(directory, image_sha):
    observation = json.loads((directory / "observations.json").read_text())
    transport = json.loads((directory / "transport/transport.json").read_text())
    requests = reader.frames((directory / "transport/requests.frames.bin").read_bytes(), b"HTOWNR01")
    responses = reader.frames((directory / "transport/responses.frames.bin").read_bytes(), b"HTOWNS01")
    need(len(requests) == len(responses) == len(observation["frames"]) == transport["frames"]
         and transport["exit_code"] == 0 and transport["responses_before_stdin_eof"]
         and transport["executable_sha256"] == image_sha, "same actual image, complete frames and clean native exit")
    owners, total = {}, 0
    for row in observation["owners"]:
        raw = gzip.decompress((directory / row["file"]).read_bytes())
        need(len(raw) == row["length"] and sha(raw) == row["sha256"], "complete physical Owner blob")
        owners[row["label"]] = raw
        total += len(raw)
    records, failures, readonly = {}, 0, 0
    for request, response, row in zip(requests, responses, observation["frames"]):
        need(sha(request) == row["request_sha256"] and sha(response) == row["response_sha256"], "unaltered original streams")
        commands = reader.request(request)
        status, values = reader.response(response)
        need(len(commands) == row["commands"] and status == row["observed_status"] == row["expected_status"], "complete transaction status")
        if not status:
            need(len(values) == len(commands) and [v["opcode"] for v in values] == [c[0] for c in commands], "complete result records")
        if status or row.get("readonly"):
            before, after = owners[row["label"] + "-before"], owners[row["label"] + "-after"]
            need(before == after and sha(before) == row["owner_before_sha256"] == row["owner_after_sha256"]
                 and len(before) == row["owner_length"], "complete rollback or read-only physical equality")
            failures += bool(status)
            readonly += not bool(status)
        records[row["label"]] = dict(request=request, commands=commands, status=status, values=values)
    return records, owners, dict(frames=len(requests), refusals=failures, readonly=readonly, owner_bytes=total)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    report = json.loads((args.native / "report.json").read_text())
    need(report["status"] == "PASS_RANKN_INDEX_SELECT_CONTROLS", "complete native controls report")
    original = (args.reference / "observations.jsonl.gz").read_bytes()
    need(sha(original) == report["reference_sha256"], "same literal reference observations")
    expected = {r["input"]["id"]: r for r in (json.loads(line) for line in gzip.decompress(original).splitlines())}
    observer = load(HERE.parents[1] / "tests/rankn_tensor/observer.py", "index_control_actual_memory")
    regular, regular_owners, a = session(args.native / "controls", report["build"]["native_sha256"])
    resource, resource_owners, b = session(args.native / "resources", report["build"]["native_sha256"])
    dtype_ids = (0, 1, 2, 4, 5, 6)
    required_errors = {}
    for dtype in dtype_ids:
        for rank in (5, 64):
            key = f"d{dtype}-r{rank:02d}-dense"
            label = "lifetime-" + key
            item = regular[label + "-same-frame"]
            source, index, output = [r["value"] for r in item["values"][:3]]
            need(item["commands"][2] == (154, 1, 1, 0xFE000001, 0xFE000002,
                 expected[key]["input"]["dim"] & ((1 << 64) - 1), 0, 0), "same-frame input references")
            reader.metadata(item["values"][3], item["values"][4], output, expected[key]["result"])
            alias = regular[label + "-alias"]["values"][0]["value"]
            memory = observer.Memory(regular_owners[label + "-all-live"])
            x, y = memory.tensor(output), memory.tensor(alias)
            need(x["physical_hex"] == y["physical_hex"] == expected[key]["result"]["physical_hex"]
                 and x["storage"] == y["storage"] and x["version_handle"] == y["version_handle"]
                 and output != alias, "actual independent output and surviving alias")
            for name, handle in zip(("source", "index"), (source, index)):
                need(memory.tensor(handle)["physical_hex"] == expected[key]["input"][name]["physical_hex"], "actual input bytes unchanged")
            survive = regular[label + "-survive"]
            reader.metadata(survive["values"][0], survive["values"][1], alias, expected[key]["result"])
            final = observer.Memory(regular_owners[label + "-final"])
            need(final.live_tensor_count() == 0 and not final.geometry_holds(), "all lifetime ownership released")
            required_errors[label + "-stale"] = 1
    for key in ("version", "action"):
        for value in ((0, 2, (1 << 64) - 1)):
            required_errors[f"bad-{key}-{value}"] = 7
    for field in (6, 7):
        for value in (1, (1 << 64) - 1):
            required_errors[f"bad-reserved-{field}-{value}"] = 7
    for field in (3, 4):
        for index in range(6):
            required_errors[f"bad-handle-{field}-{index}"] = 1
    for dtype in (0, 1, 4, 5, 6):
        required_errors[f"index-dtype-{dtype}-refuse"] = 7
    required_errors.update({"requires-grad-refusal": 7, "late-rollback-create-select-then-version": 7,
                           "late-rollback-select-release-then-stale": 1, "late-rollback-release-input-then-select": 1,
                           "late-rollback-legacy-mutate-then-dim": 2, "late-rollback-forward-reference": 1})
    need({label: row["status"] for label, row in regular.items() if row["status"]} == required_errors,
         "every declared protocol and lifetime refusal executes exactly")
    limits = (args.native / "resources/child-limits.txt").read_text()
    line = next(line for line in limits.splitlines() if line.startswith("Max address space"))
    need(line.split()[-3:-1] == [str(24 << 20)] * 2, "recorded actual native process soft and hard limit")
    for dtype in dtype_ids:
        label = f"resource-d{dtype}"
        created = resource[label + "-create"]
        handles = [v["value"] for v in created["values"]]
        failure = resource[label + "-actual-allocation-failure"]
        need(failure["commands"] == [(154, 1, 1, *handles, 0, 0, 0)] and failure["status"] == 3,
             "actual six-dtype allocation refusal command")
        before = observer.Memory(resource_owners[label + "-actual-allocation-failure-before"])
        source, index = [before.tensor(handle) for handle in handles]
        need(source["dtype"] == dtype and source["shape"] == [1, 64] + [1] * 62 and source["strides"] == [0] * 64
             and index["shape"] == [262144] and index["strides"] == [0], "real tiny operands require 16777216 output elements")
        key = f"d{dtype}-r64-dense"
        success = resource[key + "-select"]
        output = success["values"][0]["value"]
        reader.metadata(success["values"][1], success["values"][2], output, expected[key]["result"])
        memory = observer.Memory(resource_owners[key + "-after"])
        need(memory.tensor(output)["physical_hex"] == expected[key]["result"]["physical_hex"], "actual post-failure recovery bytes")
    need({k: r["status"] for k, r in resource.items() if r["status"]} ==
         {f"resource-d{dtype}-actual-allocation-failure": 3 for dtype in dtype_ids}, "exactly six actual allocation failures")
    final = observer.Memory(resource_owners["resource-final"])
    need(final.live_tensor_count() == 0 and not final.geometry_holds(), "resource recovery releases all owners")
    result = dict(status="PASS_INDEPENDENT_INDEX_SELECT_CONTROL_REPLAY", regular=a, resources=b,
                  lifetime_cases=12, actual_allocation_failures=6, post_failure_recoveries=6,
                  native_executed=False, torch_executed=False)
    if args.output:
        args.output.write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
