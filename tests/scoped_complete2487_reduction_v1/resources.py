#!/usr/bin/env python3
"""Actual 56 MiB Int32 output allocation failures and complete same-process recovery."""
import argparse
import importlib.util
import json
import math
from pathlib import Path
from types import SimpleNamespace
import traceback

HERE = Path(__file__).resolve().parent
LIMIT = 56 << 20
EXPECTED = dict(native_processes=2, frames=166, actual_allocation_refusals=56,
                selected_empty_refusals=8, output_count_refusals=24,
                canonical_stride_refusals=32, recovery_successful_outputs=256,
                address_limit_bytes=LIMIT)


def module(name):
    spec = importlib.util.spec_from_file_location("reduction_resource_" + name, HERE / (name + ".py"))
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def request_set(axes):
    return [dict(action=action, name={1: "sum", 2: "prod", 3: "amin", 4: "amax"}[action],
                 dtype=dtype, dims=axes, keepdim=keep)
            for action in (1, 2, 3, 4) for dtype in ((0, 2, 7) if action in (1, 2) else (0,))
            for keep in (False, True)]


def resource_row(shape):
    return dict(dtype=7, width=4, shape=shape, strides=[0] * len(shape), offset=0,
                storage_elements=1, physical_hex="01000000")


def operand(run, row, label, support, reader):
    handle = run.call([run.create(row)], label=label + "-create")[0]["value"]
    query = run.call([(147, 1, 2, handle)], label=label + "-query", readonly=True)[0]
    q = support.words(query["payload"])
    rank = len(row["shape"])
    support.need(len(q) == 14 + rank * 2 and q[:6] == (
        1, 7, rank, math.prod(row["shape"]), row["offset"], row["storage_elements"])
        and q[8:12] == (0, 0, 0, 0) and list(q[14:14 + rank]) == row["shape"]
        and list(q[14 + rank:]) == row["strides"], "complete huge public geometry without reading huge logical bytes")
    state = run.owner(label + "-physical-before", True)
    actual = reader.physical(run.observe.Memory(state["bytes"]), handle)
    for key in ("dtype", "shape", "strides", "offset", "storage_elements", "physical_hex"):
        support.need(actual[key] == row[key], ("complete huge physical input", label, key))
    support.need(actual["version"] == 0 and (q[6], q[7]) == (actual["storage"], actual["version_handle"]),
                 "actual huge input Storage and Version")
    return handle, support.input_witness(run.observe.Memory(state["bytes"]), handle)


def check_operand(run, handle, witness, label, support):
    state = run.owner(label + "-physical-after", True)
    support.need(support.input_witness(run.observe.Memory(state["bytes"]), handle) == witness,
                 "all input-owned bytes unchanged by actual allocation and shape refusals")
    run.call([(147, 1, 5, handle)], label=label + "-release")


def resource_case(run, rank, recovery, support, inputs, numerical, reader):
    counts = dict(actual_allocation_refusals=0, selected_empty_refusals=0,
                  output_count_refusals=0, canonical_stride_refusals=0, recovery_successful_outputs=0)
    for empty in (False, True):
        row = resource_row([0 if empty else 1, 4096, 4096] + [1] * (rank - 3))
        label = f"rank-{rank}-{int(empty)}"
        handle, witness = operand(run, row, label, support, reader)
        limits = Path(f"/proc/{run.session.pid}/limits").read_bytes()
        maps = Path(f"/proc/{run.session.pid}/maps").read_bytes()
        (run.path / (label + "-child-limits.txt")).write_bytes(limits)
        (run.path / (label + "-child-maps.txt")).write_bytes(maps)
        line = next(line for line in limits.decode().splitlines() if line.startswith("Max address space"))
        support.need(line.split()[-3:-1] == [str(LIMIT)] * 2, "actual child soft and hard 56 MiB RLIMIT_AS")
        for index, request in enumerate(request_set([0])):
            status = 2 if empty and request["action"] in (3, 4) else 3
            run.call([inputs.command(run.wire, handle, request)], label=label + f"-allocation-{index}", error=status)
            key = "selected_empty_refusals" if status == 2 else "actual_allocation_refusals"
            counts[key] += 1
        check_operand(run, handle, witness, label, support)
    row = resource_row([0, 4097, 4096] + [1] * (rank - 3))
    label = f"rank-{rank}-output-count"
    handle, witness = operand(run, row, label, support, reader)
    for index, request in enumerate(request_set([0])):
        if request["action"] in (1, 2):
            run.call([inputs.command(run.wire, handle, request)], label=label + f"-refusal-{index}", error=2)
            counts["output_count_refusals"] += 1
    check_operand(run, handle, witness, label, support)
    # Every dimension is within the unchanged raw constructor's 262144 limit.
    # The retained zero dimension makes numel zero, while four following large
    # dimensions force a canonical output stride beyond signed 64-bit range.
    row = resource_row([0, 262144, 262144, 262144, 262144] + [1] * ((6 if rank == 3 else rank) - 5))
    label = f"rank-{rank}-canonical-stride"
    handle, witness = operand(run, row, label, support, reader)
    for index, request in enumerate(request_set([-1])):
        run.call([inputs.command(run.wire, handle, request)], label=label + f"-refusal-{index}", error=2)
        counts["canonical_stride_refusals"] += 1
    check_operand(run, handle, witness, label, support)
    start = run.session.frames
    result = numerical.numerical_case(run, recovery, support)
    support.need(result["successes"] == 128 and result["refusals"] == 0 and not result["lifetime"]
                 and run.session.frames - start == 11, "complete actual same-process recovery matrix")
    counts["recovery_successful_outputs"] = result["successes"]
    support.need(counts == dict(actual_allocation_refusals=28, selected_empty_refusals=4,
        output_count_refusals=12, canonical_stride_refusals=16, recovery_successful_outputs=128)
        and run.session.frames == 83, ("complete actual resource population", counts))
    run.structural.append(dict(kind="resource-summary", rank=rank, population=counts, recovery=result))
    return counts


def main():
    parser = argparse.ArgumentParser()
    for key in ("binary", "build-report", "reference", "output"):
        parser.add_argument("--" + key, type=Path, required=True)
    args = parser.parse_args()
    args.binary, args.build_report, args.reference = (path.resolve(strict=True) for path in (
        args.binary, args.build_report, args.reference))
    native = module("native")
    s = native.setup(args.binary, args.build_report, args.reference)
    reader = module("raw_reader")
    s["source"].live_code(reader, HERE / "raw_reader.py")
    s["source"].live_code(native, HERE / "native.py")
    recovery = next(row for row in s["rows"] if row["input"]["id"] == "dim-r05-gapped-wrap")
    wire = s["wire"]
    api = SimpleNamespace(packet=wire.packet, parse=wire.parse, Payload=wire.Payload, reference=wire.reference,
        Session=lambda binary, directory: wire.Session(binary, directory=directory, address_limit=LIMIT))
    args.output = args.output.resolve()
    args.output.mkdir(parents=True, exist_ok=False)
    s["source"].retain(args.output, s["proof"])
    identity = dict(build=s["build"], complete_receiving_source=s["context"]["current"],
        complete_source_inverse=s["context"]["inverse"], complete_cold_pair=s["context"]["cold"],
        complete_receiving_physical_admissions=s["context"]["complete_physical_admissions"],
        complete_physical_admissions_retained=True, physical_stat_fields_are_host_local=True,
        reference=s["reference"], reference_custody=s["reference_custody"], source_proof=s["proof"],
        active_producer=s["source"].fact(Path(__file__)), complete_inputs=s["proof"]["complete_inputs"])
    (args.output / "inputs.json").write_text(json.dumps(identity, indent=2, sort_keys=True) + "\n")
    active, runs, populations = None, [], []
    try:
        for rank in (3, 64):
            active = s["support"].Run(api, s["observe"], args.binary, args.output / f"rank-{rank}")
            populations.append(resource_case(active, rank, recovery, s["support"], s["inputs"],
                                             s["numerical"], reader))
            runs.append(native.finish_run(active))
            active = None
        actual = dict(native_processes=len(runs), frames=sum(row["frames"] for row in runs),
                      address_limit_bytes=LIMIT,
                      **{key: sum(row[key] for row in populations) for key in populations[0]})
        s["support"].need(actual == EXPECTED, ("all original real resource constraints", actual))
        s["context"]["inputs"].recheck()
        s["support"].need(s["source"].fact(args.binary)["sha256"] == s["build"]["native_sha256"]
                          and s["source"].check() == s["proof"], "source, complete cold chain and actual image unchanged")
        for name, loaded in (("native_support.py", s["support"]), ("numerical.py", s["numerical"]),
                             ("cases.py", s["inputs"]), ("raw_reader.py", reader), ("native.py", native)):
            s["source"].live_code(loaded, HERE / name)
        report = dict(status="PASS_COMPLETE_INT32_REDUCTION_ACTUAL_RESOURCES_LEGACY_SESSION2487", identity=identity,
            **actual, runs=runs, populations=populations, native_executed=True,
            model_execution_used=False, same_large_request_recovery_claimed=False,
            recovery_is_original_complete_small_matrix=True,
            rollback_bytes=sum(row["rollback_bytes"] for row in runs),
            readonly_bytes=sum(row["readonly_bytes"] for row in runs))
        (args.output / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
        print(json.dumps({key: value for key, value in report.items() if key not in ("identity", "runs")}, sort_keys=True))
    except BaseException:
        code = active.failure() if active is not None else None
        failure = dict(status="FAIL_COMPLETE_INT32_REDUCTION_ACTUAL_RESOURCES_LEGACY_SESSION2487", identity=identity,
                       active_child_exit_code=code, traceback=traceback.format_exc())
        (args.output / "failure.json").write_text(json.dumps(failure, indent=2, sort_keys=True) + "\n")
        raise


if __name__ == "__main__":
    main()
