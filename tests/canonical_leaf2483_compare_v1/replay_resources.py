#!/usr/bin/env python3
"""Read every original resource frame and complete Owner; do not run HIA."""
import argparse
import gzip
import importlib.util
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
LIMIT = 24 << 20
SIDE = 4096


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument("--reference", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("compare_resource_independent", HERE / "replay.py")
    reader = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(reader)
    need, sha = reader.need, reader.sha
    rows, reference = reader.reference_rows(args.reference)
    native = json.loads((args.native / "report.json").read_text())
    need(native["status"] == "PASS_NATIVE_BOOL_ALLOCATION_FAILURE_AND_RECOVERY"
         and native["native_executed_here"]
         and native["recorder_sha256"] == sha((HERE / "resources.py").read_bytes()), "actual successful native recorder identity")
    need(native["reference"]["observations_sha256"] == reference["observations_sha256"], "original actual reference")
    root = args.native / "native"
    requests = reader.wire.split((root / "transport/requests.frames.bin").read_bytes(), b"HTOWNR01")
    responses = reader.wire.split((root / "transport/responses.frames.bin").read_bytes(), b"HTOWNS01")
    transport = json.loads((root / "transport/transport.json").read_text())
    observations = json.loads((root / "observations.json").read_text())
    need(len(requests) == len(responses) == len(observations["frames"]) == native["frames"] == transport["frames"] == 11,
         "all original resource frames")
    need(transport["exit_code"] == native["exit_code"] == 0 and transport["responses_before_stdin_eof"]
         and transport["executable_sha256"] == native["source_and_build"]["native_sha256"], "actual ELF and clean process")
    need(len(transport["rows"]) == len(requests)
         and all(r["frame"] == i+1 and r["stdin_open"] for i,r in enumerate(transport["rows"])), "responses before stdin EOF")
    line = next(line for line in (root / "child-limits.txt").read_text().splitlines() if line.startswith("Max address space"))
    need(line.split()[-3:-1] == [str(LIMIT)]*2 and native["actual_address_limit_bytes"] == LIMIT,
         "observed actual child address limit")
    mapped = 0
    for line in (root / "child-maps.txt").read_text().splitlines():
        low, high = (int(word, 16) for word in line.split()[0].split("-"))
        need(high >= low, "valid original mapping interval")
        mapped += high-low
    need(mapped < LIMIT and mapped + SIDE*SIDE > LIMIT, "observed pre-operation mappings plus requested Bool output exceed limit")
    owners, labels = {}, {}
    for item in observations["owners"]:
        raw = gzip.decompress((root / item["file"]).read_bytes())
        need(sha(raw) == item["sha256"] and len(raw) == item["length"], "complete original physical Owner")
        owners[item["sha256"]] = raw
        labels[item["label"]] = item
    state = reader.Reader(reader.default_oracle(rows))
    refused, rollback = [], 0
    for index, (request, response, observation) in enumerate(zip(requests, responses, observations["frames"])):
        need(observation["frame"] == index+1 and observation["request_sha256"] == sha(request)
             and observation["response_sha256"] == sha(response), "original recorded frame identity")
        commands = reader.wire.request(request)
        status, records = reader.wire.response(response)
        need(status == observation["observed_status"] == observation["expected_status"]
             and len(commands) == observation["commands"], "actual status and commands")
        if status:
            need(status == 3 and len(commands) == 1 and commands[0][0] == 153
                 and commands[0][1] == 1 and not any(commands[0][5:]), "one actual allocation refusal on valid comparison schema")
            action = commands[0][2]
            left, right = [state.live[h] for h in commands[0][3:5]]
            need(left["dtype"] == right["dtype"] == 7
                 and left["shape"] == [1]*62+[SIDE,1] and right["shape"] == [1]*62+[1,SIDE]
                 and left["strides"] == right["strides"] == [0]*64
                 and left["physical"] == right["physical"] == (1).to_bytes(4,"little"), "exact tiny-source legal broadcast")
            shape = reader.broadcast_shape(left["shape"],right["shape"])
            need(shape == [1]*62+[SIDE,SIDE] and math.prod(shape) == 16777216,
                 "valid shape exactly within inherited element cap; no geometry refusal substituted")
            before, after = labels[observation["label"]+"-before"], labels[observation["label"]+"-after"]
            need(observation["rollback"] and before["pointer"] == after["pointer"]
                 and owners[before["sha256"]] == owners[after["sha256"]]
                 and before["length"] == after["length"] == observation["owner_length"], "whole committed Owner rollback")
            rollback += before["length"]
            refused.append(action)
        else:
            state.success(request, commands, records)
    need(refused == list(range(1,7)) and state.operations == 6 and not state.live,
         "all six real refusals followed by six exact successful comparisons and release")
    need(rollback == native["rollback_bytes"], "complete rollback-byte accounting")
    observer = reader.load(HERE.parent / "rankn_int32_logical_v1/observer.py", "resource_owner_decoder",
                           "b3c2e3b6467041e9dd5985f0a469ba040efdbbdec19388a62fc0f6ddea6a3024")
    for label in ("resource-final", "resource-recovered"):
        memory = observer.Memory(owners[labels[label]["sha256"]])
        need(memory.live_tensor_count() == 0 and not memory.geometry_holds(), "full public/geometry ownership reclaimed")
    report = dict(schema="heptatorch.rankn-int32-compare.resource-replay.v1",
        status="PASS_INDEPENDENT_COMPARISON_RESOURCE_REPLAY", runtime_executed_here=False,
        actual_prior_native_execution_verified=True, original_frames=len(requests),
        rejected_actions=refused, successful_recovery_operations=state.operations,
        logical_reads=state.reads, complete_rollback_bytes=rollback, actual_mapping_bytes=mapped,
        actual_address_limit_bytes=LIMIT, resource_errors_observed_in_original_responses=True,
        native_report_sha256=sha((args.native / "report.json").read_bytes()),
        source_sha256=sha(Path(__file__).read_bytes()), full_pytorch_rewrite_complete=False)
    args.output.write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(report,sort_keys=True))


if __name__ == "__main__":
    main()
